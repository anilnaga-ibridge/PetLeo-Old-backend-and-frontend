# from rest_framework import serializers
# from django.contrib.contenttypes.models import ContentType
# from ServiceProvider.models import MainUser
# from SuperAdmin.models import SuperAdmin, DynamicValue, DynamicProperty
# from Customers.models import Pet
# from django.utils import timezone


# class DynamicValueEntrySerializer(serializers.Serializer):
#     property = serializers.PrimaryKeyRelatedField(queryset=DynamicProperty.objects.all())
#     value = serializers.CharField()
    
#     def to_internal_value(self, data):
#         """
#         Ensure property is resolved to a DynamicProperty instance.
#         """
#         data = super().to_internal_value(data)

#         if isinstance(data['property'], str):  # If property is passed as a string (UUID)
#             try:
#                 data['property'] = DynamicProperty.objects.get(id=data['property'])
#             except DynamicProperty.DoesNotExist:
#                 raise serializers.ValidationError({"property": "Invalid property ID."})

#         return data


# class DynamicValueSerializer(serializers.Serializer):
#     pet = serializers.PrimaryKeyRelatedField(queryset=Pet.objects.all())
#     value = serializers.CharField()
    
#     class Meta:
#         model = DynamicValue
#         fields = "__all__"

#     def validate(self, data):
#         """
#         Ensures that property values align with their expected input types.
#         """
#         errors = []
#         for value_data in data['values']:
#             prop = value_data['property']
#             val = value_data['value']

#             if prop.input_type == 'number':
#                 try:
#                     float(val)  # Ensure it's a number
#                 except ValueError:
#                     errors.append(f"Invalid number value for {prop.name}")

#             elif prop.input_type == 'select':
#                 options = prop.options if prop.options else []
#                 if val not in options:
#                     errors.append(f"Invalid selection for {prop.name}. Must be one of {options}.")

#         if errors:
#             raise serializers.ValidationError({"value_errors": errors})

#         return data

#     def create(self, validated_data):
#         """
#         Creates multiple DynamicValue instances from the `values` array.
#         """
#         pet = validated_data['pet']
#         values = validated_data['values']
#         user = self.context['user']  # User is passed via context

#         dynamic_values = [
#             DynamicValue(user=user, pet=pet, property=value_data['property'], value=value_data['value'])
#             for value_data in values
#         ]

#         return DynamicValue.objects.bulk_create(dynamic_values)
    
#     def update(self, instance, validated_data):
#         """
#         Updates a single DynamicValue instance.
#         """
#         values_data = validated_data.get('values', [])

#         # If multiple values are provided, handle them accordingly
#         if isinstance(instance, list):  # In case multiple instances were passed
#             updated_instances = []
#             for inst, value_data in zip(instance, values_data):
#                 inst.value = value_data.get('value', inst.value)
#                 inst.property = value_data.get('property', inst.property)  # If updating property
#                 inst.updated_at = timezone.now()
#                 inst.save()
#                 updated_instances.append(inst)
#             return updated_instances

#         # Single instance update
#         if values_data:
#             value_data = values_data[0]  # Assuming only one update for a single instance
#             instance.value = value_data.get('value', instance.value)
#             instance.property = value_data.get('property', instance.property)  # If updating property

#         instance.updated_at = timezone.now()
#         instance.save()
#         return instance
