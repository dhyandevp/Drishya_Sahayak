import os
from dotenv import load_dotenv

# Load environment variables once at startup
load_dotenv()

class Config:
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    
    # Model Configurations
    YOLO_MODEL_PATH = "yolov8n.pt"
    GEMINI_MODEL_NAME = "gemini-2.5-flash"
    
    # App Settings
    APP_TITLE = "Drishya Sahayak V1"
    WINDOW_SIZE = "1000x700"
    
    @classmethod
    def validate_keys(cls):
        """Checks if critical keys are present."""
        if not cls.GEMINI_API_KEY:
            print("⚠️ WARNING: GEMINI_API_KEY is missing in .env file.")
            return False
        return True
