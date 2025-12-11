import pyttsx3
import speech_recognition as sr
import threading
import queue
import time
from typing import Optional, Callable

class VoiceAssistant:
    def __init__(self, callback_command: Optional[Callable[[str], None]] = None):
        self.callback_command = callback_command
        self.is_listening = False
        
        # TTS Setup
        self.speech_queue = queue.Queue()
        self.tts_thread = threading.Thread(target=self._tts_loop, daemon=True)
        self.tts_thread.start()
        
        # STT Setup
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = 300
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.8

    def _tts_loop(self):
        """Thread-safe TTS using pyttsx3."""
        try:
            import pythoncom
            pythoncom.CoInitialize()
        except ImportError: 
            pass
        except Exception as e:
            print(f"CoInitialize Warning: {e}")
        
        while True:
            text = self.speech_queue.get()
            if text is None: 
                break 
            
            if not text:
                self.speech_queue.task_done()
                continue

            try:
                engine = pyttsx3.init()
                voices = engine.getProperty('voices')
                # Try to find a female/friendly voice
                for v in voices:
                    if "female" in v.name.lower() or "zira" in v.name.lower():
                        engine.setProperty('voice', v.id)
                        break
                
                engine.setProperty('rate', 175)
                engine.say(text)
                engine.runAndWait()
                del engine
            except Exception as e:
                print(f"TTS Error: {e}")
            finally:
                self.speech_queue.task_done()
        
        try:
            pythoncom.CoUninitialize()
        except: 
            pass

    def speak(self, text: str, immediate: bool = False):
        """Add text to speech queue."""
        if not text: return
        print(f"AI: {text}")
        if immediate:
            with self.speech_queue.mutex:
                self.speech_queue.queue.clear()
        self.speech_queue.put(text)

    def listen_once(self) -> Optional[str]:
        """Listen for a single command."""
        try:
            mic = sr.Microphone()
            with mic as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                print("Listening...")
                audio = self.recognizer.listen(source, timeout=3, phrase_time_limit=5)
            
            print("Recognizing...")
            text = self.recognizer.recognize_google(audio).lower()
            print(f"User: {text}")
            return text
        except (sr.WaitTimeoutError, sr.UnknownValueError):
            return None
        except Exception as e:
            print(f"STT Error: {e}")
            return None

    def start_listening_loop(self):
        if self.is_listening: return
        self.is_listening = True
        threading.Thread(target=self._listen_loop, daemon=True).start()

    def stop_listening_loop(self):
        self.is_listening = False

    def _listen_loop(self):
        self.speak("I am listening.")
        while self.is_listening:
            text = self.listen_once()
            if text and self.callback_command:
                # Filter out accidental triggers if needed, currently direct pass
                self.callback_command(text)
            time.sleep(0.1)


