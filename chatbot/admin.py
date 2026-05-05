# chatbot/admin.py
from django.contrib import admin
from .models import Patient, Symptom, Message, Hospital, Reminder

admin.site.register(Patient)
admin.site.register(Symptom)
admin.site.register(Message)
admin.site.register(Hospital)
admin.site.register(Reminder)
