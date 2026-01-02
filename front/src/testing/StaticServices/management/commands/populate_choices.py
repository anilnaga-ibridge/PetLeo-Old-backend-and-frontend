from django.core.management.base import BaseCommand
from MainApp.models import VeterinaryCategoryChoice, VeterinaryServiceChoice


class Command(BaseCommand):
    help = 'Populate Category and Service Choices'

    def handle(self, *args, **kwargs):
        category_choices = [
            (1, 'general_veterinary_care', 'General Veterinary Care'),
            (2, 'emergency_critical_care', 'Emergency and Critical Care'),
            (3, 'surgery', 'Surgery'),
            (4, 'dentistry', 'Dentistry'),
            (5, 'ophthalmology', 'Ophthalmology'),
            (6, 'cardiology', 'Cardiology'),
            (7, 'neurology', 'Neurology'),
            (8, 'reproductive_medicine', 'Reproductive Medicine'),
            (9, 'radiology_and_imaging', 'Radiology and Imaging'),
            (10, 'video_consultancy', 'Video Consultancy'),
        ]

        service_choices = [
            (1, 'routine_checkups', 'Routine checkups and examinations'),
            (2, 'vaccinations', 'Vaccinations and preventive care'),
            (3, 'parasite_prevention', 'Parasite and prevention'),
            (4, 'nutrition_diet_counselling', 'Nutrition and diet counselling'),
            (5, 'emergency_services', '24/7 emergency services'),
            (6, 'immediate_medical_attention', 'Immediate medical attention for serious injuries or illness'),
            (7, 'intensive_care', 'Intensive care and monitoring for critical cases'),
            (8, 'routing_spaying_neutering', 'Roting spaying and Neutering'),
            (9, 'soft_tissue_surgery', 'Soft Tissue Surgery'),
            (10, 'orthopedic_surgery', 'Orthopedic Surgery'),
            (11, 'dental_checkups_cleanings', 'Dental checkups and cleanings'),
            (12, 'tooth_extractions_oral_surgeries', 'Tooth extractions and oral surgeries'),
            (13, 'dental_disease_treatment_prevention', 'Dental disease treatment and prevention'),
            (14, 'eye_examinations_diagnostics', 'Eye examinations and diagnostics'),
            (15, 'treatment_of_eye_infections', 'Treatment of eye infections and conditions'),
            (16, 'heart_health_assessment', 'Heart health assessment'),
            (17, 'diagnosis_management_heart_diseases', 'Diagnosis and management of heart diseases'),
            (18, 'diagnosis_treatment_of_neurological_disorders', 'Diagnosis and treatment of Neurological Disorders'),
            (19, 'seizure_management', 'Seizure management'),
            (20, 'breeding_management_fertility_testing', 'Breeding management and Fertility Testing'),
            (21, 'pregnancy_birth_assistance', 'Pregnancy and birthing assistance'),
            (22, 'xrays_ultrasounds_diagnostic_purposes', 'X-rays and Ultrasounds for Diagnostic purposes'),
            (23, 'advanced_imaging', 'Advanced Imaging'),
            (24, 'birthdays', 'Birthdays'),
            (25, 'test', 'Test'),
        ]

        VeterinaryCategoryChoice.create_category_choices(category_choices)
        VeterinaryServiceChoice.create_service_choices(service_choices)

        self.stdout.write(self.style.SUCCESS('Successfully populated Veterinary category and service choices'))


