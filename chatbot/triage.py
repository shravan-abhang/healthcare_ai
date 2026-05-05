# chatbot/triage.py
import re
from .models import Symptom

def tokenize(text):
    return re.findall(r'\w+', text.lower())

def similarity(a,b):
    if not a or not b: return 0
    a,b = a.lower(), b.lower()
    m = sum(1 for i in range(min(len(a),len(b))) if a[i]==b[i])
    return m / max(len(a), len(b))

def score_for_symptom(tokens, symptom_name):
    score = 0
    s_tokens = symptom_name.lower().split()
    for st in s_tokens:
        for t in tokens:
            if t == st or st in t or similarity(t,st) > 0.75:
                score += 1
    return score

def triage_text(text, max_results=5):
    tokens = tokenize(text)
    results = []
    for s in Symptom.objects.all():
        score = score_for_symptom(tokens, s.name)
        if score>0:
            results.append((s, score))
    results.sort(key=lambda x: x[1], reverse=True)
    total = sum(score for _,score in results) or 1
    differential = []
    for s,sc in results[:max_results]:
        differential.append({
            "name": s.name,
            "prob": int((sc/total)*100),
            "causes": s.possible_causes,
            "cure": s.recommended_cure,
            "medicines": s.medicines,
            "notes": s.notes
        })
    return differential

def get_triage_response(user_message):
    """
    Simple rule-based symptom checker
    """

    msg = user_message.lower()

    if "fever" in msg:
        return "You may have a fever. Stay hydrated and take rest."

    elif "headache" in msg:
        return "It could be due to stress or dehydration. Drink water and rest."

    elif "cough" in msg:
        return "Possible cold or infection. Monitor symptoms and consult if needed."

    elif "stomach" in msg:
        return "Avoid spicy food. Take light diet and stay hydrated."

    else:
        return "Please provide more details about your symptoms."
