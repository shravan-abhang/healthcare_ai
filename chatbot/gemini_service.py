import requests
import time
from django.conf import settings


def get_ai_response(user_message):


    try:
        # Gemini API endpoint
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={settings.GEMINI_API_KEY}"

        # Request payload
        data = {
            "contents": [
                {
                    "parts": [
                        {"text": f"""
                        You are a healthcare chatbot.
                        Give short, clear, and helpful answers.
                        Avoid long explanations.

                        User: {user_message}
                        """}
                    ]
                }
            ]
        }

        # Send POST request to Gemini API
        response = requests.post(url, json=data)
        result = response.json()

        # Debug: print raw response
        print("RAW RESPONSE:", response.text)

        # Convert response to JSON
        result = response.json()

        for i in range(3):  # retry 3 times

            response = requests.post(url, json=data)
            print("RAW RESPONSE:", response.text)

            result = response.json()

            # ✅ success case
            if "candidates" in result:
                return result['candidates'][0]['content']['parts'][0]['text']

                # ❌ error case
            elif "error" in result:
                error_msg = result['error']['message']

                # 🔥 HIGH DEMAND HANDLE
            if "high demand" in error_msg.lower():
                print("Retrying due to high demand...")
                time.sleep(2)
                continue
            else:
                return f"API Error: {error_msg}"

        return "AI server is busy. Please try again later."

    except Exception as e:
        # Handle exceptions
        print("EXCEPTION:", e)
        return "Something went wrong"