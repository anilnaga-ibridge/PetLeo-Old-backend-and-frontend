from rest_framework import serializers

from ServiceProvider.models import MainUser
from ..models import Commission


class CommissionSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(
        queryset=MainUser.objects.all(),  # Ensure this is properly defined
        required=False
    )

    class Meta:
        model = Commission
        fields = '__all__'

    def validate_name(self, value):
        user = self.context['user']  # Get the user from the context
        if Commission.objects.filter(user=user, name=value).exists():
            raise serializers.ValidationError("A service facility with this name already exists for this user.")
        return value

    def create(self, validated_data):
        user = self.context.get('user')
        validated_data['user'] = user
        return Commission.objects.create(**validated_data)

    def update(self, instance, validated_data):
        instance.title = validated_data.get('title', instance.title)
        instance.commission_value = validated_data.get('commission_value', instance.commission_value)
        instance.commissionType = validated_data.get('commissionType', instance.commissionType)
        instance.type = validated_data.get('type', instance.type)

        instance.save()
        return instance
