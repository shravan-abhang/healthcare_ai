import json
import uuid
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Patient, ChatSession, Message, SymptomLog
from .services.ai_service import AIService
from .services.triage_service import TriageService
from .services.hospital_service import HospitalService

# Initialize services
ai_service = AIService()
triage_service = TriageService()
hospital_service = HospitalService()

def home(request):
    # Ensure a session ID exists in the user's session
    if 'chat_session_id' not in request.session:
        request.session['chat_session_id'] = str(uuid.uuid4())
    
    # Try to find or create the session in DB
    session_id = request.session['chat_session_id']
    chat_session, created = ChatSession.objects.get_or_create(session_id=session_id)
    
    # Fetch history
    history = Message.objects.filter(session=chat_session).order_by('created_at')
    
    return render(request, "chatbot/chat.html", {
        "history": history,
        "session_id": session_id
    })

@csrf_exempt
def chat_response(request):
    if request.method == "POST":
        message_text = request.POST.get("message")
        session_id = request.session.get('chat_session_id')
        
        if not message_text:
            return JsonResponse({"error": "Empty message"}, status=400)

        chat_session, _ = ChatSession.objects.get_or_create(session_id=session_id)
        
        # Save user message
        Message.objects.create(session=chat_session, sender='user', text=message_text)
        
        # Get AI response
        # Check for emergency keywords first
        if triage_service.is_emergency(message_text):
            response_text = "⚠️ EMERGENCY DETECTED: If you are experiencing chest pain, difficulty breathing, or severe symptoms, please call emergency services immediately or go to the nearest hospital."
        else:
            response_text = ai_service.get_response(message_text, session=chat_session)
            
        if not response_text:
            response_text = "I'm having some trouble connecting. Please try again or use the Symptom Check feature for immediate help."

        # Save bot message
        Message.objects.create(session=chat_session, sender='bot', text=response_text)

        return JsonResponse({"response": response_text})

@csrf_exempt
def symptom_check(request):
    if request.method == "POST":
        try:
            body = json.loads(request.body)
            message = body.get("message")
            
            # Optionally link to patient if session has one
            session_id = request.session.get('chat_session_id')
            chat_session = ChatSession.objects.filter(session_id=session_id).first()
            patient = chat_session.patient if chat_session else None
            
            analysis, risk_level = triage_service.analyze_symptoms(message, patient=patient)
            
            return JsonResponse({
                "response": analysis,
                "risk_level": risk_level
            })
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

def real_hospitals(request):
    try:
        lat = float(request.GET.get("lat"))
        lng = float(request.GET.get("lng"))
        
        hospitals = hospital_service.get_nearby_hospitals(lat, lng)
        
        if not hospitals:
            return JsonResponse({"hospitals": [], "message": "No hospitals found nearby."})
            
        return JsonResponse({"hospitals": hospitals})
    except Exception as e:
        return JsonResponse({"error": "Failed to fetch hospitals."}, status=500)

@csrf_exempt
def save_patient(request):
    if request.method == "POST":
        name = request.POST.get("name")
        age = request.POST.get("age")
        city = request.POST.get("city")
        email = request.POST.get("email")
        
        patient = Patient.objects.create(name=name, age=age, city=city, email=email)
        
        # Link current session to patient
        session_id = request.session.get('chat_session_id')
        if session_id:
            chat_session = ChatSession.objects.filter(session_id=session_id).first()
            if chat_session:
                chat_session.patient = patient
                chat_session.save()
        
        return JsonResponse({"message": "Profile updated successfully", "patient": {"name": name, "age": age, "city": city}})

def clear_chat(request):
    session_id = request.session.get('chat_session_id')
    if session_id:
        Message.objects.filter(session__session_id=session_id).delete()
    return JsonResponse({"message": "Chat history cleared"})