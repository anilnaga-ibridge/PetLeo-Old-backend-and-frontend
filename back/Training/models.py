import uuid
from django.db import models
from django.utils import timezone

from Customers.models import Customer, Pet
from ServiceProvider.models import MainUser
from Settings.models import Commission
from SuperAdmin.models import StaffRoles
from StaticServices.models import Services


# Create your models here.
class Trainer(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(MainUser, on_delete=models.CASCADE, related_name="trainer_list")
    fullName = models.CharField(max_length=55, null=True, blank=True)
    email = models.EmailField(unique=True)
    contact = models.CharField(max_length=10, blank=True, null=True)
    gender = models.CharField(blank=True, null=True)
    password = models.CharField(max_length=500, blank=True, null=True)
    otp = models.CharField(max_length=4, blank=True, null=True)
    otp_created_at = models.DateTimeField(null=True, blank=True)
    otp_expiry = models.DateTimeField(null=True, blank=True)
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
    status = models.BooleanField(default=False)
    createdAt = models.DateTimeField(default=timezone.now)
    avatar = models.ImageField(max_length=500, upload_to='Trainer_avatar/', null=True, blank=True)
    avatar_size = models.CharField(max_length=500, blank=True, null=True)
    token = models.CharField(max_length=500, null=True, blank=True)
    reset_password_token = models.CharField(max_length=32, null=True, blank=True)
    reset_password_expiry = models.DateTimeField(null=True, blank=True)
    is_password_created = models.BooleanField(default=False)
    role = models.CharField(default='trainer')
    role_name = models.CharField(default='training')
    verificationStatus = models.BooleanField(default=False)
    blocked = models.BooleanField(default=False)
    enableShop = models.BooleanField(default=False)
    is_individual = models.BooleanField(default=False)
    user_role = models.CharField(default='subuser')
    is_verified = models.BooleanField(default=True)
    staff_role = models.ManyToManyField(StaffRoles, related_name='training', blank=True)
    roles_permissions = models.ForeignKey(StaffRoles, on_delete=models.SET_NULL, null=True, blank=True)
    subscriptions = models.ManyToManyField('Subscription.Subscription',
        blank=True,
        related_name='training_subscriptions'
    )
    services = models.ManyToManyField(Services, related_name='training', blank=True)
    is_active = models.BooleanField(default=True)
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('pending', 'Pending'),
        ('in_active', 'In Active'),
        ('blocked', 'Blocked'),
    ]
    activity_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_active')


class TrainingServiceFacility(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(MainUser, on_delete=models.CASCADE, related_name="trainingServiceFacility_list")
    serviceName = models.CharField(max_length=55, null=True, blank=True)
    serviceDuration = models.JSONField(default=dict, null=True, blank=True)
    avatar = models.FileField(upload_to='Training_Service_Images/', null=True, blank=True, max_length=500)
    avatar_size = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    defaultPrice = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    description = models.CharField(default='', null=True, blank=True)
    status = models.BooleanField(default=False)
    createdAt = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.serviceName


class TrainingBooking(models.Model):
    BOOKING_ACTVITY_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('in_progress', 'In-Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(MainUser, on_delete=models.CASCADE, related_name="trainingBookings_list")
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    pet = models.ForeignKey(Pet, on_delete=models.SET_NULL, null=True, blank=True)
    trainer = models.ForeignKey(Trainer, on_delete=models.SET_NULL, null=True, blank=True)
    trainingServiceFacility = models.ForeignKey(TrainingServiceFacility, on_delete=models.SET_NULL, null=True, blank=True)
    booking_date_time = models.DateTimeField(default=None, null=True, blank=True)
    booking_start = models.DateTimeField(default=timezone.now, null=True, blank=True)
    booking_end = models.DateTimeField(default=timezone.now, null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    additionalInfo = models.CharField(max_length=255, null=True, blank=True)
    updatedAt = models.DateTimeField(default=timezone.now)
    status = models.CharField(default='pending', choices=BOOKING_ACTVITY_STATUS_CHOICES)
    createdAt = models.DateTimeField(default=timezone.now)
    paymentStatus = models.CharField(default='Pending')
    duration = models.IntegerField(default=0, null=True, blank=True)
    service = models.CharField(default='training')
    

    def get_service_duration_details(self):
        """
        Retrieves hours, minutes, and price from TrainingServiceFacility's JSON field
        using the stored duration ID.
        """
        if not self.trainingServiceFacility or not self.trainingServiceFacility.serviceDuration:
            return None  # Handle missing data gracefully

        service_durations = self.trainingServiceFacility.serviceDuration  # JSON data (list of dicts)

        # Find the matching duration object based on the 'id'
        duration_data = next((item for item in service_durations if item['id'] == self.duration), None)

        if duration_data:
            # Extract hours, minutes, and price
            return {
                'hours': duration_data.get('hours', 0),
                'minutes': duration_data.get('minutes', 0),
                'price': duration_data.get('price', 0)
            }
        return None  # No matching duration ID found

    def __str__(self):
        return f"Booking #{self.id} - {self.trainingServiceFacility.serviceName}"



# @receiver(pre_save, sender=Trainer)
# @receiver(pre_save, sender=TrainingServiceFacility)
# @receiver(pre_save, sender=TrainingBooking)
# def set_serial_number(sender, instance, **kwargs):
#     if instance._state.adding:  # Only for new records
#         # Increment serial numbers of all existing records
#         with transaction.atomic():
#             sender.objects.all().update(serial_number=models.F('serial_number') + 1)
#         # Set the new record's serial number to 1
#         instance.serial_number = 1


# @receiver(post_delete, sender=Trainer)
# @receiver(post_delete, sender=TrainingServiceFacility)
# @receiver(post_delete, sender=TrainingBooking)
# def adjust_serial_numbers_on_delete(sender, instance, **kwargs):
#     # Adjust the serial numbers of remaining records after deletion
#     with transaction.atomic():
#         instances = sender.objects.order_by('serial_number')  # Order by ascending serial numbers
#         for index, record in enumerate(instances, start=1):
#             if record.serial_number != index:
#                 record.serial_number = index
#                 record.save(update_fields=['serial_number'])
