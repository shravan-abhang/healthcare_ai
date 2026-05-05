from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name='home'),
    path("chat/", views.chat_response, name='chat_response'),
    path("real-hospitals/", views.real_hospitals, name='real_hospitals'),
    path("symptom/", views.symptom_check, name='symptom_check'),
    path("save/", views.save_patient, name='save_patient'),
    path("clear-chat/", views.clear_chat, name='clear_chat'),
]