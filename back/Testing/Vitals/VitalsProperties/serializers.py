import json
from rest_framework import serializers
from SuperAdmin.models import VitalsProperty


class VitalsPropertySerializer(serializers.ModelSerializer):
    input_type = serializers.ChoiceField(choices=[('number', 'Number'), ('text', 'Text'), ('select', 'Select')], required=False, default='number')

    class Meta:
        model = VitalsProperty
        fields = ['id', 'name', 'unit', 'input_type', 'options', 'created_at', 'updated_at']


    def validate(self, data):
        # name = data.get('name')
        # unit = data.get('unit')
        input_type = data.get('input_type', 'number')
        options = data.get('options')

        # Check for unique constraint manually
        # if VitalsProperty.objects.filter(name=name, unit=unit).exists():
        #     raise serializers.ValidationError({'error': 'A VitalsProperty with this name and unit already exists.'})

        # Validate options if input_type is 'select'
        if input_type == 'select' and not options:
            raise serializers.ValidationError({'error': 'Options are required when input_type is select.'})

        if options:
            try:
                options_list = json.loads(options)
                if not isinstance(options_list, list):
                    raise serializers.ValidationError({'error': 'Options must be a list.'})
            except (TypeError, ValueError):
                raise serializers.ValidationError({'error': 'Invalid JSON format for options.'})

        return data

    def create(self, validated_data):
        instance = VitalsProperty.objects.create(**validated_data)
        return instance

    def update(self, instance, validated_data):
        instance.name = validated_data.get('name', instance.name)
        instance.unit = validated_data.get('unit', instance.unit)
        instance.input_type = validated_data.get('input_type', instance.input_type)
        instance.options = validated_data.get('options', instance.options)
        instance.save()
        return instance
