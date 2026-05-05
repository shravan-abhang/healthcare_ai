import requests
import time
import logging
from django.conf import settings
from chatbot.models import Message

logger = logging.getLogger(__name__)

class AIService:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={self.api_key}"

    def get_response(self, user_message, session=None, system_prompt=None):
        """
        Sends message to Gemini API with optional history from session.
        """
        contents = []
        
        # Add system prompt if provided
        if system_prompt:
            contents.append({
                "role": "user",
                "parts": [{"text": f"SYSTEM INSTRUCTION: {system_prompt}"}]
            })
            contents.append({
                "role": "model",
                "parts": [{"text": "Understood. I will act as a professional healthcare assistant with those instructions."}]
            })

        # Fetch history if session is provided
        if session:
            history = Message.objects.filter(session=session).order_by('created_at')[:10]
            for msg in history:
                role = "user" if msg.sender == "user" else "model"
                contents.append({
                    "role": role,
                    "parts": [{"text": msg.text}]
                })

        # Add current message
        contents.append({
            "role": "user",
            "parts": [{"text": user_message}]
        })

        payload = {
            "contents": contents,
            "generationConfig": {
                "temperature": 0.7,
                "topK": 40,
                "topP": 0.95,
                "maxOutputTokens": 1024,
            }
        }

        for attempt in range(3):
            try:
                response = requests.post(self.url, json=payload, timeout=15)
                result = response.json()

                if "candidates" in result:
                    return result['candidates'][0]['content']['parts'][0]['text']
                
                error_msg = result.get("error", {}).get("message", "Unknown error")
                logger.error(f"Gemini API Error (Attempt {attempt+1}): {error_msg}")
                
                if "429" in str(response.status_code) or "high demand" in error_msg.lower():
                    time.sleep(2 ** attempt)  # Exponential backoff
                    continue
                else:
                    break

            except Exception as e:
                logger.exception(f"Exception during Gemini API call: {e}")
                time.sleep(1)

        return None  # Return None if all retries fail
