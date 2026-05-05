# chatbot/models.py
from django.db import models

class Patient(models.Model):
    name = models.CharField(max_length=120, blank=True)
    age = models.PositiveIntegerField(null=True, blank=True)
    city = models.CharField(max_length=120, blank=True)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name or f"Patient {self.id}"

class ChatSession(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='sessions', null=True, blank=True)
    session_id = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Session {self.session_id} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"

class Message(models.Model):
    SENDER_CHOICES = [('user','User'), ('bot','Bot')]
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='messages', null=True, blank=True)
    sender = models.CharField(max_length=10, choices=SENDER_CHOICES)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender}: {self.text[:40]}"

class Symptom(models.Model):
    name = models.CharField(max_length=120, unique=True)
    possible_causes = models.TextField(blank=True)
    recommended_cure = models.TextField(blank=True)
    medicines = models.TextField(blank=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        return self.name

class SymptomLog(models.Model):
    RISK_LEVELS = [('low', 'Low'), ('medium', 'Medium'), ('high', 'High'), ('emergency', 'Emergency')]
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='symptom_logs', null=True, blank=True)
    raw_symptoms = models.TextField()
    analysis = models.TextField()
    risk_level = models.CharField(max_length=20, choices=RISK_LEVELS, default='low')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.risk_level.upper()} - {self.created_at.strftime('%Y-%m-%d')}"

class Hospital(models.Model):
    name = models.CharField(max_length=250)
    city = models.CharField(max_length=120, blank=True)
    lat = models.FloatField(null=True, blank=True)
    lon = models.FloatField(null=True, blank=True)
    phone = models.CharField(max_length=40, blank=True)
    emergency = models.BooleanField(default=False)

    def __str__(self):
        return self.name

class Reminder(models.Model):
    patient = models.ForeignKey(Patient, null=True, blank=True, on_delete=models.CASCADE, related_name='reminders')
    title = models.CharField(max_length=200)
    note = models.TextField(blank=True)
    remind_at = models.DateTimeField()
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} @ {self.remind_at}"
 