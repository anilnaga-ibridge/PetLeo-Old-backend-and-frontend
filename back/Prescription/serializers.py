from rest_framework import serializers
from Prescription.models import Prescription, PrescriptionModuleValue


class PrescriptionModuleValueSerializer(serializers.ModelSerializer):
    class Meta:
        model = PrescriptionModuleValue
        fields = ['module_key', 'selected_values']


class PrescriptionSerializer(serializers.ModelSerializer):
    modules = PrescriptionModuleValueSerializer(many=True)

    class Meta:
        model = Prescription
        fields = '__all__'

    def create(self, validated_data):
        modules_data = validated_data.pop('modules', [])
        prescription = Prescription.objects.create(**validated_data)

        for module_data in modules_data:
            PrescriptionModuleValue.objects.create(prescription=prescription, **module_data)

        return prescription

    def update(self, instance, validated_data):
        modules_data = validated_data.pop('modules', [])

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        # Handle updates or creates of module values
        for module_data in modules_data:
            PrescriptionModuleValue.objects.update_or_create(
                prescription=instance,
                module_key=module_data['module_key'],
                defaults={'selected_values': module_data['selected_values']}
            )

        return instance





























# from rest_framework import serializers
# from .models import (
#     Prescription, Medicine, MedicinePrescription
# )
# from Customers.pets.serializers import PetSerializer
# from Customers.serializers import CustomerSerializer
# from Veterinary.veterinarian_list.serializers import VeterinarianListSerializer


# # class MedicineSerializer(serializers.ModelSerializer):
# #     class Meta:
# #         model = Medicine
# #         fields = ['name', 'company', 'strength']


# # class MedicinePrescriptionSerializer(serializers.ModelSerializer):
# #     medicine = MedicineSerializer()

# #     class Meta:
# #         model = MedicinePrescription
# #         fields = ['medicine', 'dosage', 'instructions']


# class PrescriptionSerializer(serializers.ModelSerializer):
#     # medicine_prescriptions = MedicinePrescriptionSerializer(many=True)

#     class Meta:
#         model = Prescription
#         fields = '__all__'

#     def create(self, validated_data):
#         # meds_data = validated_data.pop('medicine_prescriptions')
#         prescription = Prescription.objects.create(**validated_data)

#         # for med_data in meds_data:
#         #     medicine_data = med_data.pop('medicine')
#         #     medicine, _ = Medicine.objects.get_or_create(**medicine_data)
#         #     MedicinePrescription.objects.create(
#         #         prescription=prescription,
#         #         medicine=medicine,
#         #         **med_data
#         #     )

#         return prescription

#     def update(self, instance, validated_data):
#         # instance.advice = validated_data.get('advice', instance.advice)
#         # instance.complaint = validated_data.get('complaint', instance.complaint)
#         # instance.diagnosis = validated_data.get('diagnosis', instance.diagnosis)
#         # instance.medicine = validated_data.get('medicine', instance.medicine)
#         # instance.medicine_instruction = validated_data.get('medicine_instruction', instance.medicine_instruction)
#         # instance.medicine_dosage = validated_data.get('medicine_dosage', instance.medicine_dosage)
#         # instance.path_labs = validated_data.get('path_labs', instance.path_labs)
#         # instance.history_and_examination = validated_data.get('history_and_examination', instance.history_and_examination)
#         instance.save()

#         # if staff_data is not None:
#         #     instance.staff.set(staff_data)

#         return instance