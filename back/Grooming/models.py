import uuid
from django.db import models, transaction
from django.db.models.signals import pre_save, post_delete
from django.dispatch import receiver
from django.utils import timezone
from CreateCategoriesForAllServices.models import AllCategories
from Customers.models import Customer, Pet
from ServiceProvider.models import MainUser
from Settings.models import Commission
from SuperAdmin.models import StaffRoles
from StaticServices.models import Services


class Categories(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(MainUser,  on_delete=models.SET_NULL, null=True, blank=True)
    # serial_number = models.IntegerField(editable=False, unique=True, null=True)
    categoryName = models.CharField(default='', null=True, blank=True)
    categoryImage = models.FileField(max_length=500, upload_to='grooming_category_image/', null=True, blank=True)
    categoryImage_size = models.CharField(default='', blank=True, null=True)
    status = models.BooleanField(default=False)
    createdAt = models.DateTimeField(default=timezone.now)
    updatedAt = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.categoryName


class GroomingSubCategoryList(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(MainUser, on_delete=models.CASCADE, related_name="grooming_subCategory_list")
    # serial_number = models.IntegerField(editable=False, unique=True, default=1)
    groomingCategory = models.ForeignKey(Categories, on_delete=models.CASCADE, related_name='grooming_subcategories')
    subcategoryName = models.CharField(default='', null=True, blank=True)
    subCategoryImage = models.FileField(max_length=500, upload_to='Grooming_SubCategory_Images/', null=True, blank=True)
    subCategoryImage_size = models.CharField(default='', blank=True, null=True)
    status = models.BooleanField(default=False)
    createdAt = models.DateTimeField(default=timezone.now)
    updatedAt = models.DateTimeField(default=timezone.now)


class GroomingServiceList(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(MainUser, on_delete=models.CASCADE, related_name="groomingService_list")
    # serial_number = models.IntegerField(editable=False, unique=True, default=1)
    staff = models.ManyToManyField('Groomer', related_name='services_facilities', blank=True)
    serviceName = models.CharField(max_length=55, null=True, blank=True)
    serviceDuration = models.CharField(default='', null=True, blank=True)
    serviceImage = models.FileField(upload_to='Grooming_Service_Images/', null=True, blank=True, max_length=500)
    grooming_service_image_size = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    defaultPrice = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    categroy = models.ForeignKey(Categories, on_delete=models.CASCADE)
    description = models.CharField(default='', null=True, blank=True)
    status = models.BooleanField(default=False)
    createdAt = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.serviceName


class Groomer(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(MainUser, on_delete=models.CASCADE, related_name="groomer_list")
    # serial_number = models.IntegerField(editable=False, unique=True, null=True)
    fullName = models.CharField(max_length=55, null=True, blank=True)
    email = models.EmailField(unique=True)
    contact = models.CharField(max_length=10, blank=True, null=True)
    serviceFacility = models.ManyToManyField(GroomingServiceList, related_name='groomer_list', blank=True)
    # serviceFacility = models.ForeignKey(GroomingServiceList, on_delete=models.CASCADE, null=True, blank=True)
    gender = models.CharField(blank=True, null=True)
    password = models.CharField(max_length=500, blank=True, null=True)
    otp = models.CharField(max_length=4, blank=True, null=True)
    otp_created_at = models.DateTimeField(null=True, blank=True)
    otp_expiry = models.DateTimeField(null=True, blank=True)
    commission = models.ForeignKey(Commission,  on_delete=models.SET_NULL, null=True, blank=True)
    petCareCenter = models.CharField(max_length=255, blank=True, null=True)
    # categoryServices = models.CharField(default='', null=True, blank=True)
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
    avatar = models.ImageField(max_length=500, upload_to='Groomer_avatar/', null=True, blank=True)
    avatar_size = models.CharField(max_length=500, blank=True, null=True)
    token = models.CharField(max_length=500, null=True, blank=True)
    reset_password_token = models.CharField(max_length=32, null=True, blank=True)
    reset_password_expiry = models.DateTimeField(null=True, blank=True)
    is_password_created = models.BooleanField(default=False)
    role = models.CharField(default='groomer')
    role_name = models.CharField(default='grooming')
    verificationStatus = models.BooleanField(default=False)
    blocked = models.BooleanField(default=False)
    is_individual = models.BooleanField(default=False)
    user_role = models.CharField(default='subuser')
    is_verified = models.BooleanField(default=True)
    staff_role = models.ManyToManyField(StaffRoles, related_name='grooming', blank=True)
    roles_permissions = models.ForeignKey(StaffRoles, on_delete=models.SET_NULL, null=True, blank=True)
    subscriptions = models.ManyToManyField('Subscription.Subscription',
        blank=True,
        related_name='grooming_subscriptions'
    )
    services = models.ManyToManyField(Services, related_name='grooming_services', blank=True)
    is_active = models.BooleanField(default=True)
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('pending', 'Pending'),
        ('in_active', 'In Active'),
        ('blocked', 'Blocked'),
    ]
    activity_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_active')


    def __str__(self):
        return self.fullName


class GroomingBooking(models.Model):
    BOOKING_ACTVITY_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('in_progress', 'In-Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(MainUser, on_delete=models.CASCADE, related_name="groomingBookings_lists")
    # serial_number = models.IntegerField(editable=False, unique=True, null=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    pet = models.ForeignKey(Pet, on_delete=models.SET_NULL, null=True, blank=True)
    groomer = models.ForeignKey(Groomer, on_delete=models.SET_NULL, null=True, blank=True)
    # groomingCategory = models.ForeignKey(AllCategories, on_delete=models.CASCADE)
    groomingServiceFacility = models.ForeignKey(GroomingServiceList, on_delete=models.SET_NULL, null=True, blank=True)
    bookingDate = models.DateField(default='', null=True, blank=True)
    bookingTime = models.TimeField(default='', null=True, blank=True)
    booking_start = models.DateTimeField(default=timezone.now, null=True, blank=True)
    booking_end = models.DateTimeField(default=timezone.now, null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    additionalInfo = models.CharField(max_length=255, null=True, blank=True)
    updatedAt = models.DateTimeField(default=timezone.now)
    status = models.CharField(default='pending', choices=BOOKING_ACTVITY_STATUS_CHOICES)
    createdAt = models.DateTimeField(default=timezone.now)
    paymentStatus = models.CharField(default='Pending')
    service = models.CharField(default='grooming')

    def __str__(self):
        return self.id


# @receiver(pre_save, sender=GroomingSubCategoryList)
# @receiver(pre_save, sender=GroomingServiceList)
# @receiver(pre_save, sender=Groomer)
# @receiver(pre_save, sender=GroomingBooking)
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


# @receiver(post_delete, sender=GroomingSubCategoryList)
# @receiver(post_delete, sender=GroomingServiceList)
# @receiver(post_delete, sender=Groomer)
# @receiver(post_delete, sender=GroomingBooking)
# def adjust_serial_numbers_on_delete(sender, instance, **kwargs):
#     # Adjust the serial numbers of remaining records after deletion
#     with transaction.atomic():
#         instances = sender.objects.order_by('serial_number')  # Order by ascending serial numbers
#         for index, record in enumerate(instances, start=1):
#             if record.serial_number != index:
#                 record.serial_number = index
#                 record.save(update_fields=['serial_number'])
