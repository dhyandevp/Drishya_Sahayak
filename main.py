import tkinter as tk
import cv2
import sys
import threading
import datetime
import json
import urllib.request
import time
from typing import Optional, Dict, Any, List
import random

from config import Config
from gui import SimpleGUI
from voice import VoiceAssistant
from vision import VisionAI
from ai_brain import AIBrain

class DrishyaSahayakApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        
        # -- Core Setup --
        self.camera = cv2.VideoCapture(0)
        self.is_running = True
        self.voice_enabled = False 
        
        # -- Subsystems --
        # Initialize subsystems with config if needed
        self.vision = VisionAI()
        self.ai = AIBrain()
        
        # Force check for API key availability for features
        if not Config.GEMINI_API_KEY:
            print("Notice: Some AI features will be disabled due to missing API Key.")

        # Voice callback needs to be robust
        self.voice = VoiceAssistant(self.handle_voice_command)
        
        self.last_detections: List[Dict[str, Any]] = [] 
        self.frame_count = 0
        self.process_every_n_frames = 8 # Optimized for smoother UI
        
        # Thread safety
        self.current_frame: Optional[Any] = None
        self.frame_lock = threading.Lock()

        # -- GUI Setup --
        callbacks = {
            'voice_toggle': self.toggle_voice,
            'describe': self.describe_scene,
            'read': self.read_text,
            'exit': self.quit_app
        }
        self.gui = SimpleGUI(root, callbacks)
        
        if Config.GEMINI_API_KEY:
            self.gui.update_status("System Ready. Connected to Google Gemini.")
        else:
            self.gui.update_status("System Ready (Offline Mode).", is_error=True)
        
        # Startup Greeting (Threaded to not block UI)
        self.root.after(1000, self.startup_greeting)

        # -- Start Main Loop --
        self.update_loop()

    def startup_greeting(self):
        """Friendly natural greeting."""
        if Config.GEMINI_API_KEY:
            self.voice.speak(f"Hello! I am {Config.APP_TITLE}. I am ready to help you see the world.")
        else:
            self.voice.speak("Hello! I am ready, but I need an API key for full vision capabilities.")

    def update_loop(self):
        """Main application loop running at ~60 FPS."""
        if not self.is_running:
            return

        # 1. Get Frame
        ret, frame = self.camera.read()
        if ret:
            # Flip for mirror effect
            frame = cv2.flip(frame, 1)
            
            # 2. Vision Processing (Optimized)
            self.frame_count += 1
            if self.frame_count % self.process_every_n_frames == 0:
                 self.last_detections = self.vision.detect_objects(frame)
            
            # 2b. Cache frame for AI (thread-safe)
            with self.frame_lock:
                self.current_frame = frame.copy()
            
            # 3. Draw Overlays
            # Use local copy for drawing to avoid modifying the cached Clean frame for AI
            display_frame = frame.copy() 
            
            for d in self.last_detections:
                x1, y1, x2, y2 = d['box']
                label = f"{d['label']} {d['conf']:.2f}"
                
                # Dynamic color based on confidence? Keep simple: High contrast orange/blue
                color = (0, 255, 255) # Yellow/Cyan
                cv2.rectangle(display_frame, (x1, y1), (x2, y2), color, 2)
                
                # Label background
                (w, h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_PLAIN, 1.2, 1)
                cv2.rectangle(display_frame, (x1, y1-25), (x1+w, y1), color, -1)
                cv2.putText(display_frame, label, (x1, y1-5), cv2.FONT_HERSHEY_PLAIN, 1.2, (0, 0, 0), 1)

            # Convert for GUI (BGR -> RGB)
            rgb_frame = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
            self.gui.update_video(rgb_frame)

        # 16ms = ~60 FPS
        self.root.after(16, self.update_loop)

    # --- Actions ---
    def toggle_voice(self):
        self.voice_enabled = not self.voice_enabled
        self.gui.set_voice_state(self.voice_enabled)
        
        if self.voice_enabled:
            status = "Voice Listening..."
            self.voice.start_listening_loop()
        else:
            status = "Voice Disabled"
            self.voice.speak("Voice disabled.")
            self.voice.stop_listening_loop()
            
        self.gui.update_status(status)

    def handle_voice_command(self, text: str):
        """Callback for voice commands. CAREFUL: This runs in the VOICE THREAD."""
        print(f"Command received: {text}")
        if not text: return
        
        # Schedule the logic to run on the MAIN THREAD
        # This is CRITICAL for Tkinter stability
        self.root.after(0, lambda: self._process_voice_command_main_thread(text))

    def _process_voice_command_main_thread(self, text: str):
        """Actual logic running on main thread."""
        text_lower = text.lower()
        
        # Priority 1: System Commands
        if any(w in text_lower for w in ["stop", "exit", "quit", "shutdown"]):
            self.voice.speak("Stopping system. Goodbye.")
            self.quit_app()
            return

        # Priority 2: Vision Commands (Strict Priority)
        if any(w in text_lower for w in ["describe", "what do you see", "look around", "what is in front"]):
            self.describe_scene()
            return
        
        if any(w in text_lower for w in ["read text", "date text", "scan document", "read this"]) and "screen" not in text_lower:
            threading.Thread(target=self.read_text_thread, daemon=True).start()
            return

        # Priority 3: Utility Commands
        if any(w in text_lower for w in ["time", "clock"]) and "weather" not in text_lower:
            self.tell_time()
            return
        
        if any(w in text_lower for w in ["date", "today", "day is"]):
            self.tell_date()
            return
        
        if any(w in text_lower for w in ["weather", "forecast"]):
            threading.Thread(target=self.check_weather_thread, daemon=True).start()
            return
        
        # Priority 4: AI Intelligence
        threading.Thread(target=self._ask_ai_thread, args=(text,), daemon=True).start()
    
    def _ask_ai_thread(self, question: str):
        """Threaded AI task."""
        self.safe_gui_update("Thinking...")
        
        vision_keywords = ["this", "sign", "symbol", "object", "image", "picture", "here", "front"]
        needs_vision = any(kw in question.lower() for kw in vision_keywords)
        
        frame = None
        if needs_vision:
            with self.frame_lock:
                frame = self.current_frame.copy() if self.current_frame is not None else None
        
        try:
            answer = self.ai.ask(question, image_array=frame)
            self.voice.speak(answer)
            self.safe_gui_update("Ready")
        except Exception as e:
            print(f"AI Error: {e}")
            self.voice.speak("I'm having trouble processing that question.")
            self.safe_gui_update("Error processing request", is_error=True)
    
    def safe_gui_update(self, status, is_error=False):
        """Thread-safe GUI update wrapper."""
        self.root.after(0, lambda: self.gui.update_status(status, is_error))
            
    def tell_time(self):
        now = datetime.datetime.now()
        time_str = now.strftime("%I:%M %p")
        responses = [
            f"It's {time_str}.",
            f"The time is {time_str}.",
        ]
        self.voice.speak(random.choice(responses))
        
    def tell_date(self):
        now = datetime.datetime.now()
        date_str = now.strftime("%A, %B %d, %Y")
        self.voice.speak(f"Today is {date_str}.")

    def check_weather_thread(self):
        self.voice.speak("Checking the weather...")
        try:
            with urllib.request.urlopen("http://ip-api.com/json/", timeout=5) as url:
                data = json.loads(url.read().decode())
                lat, lon, city = data['lat'], data['lon'], data['city']
            
            weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
            with urllib.request.urlopen(weather_url, timeout=5) as url:
                w_data = json.loads(url.read().decode())
                current = w_data['current_weather']
                temp = current['temperature']
                code = current['weathercode']
                
                condition_map = {
                    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
                    45: "Foggy", 48: "Depositing rime fog",
                    51: "Light drizzle", 53: "Moderate drizzle", 55: "Dense drizzle",
                    61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
                    80: "Slight rain showers", 81: "Moderate rain showers", 82: "Violent rain showers",
                }
                condition = condition_map.get(code, "Cloudy")
                
                msg = f"In {city}, it is {condition} and {temp} degrees Celsius."
                self.voice.speak(msg)
                
        except Exception as e:
            print(f"Weather Error: {e}")
            self.voice.speak("I could not check the weather right now.")

    def describe_scene(self):
        # NOTE: This runs on MAIN thread, so be quick or spin off thread if complex
        # But `last_detections` is already computed, so it's instant!
        self.gui.update_status("Analyzing Scene...")
        
        if not self.last_detections:
            self.gui.update_status("Looking closer...")
            self.voice.speak("Let me take a closer look.")
            threading.Thread(target=self._ask_ai_thread, args=("Describe this scene in detail.",), daemon=True).start()
            return

        counts = {}
        for d in self.last_detections:
            lbl = d['label']
            counts[lbl] = counts.get(lbl, 0) + 1
        
        items = []
        for label, count in counts.items():
            if count > 1:
                items.append(f"{count} {label}s")
            else:
                items.append(f"a {label}")
        
        if not items:
            msg = "I don't see anything familiar."
        elif len(items) == 1:
            msg = f"I see {items[0]}."
        else:
            # "I see a person, a cup and a phone"
            last_item = items.pop()
            msg = f"I see {', '.join(items)} and {last_item}."
        
        self.voice.speak(msg)
        self.gui.update_status(msg)

    def read_text(self):
        # Triggered by button, so main thread. Spin off thread.
        threading.Thread(target=self.read_text_thread, daemon=True).start()

    def read_text_thread(self):
        self.safe_gui_update("Reading Text...")
        self.voice.speak("Scanning for text...")
        
        with self.frame_lock:
            frame = self.current_frame.copy() if self.current_frame is not None else None
        
        if frame is None:
            self.voice.speak("Camera not available.")
            return
        
        text = self.vision.read_text(frame)
        
        if text == "GEMINI_NOT_AVAILABLE":
            self.voice.speak("I need an API key to read text.")
            return
        
        if not text:
            self.voice.speak("I cannot see any text.")
            self.safe_gui_update("No Text Found")
            return

        clean_text = text.replace('\n', ' ').strip()
        print(f"OCR: {clean_text}")
        
        if len(clean_text) > 200:
            self.voice.speak(f"There is a lot of text. It starts with: {clean_text[:200]}.")
        else:
            self.voice.speak(f"It says: {clean_text}")
        
        self.safe_gui_update("Text Read Complete")

    def quit_app(self):
        self.is_running = False
        self.voice.stop_listening_loop()
        if self.camera.isOpened():
            self.camera.release()
        self.root.destroy()
        sys.exit()

if __name__ == "__main__":
    # Validate keys but don't stop execution
    Config.validate_keys()
    
    root = tk.Tk()
    app = DrishyaSahayakApp(root)
    root.mainloop()
