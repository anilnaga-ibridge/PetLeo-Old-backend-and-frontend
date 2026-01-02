import random
import re
import uuid
from datetime import datetime, timedelta, date
import string
from django.contrib.auth.models import AbstractBaseUser, Group, Permission
from django.db import models
from rest_framework.exceptions import ValidationError
from django.utils import timezone

from StaticServices.models import Services
from Plans.models import Plans
# from auth_utils import generate_mainuser_token

def generate_random_id(length=12):
    """Generate a random alphanumeric string of given length."""
    chars = string.ascii_letters + string.digits  # a-z, A-Z, 0-9
    return ''.join(random.choices(chars, k=length))


class MainUser(AbstractBaseUser):
    @property
    def is_authenticated(self):
        return True
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('pending', 'Pending'),
        ('in_active', 'In Active'),
        ('blocked', 'Blocked'),
    ]
    first_name = None
    last_name = None
    last_login = None
    password = None
    USERNAME_FIELD = 'contact'  # Use contact as the login field
    REQUIRED_FIELDS = []  # Remove username from required fields
    # token = models.CharField(max_length=500, null=True, blank=True)
    # token_created_at = models.DateTimeField(null=True, blank=True)
    # token_expiry = models.DateTimeField(null=True, blank=True)
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    # token = models.CharField(max_length=500, null=True, blank=True)
    fullName = models.CharField(max_length=55, null=True, blank=True)
    contact = models.CharField(max_length=10, unique=True)
    email = models.EmailField(unique=False, null=True, blank=True)
    role = models.CharField(max_length=255, null=True, blank=True)
    is_main_user = models.BooleanField(default=True)
    user_role = models.CharField(max_length=20, default='')
    activity_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_active')
    createdAt = models.DateTimeField(default=timezone.now)
    updatedAt = models.DateTimeField(default=timezone.now)
    plan = models.ManyToManyField(Plans, related_name='users', blank=True)
    currentPlan = models.ForeignKey(Plans, related_name='current_users', on_delete=models.SET_NULL, null=True, blank=True)
    subscriptions = models.ManyToManyField('Subscription.Subscription',
        blank=True,
        related_name='main_user_subscriptions'
    )
    planPayment = models.BooleanField(default=False)
    
    otp = models.CharField(max_length=4, blank=True, null=True)
    otp_created_at = models.DateTimeField(null=True, blank=True)
    otp_expiry = models.DateTimeField(null=True, blank=True)
    is_superadmin_registration = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)
    is_email_verified = models.BooleanField(default=False)
    is_logged_in = models.BooleanField(default=False)
    avatar = models.ImageField(upload_to='profile_avatar/', null=True, blank=True)
    avatar_size = models.CharField(max_length=100, blank=True, null=True)
    services = models.ManyToManyField(Services, related_name='users', blank=True)
    is_services_chosen = models.BooleanField(default=False)

    # Business Overview
    business_type = models.CharField(max_length=100, null=True, blank=True)
    business_category = models.CharField(max_length=100, null=True, blank=True)
    business_description = models.CharField(max_length=100, null=True, blank=True)
    is_businessOverview_verified = models.BooleanField(default=False)

    # Business details 
    business_pan = models.CharField(max_length=15, null=True, blank=True)
    business_name = models.CharField(default='', null=True, blank=True)
    authorised_signatory_pan = models.CharField(max_length=15, null=True, blank=True)
    pan_owner_name = models.CharField(max_length=55, null=True, blank=True)
    billing_label = models.CharField(null=True, blank=True)
    address = models.CharField(default='', blank=True)
    pincode = models.CharField(max_length=15, default='', blank=True)
    landmark = models.CharField(default='', blank=True)
    city = models.CharField(default='', blank=True)
    state = models.CharField(default='', blank=True)
    operational_address = models.BooleanField(default=True)
    other_address = models.JSONField(null=True, blank=True)
    gstIn = models.CharField(default='', null=True, blank=True)
    is_businessDetails_verified = models.BooleanField(default=False)

    # Document Verification
    aadharCardNumber = models.CharField(max_length=16, null=True, blank=True)
    business_registration_proof = models.FileField(upload_to='business_registration_proof/', null=True, blank=True)
    business_registration_proof_size = models.CharField(max_length=500, blank=True, null=True)
    company_pan_file = models.FileField(upload_to='company_pan_file/', null=True, blank=True)
    company_pan_file_size = models.CharField(max_length=500, blank=True, null=True)
    is_documents_verified = models.BooleanField(default=False)

    current_step = models.IntegerField(default=0)

    groups = models.ManyToManyField(Group, related_name='serviceProvider_user_set', blank=True)
    user_permissions = models.ManyToManyField(Permission, related_name='serviceProvider_user_set', blank=True)

    is_allFields_verified = models.BooleanField(default=False)
    
    def __str__(self):
        return str(self.id) or self.email

    def generate_otp(self):
        """Generate a secure OTP"""
        self.otp = str(random.SystemRandom().randint(1000, 9999))
        self.otp_created_at = timezone.now()
        self.otp_expiry = self.otp_created_at + timedelta(minutes=15)  # Shorter expiry
        self.save()

    def is_otp_valid(self, otp):
        """Check if OTP is valid."""
        if datetime.now() > self.otp_expiry:
            return False  # Expired
        return self.otp == otp
    
    # def generate_auth_token(self):
    #     self.token = generate_mainuser_token(self)
    #     self.token_expiry = datetime.now() + timedelta(days=30)
    #     self.save()
    #     return self.token
    
    # def generate_auth_token(self):
    #     """Generate a new authentication token with expiration"""
    #     self.token = str(uuid.uuid4())
    #     self.token_created_at = timezone.now()
    #     self.token_expiry = self.token_created_at + timedelta(days=30)  # 30-day expiry
    #     self.save()
    #     return self.token
    
    # def is_token_valid(self, token):
    #     """Check if the provided token is valid and not expired"""
    #     if not self.token or not self.token_expiry:
    #         return False
    #     return self.token == token and timezone.now() < self.token_expiry
    
    # def invalidate_token(self):
    #     """Invalidate the current token"""
    #     self.token = None
    #     self.token_expiry = None
    #     self.save()

    def has_service_permission(self, service_codename):
        return self.services.filter(permission_codename=service_codename).exists()

    def clean(self):
        super().clean()
        if self.business_pan and not self.validate_pan(self.business_pan):
            raise ValidationError({"business_pan": "Invalid PAN format"})
        if self.aadharCardNumber and not self.validate_aadhar(self.aadharCardNumber):
            raise ValidationError({"aadharCardNumber": "Invalid Aadhar number format"})
        if self.gstIn and not self.validate_gstin(self.gstIn):
            raise ValidationError({"gstIn": "Invalid GSTIN format"})
        self.planPayment = True
        self.save()

    @staticmethod
    def validate_pan(pan):
        pattern = re.compile(r'^[A-Z]{5}[0-9]{4}[A-Z]{1}$')
        return pattern.match(pan) is not None

    @staticmethod
    def validate_aadhar(aadhar):
        pattern = re.compile(r'^\d{12}$')
        return pattern.match(aadhar) is not None

    @staticmethod
    def validate_gstin(gstin):
        pattern = re.compile(r'^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$')
        return pattern.match(gstin) is not None

    @property
    def active_subscription(self):
        """Fetch the active subscription if available."""
        return self.subscriptions.filter(status='active').order_by('-start_date').first()

    @property
    def has_active_subscription(self):
        """Check if the user has an active subscription."""
        return self.active_subscription is not None

    def get_active_plan_services(self):
        from Plans.models import PlanChildServicePermission  # Adjust if needed

        active_sub = self.active_subscription
        if not active_sub or not active_sub.plan:
            return Services.objects.none()

        service_ids = PlanChildServicePermission.objects.filter(
            plan=active_sub.plan
        ).values_list('child_service', flat=True).distinct()

        return Services.objects.filter(id__in=service_ids)
    
    def get_active_plans(self):
        return Plans.objects.filter(
            subscriptions__user=self,
            subscriptions__status='active',
            subscriptions__end_date__gte=date.today()
        ).distinct()


class ClientPlanHistory(models.Model):
    user = models.ForeignKey(MainUser, on_delete=models.CASCADE)
    plan = models.ForeignKey(Plans, on_delete=models.CASCADE)
    subscribed_at = models.DateTimeField(auto_now_add=True)
    start_date = models.DateField()
    end_date = models.DateField()
    amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    status = models.CharField(max_length=20, choices=[('active', 'Active'), ('expired', 'Expired')])
    payment_mode = models.CharField(max_length=20, null=True, blank=True)
    transaction_id = models.CharField(max_length=100, null=True, blank=True)


# @receiver(pre_save, sender=MainUser)
# @receiver(pre_save, sender=Subuser)
# def set_serial_number(sender, instance, **kwargs):
#     if instance._state.adding:  # Only for new records
#         # Shift existing serial numbers down starting from the highest serial number
#         existing_records = sender.objects.order_by('-serial_number')
#         for record in existing_records:
#             record.serial_number += 1
#             record.save(update_fields=['serial_number'])
#         # Assign serial_number = 1 to the new record
#         instance.serial_number = 1
# def set_serial_number(sender, instance, **kwargs):
#     if instance._state.adding:  # Only set serial number if the record is new
#         last_record = sender.objects.order_by('-serial_number').first()
#         instance.serial_number = (last_record.serial_number + 1) if last_record else 1


# @receiver(pre_save, sender=MainUser)
# @receiver(pre_save, sender=Subuser)
# def adjust_serial_numbers_on_delete(sender, instance, **kwargs):
#     # Adjust the serial numbers of remaining records after deletion
#     instances = sender.objects.order_by('serial_number')
#     for index, record in enumerate(instances, start=1):
#         if record.serial_number != index:
#             record.serial_number = index
#             record.save()
