import uuid

from django.db import models, transaction
from django.db.models.signals import pre_save, post_delete
from django.dispatch import receiver

from django.utils import timezone
from Customers.models import Customer, Pet
from ServiceProvider.models import MainUser
from Settings.models import Commission
from django.contrib.auth.base_user import AbstractBaseUser
from SuperAdmin.models import StaffRoles
from StaticServices.models import Services


class VetCategories(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(MainUser, on_delete=models.CASCADE)
    # serial_number = models.IntegerField(editable=False, unique=True, null=True)
    categoryName = models.CharField(default='', null=True, blank=True)
    categoryImage = models.FileField(max_length=500, upload_to='veterinary_category_image/', null=True, blank=True)
    categoryImage_size = models.CharField(default='', blank=True, null=True)
    status = models.BooleanField(default=False)
    createdAt = models.DateTimeField(default=timezone.now)
    updatedAt = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.categoryName


# Create your models here.
class VetSubCategoryList(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(MainUser, on_delete=models.CASCADE, related_name="vetSubCategory_list")
    # serial_number = models.IntegerField(editable=False, unique=True, null=True)
    category = models.ForeignKey(VetCategories, on_delete=models.SET_NULL, null=True, blank=True, related_name='subcategories')
    subcategoryName = models.CharField(default='', null=True, blank=True)
    subCategoryImage = models.FileField(max_length=500, upload_to='Veterinary_SubCategory_Images/', null=True,
                                        blank=True)
    subCategoryImage_size = models.CharField(default='', blank=True, null=True)
    status = models.BooleanField(default=False)
    createdAt = models.DateTimeField(default=timezone.now)
    updatedAt = models.DateTimeField(default=timezone.now)


class NewVetServiceList(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(MainUser, on_delete=models.CASCADE, related_name="vetServiceFacility_list")
    # serial_number = models.IntegerField(editable=False, unique=True, null=True)
    serviceName = models.CharField(default='', null=True, blank=True)
    staff = models.ManyToManyField('Veterinarian', related_name='vetServices', blank=True)
    serviceDuration = models.CharField(default='', null=True, blank=True)
    serviceImage = models.FileField(upload_to='veterinary_service_image/', null=True, blank=True, max_length=500)
    veterinary_service_image_size = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    defaultPrice = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    category = models.ForeignKey(VetCategories, on_delete=models.SET_NULL, null=True, blank=True, related_name='categories')
    # subcategory = models.ForeignKey(VetSubCategoryList, on_delete=models.CASCADE, related_name='sub_categories')
    description = models.CharField(default='', null=True, blank=True)
    status = models.BooleanField(default=False)
    createdAt = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.serviceName


class Veterinarian(AbstractBaseUser ):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('pending', 'Pending'),
        ('in_active', 'In Active'),
        ('blocked', 'Blocked'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(MainUser, on_delete=models.CASCADE, related_name="veterinarians", null=True)
    fullName = models.CharField(max_length=55, null=True, blank=True)
    email = models.EmailField(max_length=255, null=True, blank=True)
    contact = models.CharField(max_length=10, blank=True, null=True)
    
    otp = models.CharField(max_length=4, blank=True, null=True)
    otp_created_at = models.DateTimeField(null=True, blank=True)
    otp_expiry = models.DateTimeField(null=True, blank=True)
    gender = models.CharField(blank=True, null=True)
    password = models.CharField(max_length=500, blank=True, null=True)
    
    serviceFacility = models.ManyToManyField(NewVetServiceList, related_name='veterinarians', blank=True)
    commission = models.ForeignKey(Commission, on_delete=models.SET_NULL, null=True, blank=True)
    
    petCareCenter = models.CharField(max_length=255, blank=True, null=True)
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
    
    avatar = models.ImageField(max_length=500, upload_to='Veterinarian_avatar/', null=True, blank=True)
    avatar_size = models.CharField(max_length=500, blank=True, null=True)
    
    token = models.CharField(max_length=500, null=True, blank=True)
    reset_password_token = models.CharField(max_length=32, null=True, blank=True)
    reset_password_expiry = models.DateTimeField(null=True, blank=True)
    
    is_password_created = models.BooleanField(default=False)
    
    role = models.CharField(default='veterinarian')
    role_name = models.CharField(default='veterinary')
    
    verificationStatus = models.BooleanField(default=False)
    blocked = models.BooleanField(default=False)
    is_individual = models.BooleanField(default=False)
    user_role = models.CharField(default='subuser')
    activity_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_active')
    
    is_verified = models.BooleanField(default=True)
    staff_role = models.ManyToManyField(StaffRoles, related_name='vet', blank=True)
    roles_permissions = models.ForeignKey(StaffRoles, on_delete=models.SET_NULL, null=True, blank=True)
    subscriptions = models.ManyToManyField('Subscription.Subscription',
        blank=True,
        related_name='vet_subscriptions'
    )
    services = models.ManyToManyField(Services, related_name='vet', blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.fullName


class VeterinaryBooking(models.Model):
    BOOKING_ACTVITY_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('in_progress', 'In-Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(MainUser, on_delete=models.CASCADE, related_name="vetBookings_list")
    # serial_number = models.IntegerField(editable=False, unique=True, null=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    pet = models.ForeignKey(Pet, on_delete=models.SET_NULL, null=True, blank=True)
    veterinarian = models.ForeignKey(Veterinarian, on_delete=models.SET_NULL, null=True, blank=True)
    vetCategory = models.ForeignKey(VetCategories, on_delete=models.SET_NULL, null=True, blank=True)
    vetServiceFacility = models.ForeignKey(NewVetServiceList, on_delete=models.SET_NULL, null=True, blank=True)
    # bookingDate = models.DateField(default='', null=True, blank=True)
    # bookingTime = models.TimeField(default='', null=True, blank=True)
    booking_start = models.DateTimeField(default=timezone.now, null=True, blank=True)
    booking_end = models.DateTimeField(default=timezone.now, null=True, blank=True)
    booking_date_time = models.DateTimeField(default=None, null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    reason = models.CharField(max_length=255, null=True, blank=True)
    medicalReport = models.FileField(upload_to='veterinaryBooking_medicalReport/', null=True, blank=True,
                                     max_length=500)
    medicalReport_size = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    additionalInfo = models.CharField(max_length=255, null=True, blank=True)
    updatedAt = models.DateTimeField(default=timezone.now)
    status = models.CharField(default='pending', choices=BOOKING_ACTVITY_STATUS_CHOICES)
    createdAt = models.DateTimeField(default=timezone.now)
    paymentStatus = models.CharField(default='Pending')
    service = models.CharField(default='veterinary')
    

    def __str__(self):
        return self.id


# @receiver(pre_save, sender=VetCategories)
# @receiver(pre_save, sender=VetSubCategoryList)
# @receiver(pre_save, sender=NewVetServiceList)
# @receiver(pre_save, sender=Veterinarian)
# @receiver(pre_save, sender=VeterinaryBooking)
# def set_serial_number(sender, instance, **kwargs):
#     if instance._state.adding:  # Only for new records
#         # Increment serial numbers of all existing records
#         with transaction.atomic():
#             sender.objects.all().update(serial_number=models.F('serial_number') + 1)
#         # Set the new record's serial number to 1
#         instance.serial_number = 1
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


# @receiver(post_delete, sender=VetCategories)
# @receiver(post_delete, sender=VetSubCategoryList)
# @receiver(post_delete, sender=NewVetServiceList)
# @receiver(post_delete, sender=Veterinarian)
# @receiver(post_delete, sender=VeterinaryBooking)
# def adjust_serial_numbers_on_delete(sender, instance, **kwargs):
#     # Adjust the serial numbers of remaining records after deletion
#     with transaction.atomic():
#         instances = sender.objects.order_by('serial_number')  # Order by ascending serial numbers
#         for index, record in enumerate(instances, start=1):
#             if record.serial_number != index:
#                 record.serial_number = index
#                 record.save(update_fields=['serial_number'])
# def adjust_serial_numbers_on_delete(sender, instance, **kwargs):
#     # Adjust the serial numbers of remaining records after deletion
#     instances = sender.objects.order_by('serial_number')
#     for index, record in enumerate(instances, start=1):
#         if record.serial_number != index:
#             record.serial_number = index
#             record.save()