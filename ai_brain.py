import google.generativeai as genai
from collections import deque
from config import Config

class AIBrain:
    def __init__(self, api_key=None):
        self.context = deque(maxlen=5)
        self.gemini_available = False
        
        key_to_use = api_key or Config.GEMINI_API_KEY
        
        if not key_to_use:
            print("⚠️  WARNING: GEMINI_API_KEY not set!")
            print("   The AI will not work without an API key.")
            print("   Please add your key to the .env file.")
            return
        
        try:
            genai.configure(api_key=key_to_use)
            # Use models that are actually available with this API key
            self.model = genai.GenerativeModel(Config.GEMINI_MODEL_NAME)
            self.vision_model = genai.GenerativeModel(Config.GEMINI_MODEL_NAME)
            self.gemini_available = True
            print("✓ Gemini AI initialized successfully")
        except Exception as e:
            print(f"❌ Error initializing Gemini: {e}")
            print("   Please check your API key in the .env file.")
            self.gemini_available = False
    
    def ask(self, question, image_array=None):
        """Main intelligence method - uses only Gemini AI."""
        if not self.gemini_available:
            return "I need a Gemini API key to answer questions. Please check your .env file configuration."
        
        self.context.append({"role": "user", "text": question})
        context_str = self._build_context()
        
        vision_keywords = ["this", "sign", "symbol", "object", "image", "picture", "see", "looking"]
        needs_vision = any(kw in question.lower() for kw in vision_keywords) and image_array is not None
        
        try:
            if needs_vision and image_array is not None:
                response = self._ask_with_vision(question, context_str, image_array)
            else:
                response = self._ask_text_only(question, context_str)
            
            self.context.append({"role": "assistant", "text": response})
            return response
            
        except Exception as e:
            print(f"AI Error: {e}")
            return "I'm having trouble processing that. Could you rephrase your question?"
    
    def _build_context(self):
        """Build conversation context."""
        if not self.context:
            return ""
        
        context_parts = []
        for entry in list(self.context)[-4:]:
            role = "User" if entry["role"] == "user" else "Assistant"
            context_parts.append(f"{role}: {entry['text']}")
        
        return "\n".join(context_parts)
    
    def _ask_text_only(self, question, context):
        """Ask Gemini text question with personality."""
        prompt = f"""You are Drishya Sahayak, a witty and cheerful AI assistant for visually impaired users. 

Your personality:
- Friendly and conversational (like talking to a helpful friend)
- Sprinkle in light humor when appropriate
- Keep answers concise but not boring
- Use analogies and vivid descriptions

Previous conversation:
{context}

User question: {question}

Respond in 2-3 sentences. Be helpful, accurate, and add a tiny bit of personality!"""
        
        response = self.model.generate_content(prompt)
        return response.text.strip()
    
    def _ask_with_vision(self, question, context, image_array):
        """Ask Gemini vision question with personality."""
        from PIL import Image
        import cv2
        
        rgb_image = cv2.cvtColor(image_array, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(rgb_image)
        
        prompt = f"""You are Drishya Sahayak, a friendly AI visual assistant with a touch of personality.

Your style:
- Describe things clearly but add a bit of character
- Use vivid, relatable descriptions
- Be helpful and accurate first, charming second

Previous conversation:
{context}

User question: {question}

Analyze the image and answer in 2-3 sentences. Be helpful and slightly playful!"""
        
        response = self.vision_model.generate_content([prompt, pil_image])
        return response.text.strip()
    
    
    def clear_context(self):
        """Clear conversation history."""
        self.context.clear()


