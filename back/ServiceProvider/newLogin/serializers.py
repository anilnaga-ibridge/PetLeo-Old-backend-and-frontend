from django.core.files.storage import default_storage
from rest_framework import serializers
from django.utils import timezone

from StaticServices.models import Services, ChildServices
from StaticServices.serializers import ServicesChoicesSerializer
from Plans.models import Plans, PlanChildServicePermission
from Subscription.models import Subscription

from ServiceProvider.models import MainUser
from Boarding.models import Boarder
from Daycare.models import DaycareTaker
from Grooming.models import Groomer
from PetSitterList.models import PetSitter
from PetStoreList.models import PetStore
from Training.models import Trainer
from Veterinary.models import Veterinarian
from Walking.models import Walker

EMPLOYEE_MODELS = [
    MainUser,
    Boarder,
    DaycareTaker,
    Groomer,
    PetSitter,
    PetStore,
    Trainer,
    Veterinarian,
    Walker
]


class ChildServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChildServices
        fields = ['id', 'name']  # Include other fields as needed


class PlanChildServicePermissionSerializer(serializers.ModelSerializer):
    child_service = ChildServiceSerializer()  # To include child service details in the permission data

    class Meta:
        model = PlanChildServicePermission
        fields = ['child_service', 'can_view', 'can_create', 'can_edit', 'can_delete', 'can_view_globally']


class PlanSerializer(serializers.ModelSerializer):
    child_services_permissions = PlanChildServicePermissionSerializer(source='planchildservicepermission_set', many=True)

    class Meta:
        model = Plans
        fields = "__all__"
    

class SubscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subscription  # Import your Subscription model correctly
        fields = ['id', 'start_date', 'end_date', 'status', 'plan']  # whatever fields you need


class RegisterSerializer(serializers.Serializer):
    contact = serializers.CharField(required=True)
    currentPlan = PlanSerializer(required=False)
    fullName = serializers.CharField(required=True)
    email = serializers.EmailField(required=False)
    avatar = serializers.FileField(required=False)
    avatar_size = serializers.CharField(required=False)
    # services = serializers.ListField(
    #     child=serializers.IntegerField(), required=False
    # )
    services_details = ServicesChoicesSerializer(many=True, read_only=True)
    id = serializers.UUIDField(read_only=True)
    is_verified = serializers.BooleanField(default=False)
    otp_created_at = serializers.DateTimeField(read_only=True)
    otp_expiry = serializers.DateTimeField(read_only=True)
    user_role = serializers.CharField(default='serviceProvider')
    is_email_verified = serializers.BooleanField(required=False)
    is_businessOverview_verified = serializers.BooleanField(required=False)
    is_businessDetails_verified = serializers.BooleanField(required=False)
    is_documents_verified = serializers.BooleanField(required=False)
    is_allFields_verified = serializers.BooleanField(required=False)
    business_type = serializers.CharField(required=False)
    business_category = serializers.CharField(required=False)
    business_description = serializers.CharField(required=False)
    business_pan = serializers.CharField(required=False)
    business_name = serializers.CharField(required=False)
    authorised_signatory_pan = serializers.CharField(required=False)
    pan_owner_name = serializers.CharField(required=False)
    billing_label = serializers.CharField(required=False)
    address = serializers.CharField(required=False)
    pincode = serializers.CharField(required=False)
    landmark = serializers.CharField(required=False)
    city = serializers.CharField(required=False)
    state = serializers.CharField(required=False)
    gstIn = serializers.CharField(required=False)
    other_address = serializers.CharField(required=False)
    aadharCardNumber = serializers.CharField(required=False)
    business_registration_proof = serializers.FileField(required=False)
    business_registration_proof_size = serializers.CharField(required=False)
    company_pan_file = serializers.FileField(required=False)
    company_pan_file_size = serializers.CharField(required=False)
    documents = serializers.ListField(child=serializers.DictField(), required=False)
    activity_status = serializers.CharField(required=False)
    createdAt = serializers.DateTimeField(required=False)
    updatedAt = serializers.DateTimeField(required=False)
    
    plans = PlanSerializer(many=True, read_only=True)
    subscriptions = SubscriptionSerializer(many=True, read_only=True)
    currentPlan = serializers.SerializerMethodField()
    # currentPlan = PlanSerializer(read_only=True)

    def validate(self, data):
        contact = data.get('contact')
        if MainUser.objects.filter(contact=contact, is_verified=True).exists():
            raise serializers.ValidationError("User with this contact already exists.")

        # ✅ Check if contact exists in any employee (subuser) model
        for model in EMPLOYEE_MODELS:
            if model.objects.filter(contact=contact).exists():
                raise serializers.ValidationError("Contact already exists in the employee database.")
    
        # Validate services
        service_ids = data.get("services", [])
        if service_ids:
            invalid_services = [
                service_id for service_id in service_ids if not Services.objects.filter(id=service_id).exists()
            ]
            if invalid_services:
                raise serializers.ValidationError(
                    {"services": f"Invalid service IDs: {invalid_services}"}
                )
        return data

    def create(self, validated_data):
        # Fetch the service IDs
        service_ids = validated_data.pop("services", [])
        user = MainUser.objects.create(
            contact=validated_data['contact'],
            fullName=validated_data['fullName']
        )
        # Add services to the user
        services = Services.objects.filter(id__in=service_ids)
        user.services.set(services)
        return user

    def update(self, instance, validated_data):
        service_ids = validated_data.pop("services", [])
        instance.fullName = validated_data.get('fullName', instance.fullName)
        instance.updatedAt = validated_data.get('updatedAt', instance.updatedAt)
        instance.save()
        # Update services
        if service_ids:
            services = Services.objects.filter(id__in=service_ids)
            instance.services.set(services)
        return instance

    def get_currentPlan(self, obj):
        if obj.user_role == 'individual':
            plan_data = [subscription.plan for subscription in obj.subscriptions.all()]
            return PlanSerializer(plan_data, many=True).data
    
        # For company users, return the plan data from their subscriptions
        elif obj.user_role == 'company':
            plan_data = [subscription.plan for subscription in obj.subscriptions.all()]
            return PlanSerializer(plan_data, many=True).data
        
         # If the role is not individual or company, return None
        return None
    
    # def get_currentPlan(self, obj):
    #     """
    #     Returns a single active subscription with plan details flattened — no nested 'plan' key.
    #     """
    #     active_sub = (
    #         obj.subscriptions
    #         .filter(status='active')
    #         .order_by('-start_date')
    #         .first()
    #     )

    #     if active_sub and active_sub.plan:
    #         plan = active_sub.plan
    #         return {
    #             'id': str(active_sub.id),
    #             'title': plan.title,
    #             'description': plan.description,
    #             'start_date': active_sub.start_date,
    #             'end_date': active_sub.end_date,
    #             'status': active_sub.status,
    #             # Add more plan or subscription fields if needed
    #         }

    #     return None

    
    class Meta:
        model = MainUser
        fields = "__all__"


class EmployeeRegisterSerializer(serializers.Serializer):
    fullName = serializers.CharField(max_length=55)
    contact = serializers.CharField(max_length=10)
    email = serializers.EmailField()
    role_name = serializers.CharField(max_length=30)


class LoginSerializer(serializers.Serializer):
    contact = serializers.CharField(required=True)

    def validate(self, data):
        contact = data.get('contact')
        if not contact:
            raise serializers.ValidationError("Contact is required.")

        found_user = None
        found_model = None

        for model in EMPLOYEE_MODELS:
            try:
                found_user = model.objects.get(contact=contact)
                found_model = model
                break
            except model.DoesNotExist:
                continue

        if not found_user:
            raise serializers.ValidationError("User with this contact does not exist.")

        # Common fields — extend per model if needed
        user_data = {
            'id': found_user.id,
            'contact': found_user.contact,
            'fullName': getattr(found_user, 'fullName', ''),
            'user_role': getattr(found_user, 'user_role', 'serviceProvider'),
            'is_verified': getattr(found_user, 'is_verified', False),
            'is_email_verified': getattr(found_user, 'is_email_verified', False),
            'is_businessOverview_verified': getattr(found_user, 'is_businessOverview_verified', False),
            'is_businessDetails_verified': getattr(found_user, 'is_businessDetails_verified', False),
            'is_documents_verified': getattr(found_user, 'is_documents_verified', False),
            'is_allFields_verified': getattr(found_user, 'is_allFields_verified', False),
            'business_type': getattr(found_user, 'business_type', ''),
            'business_category': getattr(found_user, 'business_category', ''),
            'business_description': getattr(found_user, 'business_description', ''),
            'business_pan': getattr(found_user, 'business_pan', ''),
            'business_name': getattr(found_user, 'business_name', ''),
            'authorised_signatory_pan': getattr(found_user, 'authorised_signatory_pan', ''),
            'pan_owner_name': getattr(found_user, 'pan_owner_name', ''),
            'billing_label': getattr(found_user, 'billing_label', ''),
            'address': getattr(found_user, 'address', ''),
            'pincode': getattr(found_user, 'pincode', ''),
            'landmark': getattr(found_user, 'landmark', ''),
            'city': getattr(found_user, 'city', ''),
            'state': getattr(found_user, 'state', ''),
            'gstIn': getattr(found_user, 'gstIn', ''),
            'other_address': getattr(found_user, 'other_address', ''),
            'aadharCardNumber': getattr(found_user, 'aadharCardNumber', ''),
            'business_registration_proof': self.get_file_path(getattr(found_user, 'business_registration_proof', None)),
            'business_registration_proof_size': getattr(found_user, 'business_registration_proof_size', 0),
            'company_pan_file': self.get_file_path(getattr(found_user, 'company_pan_file', None)),
            'company_pan_file_size': getattr(found_user, 'company_pan_file_size', 0),
            'documents': [
                {
                    'type': 'business_registration_proof',
                    'path': self.get_file_path(getattr(found_user, 'business_registration_proof', None)),
                    'size': getattr(found_user, 'business_registration_proof_size', 0),
                },
                {
                    'type': 'company_pan_file',
                    'path': self.get_file_path(getattr(found_user, 'company_pan_file', None)),
                    'size': getattr(found_user, 'company_pan_file_size', 0),
                },
            ],
        }

        # If user has services field (like MainUser)
        if hasattr(found_user, 'services'):
            user_data['services'] = ServicesChoicesSerializer(found_user.services.all(), many=True).data

        data.update(user_data)
        return data

    def get_file_path(self, file_field):
        if file_field and default_storage.exists(file_field.name):
            return file_field.url
        return None


class FetchMainUserSerializer(serializers.Serializer):
    email = serializers.EmailField(required=False)
    contact = serializers.CharField(required=False)
    fullName = serializers.CharField(required=False)
    id = serializers.UUIDField(required=False)
    is_verified = serializers.BooleanField(required=False)
    otp_created_at = serializers.DateTimeField(required=False)
    otp_expiry = serializers.DateTimeField(required=False)
    role = serializers.CharField(default='admin')
    user_role = serializers.CharField(default='serviceProvider')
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
    plan = serializers.CharField(required=False)
    address = serializers.CharField(required=False)

    class Meta:
        model = MainUser
        fields = (
            'id', 'is_verified', 'role', 'contact', 'fullName', 'email', 'role', 'user_role', 'is_email_verified',
            'is_businessOverview_verified', 'is_documents_verified', 'is_businessDetails_verified',
            'is_allFields_verified', 'otp_created_at', 'otp_expiry', 'is_logged_in', 'activity_status', 'plan', 'avatar',
            'avatar_size', 'address')


class UpdateMainUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = MainUser
        fields = ['fullName', 'contact', 'email', 'activity_status', 'user_role', 'address']

    def update(self, instance, validated_data):
        instance.fullName = validated_data.get('fullName', instance.fullName)
        instance.contact = validated_data.get('contact', instance.contact)
        instance.email = validated_data.get('email', instance.email)
        instance.activity_status = validated_data.get('activity_status', instance.activity_status)
        instance.address = validated_data.get('address', instance.address)
        instance.user_role = validated_data.get('user_role', instance.user_role)
        instance.save()
        return instance

