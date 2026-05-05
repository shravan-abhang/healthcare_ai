import re
from chatbot.models import Symptom, SymptomLog
from .ai_service import AIService

class TriageService:
    def __init__(self):
        self.ai = AIService()

    def analyze_symptoms(self, user_message, patient=None):
        """
        Analyzes symptoms using AI with a fallback to rule-based analysis.
        """
        system_prompt = """
        You are a professional healthcare triage assistant. 
        Analyze the user's symptoms and provide:
        1. Possible conditions (Differential Diagnosis)
        2. Risk Level (Low, Medium, High, Emergency)
        3. Immediate Advice
        4. Whether they should see a doctor urgently.

        If the user mentions chest pain, difficulty breathing, severe bleeding, or loss of consciousness, mark it as EMERGENCY.
        Format your response clearly using headers.
        """

        ai_response = self.ai.get_response(user_message, system_prompt=system_prompt)
        
        if ai_response:
            risk_level = self._extract_risk_level(ai_response)
            # Log the analysis
            SymptomLog.objects.create(
                patient=patient,
                raw_symptoms=user_message,
                analysis=ai_response,
                risk_level=risk_level
            )
            return ai_response, risk_level
        
        # Fallback to rule-based
        return self._rule_based_fallback(user_message)

    def _extract_risk_level(self, text):
        text = text.lower()
        if "emergency" in text: return "emergency"
        if "high risk" in text or "high" in text: return "high"
        if "medium" in text: return "medium"
        return "low"

    def _rule_based_fallback(self, text):
        text = text.lower()
        emergency_keywords = ["chest pain", "breathing", "unconscious", "bleeding", "stroke", "heart attack"]
        
        for kw in emergency_keywords:
            if kw in text:
                return "🚨 EMERGENCY DETECTED. Please call 911 or go to the nearest emergency room immediately. These symptoms require urgent medical attention.", "emergency"
        
        # Simple lookup with basic token matching
        tokens = re.findall(r'\w+', text)
        symptoms = Symptom.objects.all()
        found = []
        
        for s in symptoms:
            s_name = s.name.lower()
            if s_name in text or any(t in s_name for t in tokens if len(t) > 3):
                found.append(f"- **{s.name}**: {s.possible_causes}. <br>Advice: {s.recommended_cure}")
        
        if found:
            resp = "I'm having trouble connecting to my AI brain, but based on my medical database, you might be experiencing:<br><br>" + "<br>".join(found)
            return resp, "medium"
        
        return "I'm unable to analyze your symptoms right now. If you feel unwell, please consult a medical professional.", "low"

    def is_emergency(self, text):
        emergency_keywords = ["chest pain", "shortness of breath", "difficulty breathing", "severe bleeding", "unconscious", "stroke", "heart attack"]
        return any(kw in text.lower() for kw in emergency_keywords)
