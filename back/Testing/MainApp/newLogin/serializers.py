from django.core.files.storage import default_storage
from rest_framework import serializers
from ..models import MainUser


# class ServiceSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Service
#         fields = '__all__'


# class RegisterSerializer(serializers.Serializer):
#     contact = serializers.CharField(required=True)
#     contactName = serializers.CharField(required=True)
#     id = serializers.UUIDField(read_only=True)
#     is_verified = serializers.BooleanField(default=False)
#     otp_created_at = serializers.DateTimeField(read_only=True)
#     otp_expiry = serializers.DateTimeField(read_only=True)
#     role = serializers.CharField(read_only=True)
#     user_role = serializers.CharField(default='serviceProvider')
#     is_email_verified = serializers.BooleanField(required=False)
#     is_businessOverview_verified = serializers.BooleanField(required=False)
#     is_businessDetails_verified = serializers.BooleanField(required=False)
#     is_allFields_verified = serializers.BooleanField(required=False)
#
#     def validate(self, data):
#         contact = data.get('contact')
#         contactName = data.get('contactName')
#
#         if not contact or not contactName:
#             raise serializers.ValidationError("Both 'contact' and 'contactName' are required.")
#
#         user, created = MainUser.objects.get_or_create(contact=contact)
#
#         if not created:
#             raise serializers.ValidationError("User with this contact already exists.")
#
#         user.contactName = contactName
#         user.save()
#         data.update({
#             'id': user.id,
#             'role': user.role,
#             'user_role': user.user_role,
#             'contact': user.contact,
#             'contactName': user.contactName,
#             'is_verified': user.is_verified,
#             'token': user.token,
#             'is_email_verified': user.is_email_verified,
#             'is_businessOverview_verified': user.is_businessOverview_verified,
#             'is_businessDetails_verified': user.is_businessDetails_verified,
#             'is_allFields_verified': user.is_allFields_verified,
#             'business_type': user.business_type,
#             'business_category': user.business_category,
#             'business_description': user.business_description,
#             'business_pan': user.business_pan,
#             'business_name': user.business_name,
#             'authorised_signatory_pan': user.authorised_signatory_pan,
#             'pan_owner_name': user.pan_owner_name,
#             'billing_label': user.billing_label,
#             'address': user.address,
#             'pincode': user.pincode,
#             'landmark': user.landmark,
#             'city': user.city,
#             'state': user.state,
#             'gstIn': user.gstIn,
#             'other_address': user.other_address,
#             'aadharCardNumber': user.aadharCardNumber,
#             'business_registration_proof': self.get_file_path(user.business_registration_proof),
#             'business_registration_proof_size': user.business_registration_proof_size,
#             'company_pan_file': self.get_file_path(user.company_pan_file),
#             'company_pan_file_size': user.company_pan_file_size,
#             'documents': [
#                 {
#                     'type': 'business_registration_proof',
#                     'path': self.get_file_path(user.business_registration_proof),
#                     'size': user.business_registration_proof_size,
#                 },
#                 {
#                     'type': 'company_pan_file',
#                     'path': self.get_file_path(user.company_pan_file),
#                     'size': user.company_pan_file_size,
#                 },
#             ],
#         })
#
#         return data
#
#     def get_file_path(self, file_field):
#         if file_field and default_storage.exists(file_field.name):
#              return file_field.url
#         return None
class RegisterSerializer(serializers.Serializer):
    contact = serializers.CharField(required=True)
    contactName = serializers.CharField(required=True)

    def validate(self, data):
        contact = data.get('contact')

        # Check if a user with this contact already exists
        if MainUser.objects.filter(contact=contact, is_verified=True).exists():
            raise serializers.ValidationError("User with this contact already exists.")

        return data

    def create(self, validated_data):
        return MainUser.objects.create(**validated_data)


class LoginSerializer(serializers.Serializer):
    contact = serializers.CharField(required=True)
    contactName = serializers.CharField(required=False)
    id = serializers.UUIDField(read_only=True)
    is_verified = serializers.BooleanField(default=False)
    otp_created_at = serializers.DateTimeField(read_only=True)
    otp_expiry = serializers.DateTimeField(read_only=True)
    role = serializers.CharField(read_only=True)
    user_role = serializers.CharField(default='serviceProvider')
    is_email_verified = serializers.BooleanField(required=False)
    is_businessOverview_verified = serializers.BooleanField(required=False)
    is_businessDetails_verified = serializers.BooleanField(required=False)
    is_documents_verified = serializers.BooleanField(required=False)
    is_allFields_verified = serializers.BooleanField(required=False)

    def validate(self, data):
        contact = data.get('contact')
        contactName = data.get('contactName')

        if not contact:
            raise serializers.ValidationError("Contact is required.")

        try:
            user = MainUser.objects.get(contact=contact)
        except MainUser.DoesNotExist:
            raise serializers.ValidationError("User with this contact does not exist.")

        if contactName:
            user.contactName = contactName
            user.save()

        data.update({
            'id': user.id,
            'role': user.role,
            'user_role': user.user_role,
            'email': user.email,
            'contact': user.contact,
            'contactName': user.contactName,
            'is_verified': user.is_verified,
            'token': user.token,
            'is_email_verified': user.is_email_verified,
            'is_businessOverview_verified': user.is_businessOverview_verified,
            'is_businessDetails_verified': user.is_businessDetails_verified,
            'is_documents_verified': user.is_documents_verified,
            'is_allFields_verified': user.is_allFields_verified,
            'business_type': user.business_type,
            'business_category': user.business_category,
            'business_description': user.business_description,
            'business_pan': user.business_pan,
            'business_name': user.business_name,
            'authorised_signatory_pan': user.authorised_signatory_pan,
            'pan_owner_name': user.pan_owner_name,
            'billing_label': user.billing_label,
            'address': user.address,
            'pincode': user.pincode,
            'landmark': user.landmark,
            'city': user.city,
            'state': user.state,
            'gstIn': user.gstIn,
            'other_address': user.other_address,
            'aadharCardNumber': user.aadharCardNumber,
            'business_registration_proof': self.get_file_path(user.business_registration_proof),
            'business_registration_proof_size': user.business_registration_proof_size,
            'company_pan_file': self.get_file_path(user.company_pan_file),
            'company_pan_file_size': user.company_pan_file_size,
            'documents': [
                {
                    'type': 'business_registration_proof',
                    'path': self.get_file_path(user.business_registration_proof),
                    'size': user.business_registration_proof_size,
                },
                {
                    'type': 'company_pan_file',
                    'path': self.get_file_path(user.company_pan_file),
                    'size': user.company_pan_file_size,
                },
            ],
        })

        return data

    def get_file_path(self, file_field):
        if file_field and default_storage.exists(file_field.name):
            return file_field.url
        return None


class FetchMainUserSerializer(serializers.Serializer):
    email = serializers.EmailField(required=False)
    contact = serializers.CharField(required=False)
    contactName = serializers.CharField(required=False)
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
    status = serializers.CharField(required=False)
    plan = serializers.CharField(required=False)
    address = serializers.CharField(required=False)

    class Meta:
        model = MainUser
        fields = (
            'id', 'is_verified', 'role', 'contact', 'contactName', 'email', 'role', 'user_role', 'is_email_verified',
            'is_businessOverview_verified', 'is_documents_verified', 'is_businessDetails_verified',
            'is_allFields_verified', 'otp_created_at', 'otp_expiry', 'is_logged_in', 'status', 'plan', 'avatar',
            'avatar_size', 'address')


class UpdateMainUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = MainUser
        fields = ['contactName', 'contact', 'email', 'status', 'user_role', 'address']

    def update(self, instance, validated_data):
        instance.contactName = validated_data.get('contactName', instance.contactName)
        instance.contact = validated_data.get('contact', instance.contact)
        instance.email = validated_data.get('email', instance.email)
        instance.status = validated_data.get('status', instance.status)
        instance.address = validated_data.get('address', instance.address)
        instance.user_role = validated_data.get('user_role', instance.user_role)
        instance.save()
        return instance

