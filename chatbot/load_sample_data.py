# chatbot/load_sample_data.py
def run():
    from .models import Symptom, Hospital
    Symptom.objects.all().delete()
    Hospital.objects.all().delete()

    Symptom.objects.create(
        name="headache",
        possible_causes="Stress, dehydration, migraine, eye strain",
        recommended_cure="Hydration, rest, low light, paracetamol if needed",
        medicines="Paracetamol 500mg; Ibuprofen 200-400mg (if allowed)"
    )
    Symptom.objects.create(
        name="fever",
        possible_causes="Viral infection, flu, dengue, bacterial infection",
        recommended_cure="Rest, fluids, paracetamol; check temp regularly",
        medicines="Paracetamol 500mg"
    )
    Symptom.objects.create(
        name="stomach pain",
        possible_causes="Indigestion, gas, constipation, appendicitis (if RLQ)",
        recommended_cure="ORS, light diet, medical evaluation if severe",
        medicines="Antacids, ORS"
    )

    Hospital.objects.create(name="City General Hospital", city="Pune", lat=18.5204, lon=73.8567, phone="020-123456", emergency=True)
    Hospital.objects.create(name="Central Medical Centre", city="Mumbai", lat=19.0760, lon=72.8777, phone="022-987654", emergency=True)
    print("Sample data loaded")
