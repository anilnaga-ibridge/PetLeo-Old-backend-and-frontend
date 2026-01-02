import uuid
from django.db import models, transaction
from django.db.models.signals import pre_save, post_delete
from django.dispatch import receiver
from django.utils import timezone
from ServiceProvider.models import MainUser
from SuperAdmin.models import StaffRoles
from StaticServices.models import Services
from Settings.models import Commission


# Create your models here.
class PetStore(models.Model):
    BOOKING_ACTVITY_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('in_progress', 'In-Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(MainUser, on_delete=models.CASCADE, related_name="petStore_list")
    # serial_number = models.IntegerField(editable=False, unique=True, null=True)
    fullName = models.CharField(max_length=55, null=True, blank=True)
    email = models.EmailField(unique=True)
    contact = models.CharField(max_length=10, blank=True, null=True)
    gender = models.CharField(blank=True, null=True)
    otp = models.CharField(max_length=4, blank=True, null=True)
    otp_created_at = models.DateTimeField(null=True, blank=True)
    otp_expiry = models.DateTimeField(null=True, blank=True)
    password = models.CharField(max_length=500, blank=True, null=True)
    commission = models.ForeignKey(Commission, on_delete=models.SET_NULL, null=True, blank=True)
    petCareCenter = models.JSONField(default=list, null=True, blank=True)
    aboutSelf = models.CharField(max_length=255, blank=True, null=True)
    expert = models.CharField(max_length=100, blank=True, null=True)
    facebookLink = models.URLField(default='', blank=True, null=True)
    instagramLink = models.URLField(default='', blank=True, null=True)
    twitterLink = models.URLField(default='', blank=True, null=True)
    dribbleLink = models.URLField(default='', blank=True, null=True)
    address = models.CharField(max_length=500, blank=True, null=True)
    latitudes = models.CharField(max_length=255, blank=True, null=True)
    longitudes = models.CharField(max_length=255, blank=True, null=True)
    activity_status = models.BooleanField(default=False)
    status = models.CharField(default='pending', choices=BOOKING_ACTVITY_STATUS_CHOICES)
    createdAt = models.DateTimeField(default=timezone.now)
    avatar = models.ImageField(max_length=500, upload_to='PetStore_avatar/', null=True, blank=True)
    avatar_size = models.CharField(max_length=500, blank=True, null=True)
    token = models.CharField(max_length=500, null=True, blank=True)
    reset_password_token = models.CharField(max_length=32, null=True, blank=True)
    reset_password_expiry = models.DateTimeField(null=True, blank=True)
    is_password_created = models.BooleanField(default=False)
    role = models.CharField(default='PetStore')
    role_name = models.CharField(default='Petstore')
    verificationStatus = models.BooleanField(default=False)
    blocked = models.BooleanField(default=False)
    user_role = models.CharField(default='subuser')
    service = models.CharField(default='petstore')
    booking_start = models.DateTimeField(default=timezone.now, null=True, blank=True)
    booking_end = models.DateTimeField(default=timezone.now, null=True, blank=True)
    is_individual = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=True)
    staff_role = models.ManyToManyField(StaffRoles, related_name='petStore', blank=True)
    roles_permissions = models.ForeignKey(StaffRoles, on_delete=models.SET_NULL, null=True, blank=True)
    subscriptions = models.ManyToManyField('Subscription.Subscription',
        blank=True,
        related_name='petstore_subscriptions'
    )
    services = models.ManyToManyField(Services, related_name='petStore', blank=True)
    is_active = models.BooleanField(default=True)
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('pending', 'Pending'),
        ('in_active', 'In Active'),
        ('blocked', 'Blocked'),
    ]
    activity_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_active')

# @receiver(pre_save, sender=PetStore)
# def set_serial_number(sender, instance, **kwargs):
#     if instance._state.adding:  # Only for new records
#         # Increment serial numbers of all existing records
#         with transaction.atomic():
#             sender.objects.all().update(serial_number=models.F('serial_number') + 1)
#         # Set the new record's serial number to 1
#         instance.serial_number = 1
# # def set_serial_number(sender, instance, **kwargs):
# #     if instance._state.adding:  # Only set serial number if the record is new
# #         last_record = sender.objects.order_by('-serial_number').first()
# #         instance.serial_number = (last_record.serial_number + 1) if last_record else 1


# @receiver(post_delete, sender=PetStore)
# def adjust_serial_numbers_on_delete(sender, instance, **kwargs):
#     # Adjust the serial numbers of remaining records after deletion
#     with transaction.atomic():
#         instances = sender.objects.order_by('serial_number')  # Order by ascending serial numbers
#         for index, record in enumerate(instances, start=1):
#             if record.serial_number != index:
#                 record.serial_number = index
#                 record.save(update_fields=['serial_number'])