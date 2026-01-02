import uuid
from django.db import models
from Customers.models import Pet, Customer
from ServiceProvider.models import MainUser
from Veterinary.models import Veterinarian


class Prescription(models.Model):
    CONSULTANCY_CHOICES = [
        ("in_clinic", "In-Clinic"),
        ("tele", "TeleCommunication"),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    admin = models.ForeignKey(MainUser, on_delete=models.SET_NULL, null=True)
    patient = models.ForeignKey(Pet, on_delete=models.SET_NULL, null=True)
    attending_doctor = models.ForeignKey(Veterinarian, on_delete=models.SET_NULL, null=True)
    owner = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True)
    
    prescribed_date = models.DateField(auto_now_add=True)
    
    # Vitals
    temperature = models.CharField(default='', null=True, blank=True)
    weight = models.CharField(default='', null=True, blank=True)
    blood_pressure = models.CharField(default='', null=True, blank=True)
    
    instructions = models.JSONField(default=list)
    
    # prescribed
    # advice = models.CharField(default='', blank=True, null=True)
    # complaint = models.CharField(default='', blank=True, null=True)
    # medicine = models.CharField(default='', blank=True, null=True)
    # medicine_instructions = models.CharField(default='', blank=True, null=True)
    # medicine_dosage = models.CharField(default='', blank=True, null=True)
    # diagnosis = models.CharField(default='', blank=True, null=True)
    # path_labs = models.CharField(default='', blank=True, null=True)
    # history_and_examination = models.CharField(default='', blank=True, null=True)
    # suggested_pharmacy = models.TextField(blank=True, null=True)
    consultancy_type = models.CharField(max_length=20, choices=CONSULTANCY_CHOICES, default="in_clinic")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Prescription for {self.pet} on {self.prescribed_date}"


class PrescriptionModuleValue(models.Model):
    prescription = models.ForeignKey(Prescription, related_name="modules", on_delete=models.CASCADE)
    module_key = models.CharField(max_length=100)  # e.g., "complaints", "medicine", etc.
    selected_values = models.JSONField(default=dict)  # Holds selected data like: {"symptom": "vomiting", "duration": "2 days"}

    class Meta:
        unique_together = ('prescription', 'module_key')  # Only one entry per module per prescription

    def __str__(self):
        return f"{self.module_key} for {self.prescription_id}"


# class Medicine(models.Model):
#     id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
#     name = models.CharField(max_length=100)
#     company = models.CharField(max_length=100, blank=True, null=True)
#     strength = models.CharField(max_length=50, blank=True, null=True)

#     def __str__(self):
#         return self.name


# class MedicinePrescription(models.Model):
#     id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
#     prescription = models.ForeignKey("Prescription", on_delete=models.CASCADE, related_name="medicine_prescriptions")
#     medicine = models.ForeignKey("Medicine", on_delete=models.CASCADE)
#     dosage = models.CharField(max_length=100)
#     instructions = models.TextField(blank=True, null=True)

#     def __str__(self):
#         return f"{self.medicine.name} - {self.dosage}"

