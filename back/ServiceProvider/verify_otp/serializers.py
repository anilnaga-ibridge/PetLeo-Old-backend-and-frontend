from rest_framework import serializers

from ServiceProvider.models import MainUser
from StaticServices.serializers import ServicesChoicesSerializer
from Plans.models import Plans, PlanChildServicePermission
from Plans.serializers import PlanSerializer


class ServiceProviderSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=False)
    contact = serializers.CharField(required=False)
    fullName = serializers.CharField(required=False)
    # token = serializers.CharField(required=False)
    id = serializers.UUIDField(required=False)
    is_verified = serializers.BooleanField(required=False)
    otp_created_at = serializers.DateTimeField(required=False)
    otp_expiry = serializers.DateTimeField(required=False)
    role = serializers.CharField(default='admin')
    user_role = serializers.CharField()
    avatar = serializers.FileField(required=False)
    avatar_size = serializers.CharField(required=False)
    # services = ServiceSerializer(many=True, read_only=True)
    is_email_verified = serializers.BooleanField(required=False)
    is_businessOverview_verified = serializers.BooleanField(required=False)
    is_businessDetails_verified = serializers.BooleanField(required=False)
    is_documents_verified = serializers.BooleanField(required=False)
    is_allFields_verified = serializers.BooleanField(required=False)
    is_logged_in = serializers.BooleanField(required=False)
    activity_status = serializers.CharField(required=False)
    plan = serializers.PrimaryKeyRelatedField(queryset=Plans.objects.all(), many=True, required=False)
    currentPlan = serializers.PrimaryKeyRelatedField(queryset=Plans.objects.all(), required=False)
    services = serializers.PrimaryKeyRelatedField(queryset=ServicesChoicesSerializer.Meta.model.objects.all(),
                                                  many=True, required=False)

    # If you want to include detailed data of services
    services_details = ServicesChoicesSerializer(many=True, read_only=True)
    is_main_user = serializers.BooleanField(default=True)

    class Meta:
        model = MainUser
        fields = (
            'id', 'is_verified', 'contact', 'fullName', 'email', 'role', 'user_role',
            'is_email_verified', 'is_businessOverview_verified', 'is_businessDetails_verified',
            'is_allFields_verified', 'is_documents_verified', 'services', 'services_details',
            'otp_created_at', 'otp_expiry', 'is_logged_in', 'activity_status', 'plan', 'currentPlan', 'avatar', 'avatar_size', 'is_main_user',
        )

    # def to_representation(self, instance):
    #     # Custom method to fetch the services related to the user and serialize them correctly
    #     data = super().to_representation(instance)

    #     # If you want to include additional details for services, handle it here
    #     services = instance.services.all()  # Assuming 'services' is a ManyToManyField in MainUser
    #     data['services_details'] = ServicesChoicesSerializer(services, many=True).data

    #     return data
    
    def to_representation(self, instance):
        data = super().to_representation(instance)
        services = instance.services.all()
        data['services_details'] = ServicesChoicesSerializer(services, many=True).data

        current_plan = instance.currentPlan
        if current_plan:
            child_service_permissions = PlanChildServicePermission.objects.filter(plan=current_plan)
        return data
