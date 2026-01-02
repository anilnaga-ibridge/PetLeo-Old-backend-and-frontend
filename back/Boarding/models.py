import uuid

from django.db import models, transaction
from django.db.models.signals import pre_save, post_delete
from django.dispatch import receiver
from django.utils import timezone

from Customers.models import Customer, Pet
from ServiceProvider.models import MainUser
from Settings.models import Commission, BookingConfiguration
from SuperAdmin.models import StaffRoles
from StaticServices.models import Services


class Boarder(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(MainUser, on_delete=models.CASCADE, related_name="boarder_lists")
    token = models.CharField(max_length=500, null=True, blank=True)
    fullName = models.CharField(max_length=55, blank=True, null=True)
    email = models.EmailField(unique=True)
    contact = models.CharField(max_length=10, blank=True, null=True)
    password = models.CharField(max_length=255, blank=True, null=True)
    otp = models.CharField(max_length=4, blank=True, null=True)
    otp_created_at = models.DateTimeField(null=True, blank=True)
    otp_expiry = models.DateTimeField(null=True, blank=True)
    gender = models.CharField(blank=True, null=True)
    oneDayPrice = models.ForeignKey(BookingConfiguration, on_delete=models.SET_NULL, null=True, blank=True)
    commission = models.ForeignKey(Commission, on_delete=models.SET_NULL, null=True, blank=True)
    petCareCenter = models.CharField(max_length=255, blank=True, null=True)
    aboutSelf = models.CharField(default='', blank=True, null=True)
    expert = models.CharField(default='', blank=True, null=True)
    facebookLink = models.URLField(default='', blank=True, null=True)
    instagramLink = models.URLField(default='', blank=True, null=True)
    twitterLink = models.URLField(default='', blank=True, null=True)
    dribbleLink = models.URLField(default='', blank=True, null=True)
    address = models.CharField(max_length=500, blank=True, null=True)
    latitudes = models.CharField(default='', blank=True, null=True)
    longitudes = models.CharField(default='', blank=True, null=True)
    verificationStatus = models.BooleanField(default=False)
    blocked = models.BooleanField(default=False)
    status = models.BooleanField(default=False)
    enableShop = models.BooleanField(default=False)
    createdAt = models.DateTimeField(default=timezone.now)
    avatar = models.FileField(upload_to='Boarder_avatar/', null=True, blank=True, max_length=500)
    avatar_size = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    reset_password_token = models.CharField(max_length=32, null=True, blank=True)
    reset_password_expiry = models.DateTimeField(null=True, blank=True)
    is_password_created = models.BooleanField(default=False)
    role = models.CharField(default='boarder')
    role_name = models.CharField(default='boarding')
    is_individual = models.BooleanField(default=False)
    user_role = models.CharField(default='subuser')
    is_verified = models.BooleanField(default=True)
    staff_role = models.ManyToManyField(StaffRoles, related_name='boarding', blank=True)
    roles_permissions = models.ForeignKey(StaffRoles, on_delete=models.SET_NULL, null=True, blank=True)
    subscriptions = models.ManyToManyField('Subscription.Subscription',
        blank=True,
        related_name='boarding_subscriptions'
    )
    services = models.ManyToManyField(Services, related_name='boarding', blank=True)
    is_active = models.BooleanField(default=True)
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('pending', 'Pending'),
        ('in_active', 'In Active'),
        ('blocked', 'Blocked'),
    ]
    activity_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_active')
    def __str__(self):
        return self.email

    def assign_boarding_price(self):
        """Assign the pet boarding price from BookingConfiguration to the boarder."""
        if self.oneDayPrice:  # Check if `oneDayPrice` (BookingConfiguration) exists
            # Access the `petBoardingAmountPerDay` from the related BookingConfiguration
            self.petBoardingAmountPerDay = self.oneDayPrice.petBoardingAmountPerDay
            self.save()


class ServiceFacility(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(MainUser, on_delete=models.CASCADE, related_name="boarding_service_facilities")
    # serial_number = models.IntegerField(editable=False, unique=True, null=True)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    status = models.BooleanField(default=False)
    createdBy = models.CharField(default=user)
    createdAt = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.name


class Booking(models.Model):
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
    ]
    BOOKING_ACTVITY_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('in_progress', 'In-Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(MainUser, on_delete=models.CASCADE, related_name="boarding_bookings")
    boarder = models.ForeignKey(Boarder, on_delete=models.SET_NULL, null=True, blank=True)
    additionalFacility = models.ManyToManyField(ServiceFacility)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE)
    booking_start = models.DateTimeField(default=timezone.now, null=True, blank=True)
    booking_end = models.DateTimeField(default=timezone.now, null=True, blank=True)
    updatedAt = models.DateTimeField(default=timezone.now)
    status = models.CharField(default='pending', choices=BOOKING_ACTVITY_STATUS_CHOICES, null=True, blank=True)
    paymentStatus = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    dropAndPickupAddresses = models.CharField(max_length=255, null=True, blank=True)
    additionalInfo = models.CharField(max_length=255, null=True, blank=True)
    createdAt = models.DateTimeField(default=timezone.now)
    service = models.CharField(default='boarding')

    def __str__(self):
        return self.id


# @receiver(pre_save, sender=Boarder)
# @receiver(pre_save, sender=ServiceFacility)
# @receiver(pre_save, sender=Booking)
# def set_serial_number(sender, instance, **kwargs):
#     if instance._state.adding:  # Only for new records
#         # Increment serial numbers of all existing records
#         with transaction.atomic():
#             sender.objects.all().update(serial_number=models.F('serial_number') + 1)
#         # Set the new record's serial number to 1
#         instance.serial_number = 1


# @receiver(post_delete, sender=Boarder)
# @receiver(post_delete, sender=ServiceFacility)
# @receiver(post_delete, sender=Booking)
# def adjust_serial_numbers_on_delete(sender, instance, **kwargs):
#     # Adjust the serial numbers of remaining records after deletion
#     with transaction.atomic():
#         instances = sender.objects.order_by('serial_number')  # Order by ascending serial numbers
#         for index, record in enumerate(instances, start=1):
#             if record.serial_number != index:
#                 record.serial_number = index
#                 record.save(update_fields=['serial_number'])