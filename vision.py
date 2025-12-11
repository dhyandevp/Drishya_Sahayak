from ultralytics import YOLO
import cv2
import numpy as np
from typing import List, Dict, Any, Optional
import google.generativeai as genai
from config import Config

class VisionAI:
    def __init__(self, model_path: str = Config.YOLO_MODEL_PATH, api_key: Optional[str] = None):
        print("Loading Vision Model...")
        try:
            self.model = YOLO(model_path)
        except Exception as e:
            print(f"Error loading YOLO model: {e}")
            self.model = None
        
        # Initialize Gemini for text reading
        self.gemini_available = False
        
        # Use passed key or fallback to Config
        key_to_use = api_key or Config.GEMINI_API_KEY
        
        if key_to_use:
            try:
                genai.configure(api_key=key_to_use)
                self.vision_model = genai.GenerativeModel(Config.GEMINI_MODEL_NAME)
                self.gemini_available = True
            except Exception as e:
                print(f"Gemini Vision not available: {e}")
        else:
            print("Gemini Vision not initialized (No API Key)")

    def detect_objects(self, frame: np.ndarray) -> List[Dict[str, Any]]:
        """
        Detects objects with optimized settings for speed.
        Returns: List of dicts {'box': [x1,y1,x2,y2], 'label': str, 'conf': float}
        """
        if self.model is None or frame is None: 
            return []

        try:
            # Performance optimizations: smaller size, higher conf, stream mode
            results = self.model(frame, verbose=False, imgsz=416, conf=0.35, stream=True)
            detections = []
            
            for r in results:
                boxes = r.boxes
                for box in boxes:
                    x1, y1, x2, y2 = box.xyxy[0].tolist()
                    conf = box.conf[0].item()
                    cls = int(box.cls[0].item())
                    label = self.model.names[cls]
                    
                    detections.append({
                        'box': [int(x1), int(y1), int(x2), int(y2)],
                        'label': label,
                        'conf': conf
                    })
            return detections
        except Exception as e:
            print(f"Detection Error: {e}")
            return []

    def read_text(self, frame: np.ndarray) -> str:
        """
        Reads text from image using Gemini Vision AI.
        Returns: Extracted text string or error code.
        """
        if not self.gemini_available:
            return "GEMINI_NOT_AVAILABLE"
        
        try:
            from PIL import Image
            
            # Convert OpenCV BGR to RGB
            rgb_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(rgb_image)
            
            # Ask Gemini to extract text
            prompt = "Extract all visible text. Return ONLY the text or 'NO_TEXT' if none is visible."
            
            response = self.vision_model.generate_content([prompt, pil_image])
            text = response.text.strip()
            
            if "NO_TEXT" in text.upper():
                return ""
            
            return text
            
        except Exception as e:
            print(f"OCR Error: {e}")
            return ""

