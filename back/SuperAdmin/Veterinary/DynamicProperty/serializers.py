from rest_framework import serializers
from SuperAdmin.models import DynamicProperty
from SuperAdmin.Veterinary.DefaultParamValues.serializers import DynamicPropertyValueSerializer


class DynamicPropertySerializer(serializers.ModelSerializer):
    key = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    group = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    values = DynamicPropertyValueSerializer(many=True, read_only=True)
    input_type = serializers.ChoiceField(choices=[('number', 'Number'), ('text', 'Text'), ('select', 'Select')],
                                         required=False, default='number')
    is_identifier = serializers.BooleanField(required=False)
    
    
    class Meta:
        model = DynamicProperty
        fields = "__all__"

    def validate(self, data):
        input_type = data.get('input_type', 'number')

        # Validate options if input_type is 'select'
        if input_type == 'select':
            raise serializers.ValidationError({'error': 'Options are required when input_type is select.'})

        return data

    def create(self, validated_data):
        instance = DynamicProperty.objects.create(**validated_data)
        return instance

    def update(self, instance, validated_data):
        instance.name = validated_data.get('name', instance.name)
        instance.group = validated_data.get('group', instance.group)
        instance.key = validated_data.get('key', instance.key)
        instance.module = validated_data.get('module', instance.module)
        instance.unit = validated_data.get('unit', instance.unit)
        instance.input_type = validated_data.get('input_type', instance.input_type)
        instance.description = validated_data.get('description', instance.description)
        instance.tag = validated_data.get('tag', instance.tag)
        instance.is_identifier = validated_data.get('is_identifier', instance.is_identifier)
        instance.save()
        return instance
