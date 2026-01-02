import re
import uuid

from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import AbstractUser, Group, Permission, PermissionsMixin
from django.db import models
from rest_framework.exceptions import ValidationError
from django.utils import timezone


# ------------------------Service Provider------------------------------------------------------------------------------
class MainUser(AbstractUser):
    first_name = None
    last_name = None
    last_login = None
    username = None
    password = None
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    token = models.CharField(max_length=500, null=True, blank=True)
    contactName = models.CharField(max_length=55, null=True, blank=True)
    contact = models.CharField(max_length=10, unique=True, default='')
    email = models.EmailField(unique=False, null=True, blank=True)
    user_role = models.CharField(max_length=20, default='admin')
    user_role = models.CharField(max_length=20, default='serviceProvider')
    status = models.CharField(default='', null=True, blank=True)
    plan = models.CharField(default='', null=True, blank=True)
    otp = models.CharField(max_length=4, blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    is_email_verified = models.BooleanField(default=False)
    otp_created_at = models.DateTimeField(null=True, blank=True)
    otp_expiry = models.DateTimeField(null=True, blank=True)
    is_logged_in = models.BooleanField(default=False)
    avatar = models.ImageField(upload_to='profile_avatar/', null=True, blank=True)
    avatar_size = models.CharField(max_length=100, blank=True, null=True)
    # services = models.ManyToManyField('Service', related_name='users')

    # Business Overview
    business_type = models.CharField(max_length=100, null=True, blank=True)
    business_category = models.CharField(max_length=100, null=True, blank=True)
    business_description = models.CharField(max_length=100, null=True, blank=True)
    is_businessOverview_verified = models.BooleanField(default=False)

    # Business details
    business_pan = models.CharField(max_length=10, null=True, blank=True)
    business_name = models.CharField(default='', null=True, blank=True)
    authorised_signatory_pan = models.CharField(max_length=10, null=True, blank=True)
    pan_owner_name = models.CharField(max_length=10, null=True, blank=True)
    billing_label = models.CharField(null=True, blank=True)
    address = models.CharField(default='', blank=True)
    pincode = models.CharField(max_length=10, default='', blank=True)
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

    groups = models.ManyToManyField(Group, related_name='mainapp_user_set', blank=True)
    user_permissions = models.ManyToManyField(Permission, related_name='mainapp_user_set', blank=True)

    is_allFields_verified = models.BooleanField(default=False)

    # def has_service_permission(self, service_codename):
    #     return self.services.filter(permission_codename=service_codename).exists()
    
    def update_access_token(self, token):
        self.access_token = token
        self.status = "active"
        self.save()

    def clean(self):
        super().clean()
        if self.business_pan and not self.validate_pan(self.business_pan):
            raise ValidationError({"business_pan": "Invalid PAN format"})
        if self.aadharCardNumber and not self.validate_aadhar(self.aadharCardNumber):
            raise ValidationError({"aadharCardNumber": "Invalid Aadhar number format"})
        if self.gstIn and not self.validate_gstin(self.gstIn):
            raise ValidationError({"gstIn": "Invalid GSTIN format"})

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


class Subuser(models.Model):
    first_name = None
    last_name = None
    last_login = None
    username = None
    objects = None
    # is_superuser = None
    # is_staff = None
    mainUser = models.ForeignKey(MainUser, on_delete=models.CASCADE)
    # username = models.CharField(max_length=100)
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    token = models.CharField(max_length=500, null=True, blank=True)
    user_role = models.CharField(max_length=20, default='subuser')
    fullname = models.CharField(max_length=50)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=128, null=True, blank=True)
    # company = models.CharField(max_length=100)
    # country = models.CharField(max_length=100, default='India')
    contact = models.CharField(max_length=10)
    user_role = models.CharField(max_length=20, default='')
    # plan = models.CharField(max_length=20, default='')
    status = models.CharField(max_length=20, default='')
    # billing = models.CharField(max_length=100, default='Auto Debit')
    avatar = models.ImageField(upload_to='subuser-avatar/', blank=True, null=True, default='')
    is_subuser_created_password = models.BooleanField(default=False)

    groups = models.ManyToManyField(
        'auth.Group',
        related_name='subuser_set',  # Unique related_name
        blank=True
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='subuser_permissions',  # Unique related_name
        blank=True
    )


# ------------------------Super Admin------------------------------------------------------------------------------
class SuperAdminManager(BaseUserManager):
    def create_superadmin(self, email, contact, password=None):
        if not email:
            raise ValueError("SuperAdmins must have an email address")
        if not contact:
            raise ValueError("SuperAdmins must have a contact number")

        superadmin = self.model(
            email=self.normalize_email(email),
            contact=contact,
        )

        superadmin.set_password(password)
        superadmin.save(using=self._db)
        return superadmin


class SuperAdmin(AbstractBaseUser):
    email = models.EmailField(max_length=255, unique=True)
    contact = models.CharField(max_length=15, unique=True)
    first_name = models.CharField(max_length=30, blank=True)
    last_name = models.CharField(max_length=30, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=True)
    is_superuser = models.BooleanField(default=True)
    user_role = models.CharField(default='superAdmin')

    objects = SuperAdminManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['contact']

    def __str__(self):
        return self.email

    def has_perm(self, perm, obj=None):
        return True

    def has_module_perms(self, app_label):
        return True


# class Service(models.Model):
#     id = models.CharField(primary_key=True, default='', editable=False)
#     name = models.CharField(max_length=100, unique=True)
#     permission_codename = models.CharField(max_length=100, unique=True)
#
#     def __str__(self):
#         return self.name


# ------------------------ Customer ------------------------------------------------------------------------------------
class CustomerModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    token = models.CharField(max_length=500, null=True, blank=True)
    reset_password_token = models.CharField(max_length=32, null=True, blank=True)
    reset_password_expiry = models.DateTimeField(null=True, blank=True)
    fullName = models.CharField(max_length=55, null=True, blank=True)
    email = models.EmailField(unique=True)
    contact = models.CharField(max_length=10, null=True, blank=True)
    password = models.CharField(max_length=500, null=True, blank=True)
    gender = models.CharField(max_length=50, null=True, blank=True)
    avatar = models.FileField(upload_to='Customer_avatar/', null=True, blank=True, max_length=500)
    avatar_size = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    # pets = models.JSONField(default=dict, blank=True, null=True)
    address = models.CharField(max_length=255, blank=True, null=True)
    createdAt = models.DateTimeField(default=timezone.now)
    status = models.CharField(default='', null=True, blank=True)
    is_verified = models.BooleanField(default=False)
    user_role = models.CharField(default='customer')

    def save(self, *args, **kwargs):
        if not self.reset_password_expiry:
            self.reset_password_expiry = timezone.now()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.fullName


class PetModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(CustomerModel, on_delete=models.CASCADE)
    petName = models.CharField(default='', null=True, blank=True)
    petType = models.CharField(default='', null=True, blank=True)
    breed = models.CharField(default='', null=True, blank=True)
    dateOfBirth = models.CharField(max_length=55, null=True, blank=True)
    age = models.IntegerField(null=True, blank=True)
    gender = models.CharField(max_length=55, null=True, blank=True)
    weight = models.DecimalField(max_digits=10, decimal_places=2)
    weightUnit = models.CharField(default='', null=True, blank=True)
    height = models.DecimalField(max_digits=10, decimal_places=2)
    heightUnit = models.CharField(default='', null=True, blank=True)
    additionalInfo = models.CharField(default='', null=True, blank=True)
    status = models.BooleanField(default=False)
    avatar = models.FileField(upload_to='Pet_avatar/', null=True, blank=True, max_length=500)
    avatar_size = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    createdAt = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.petName


# --------------------------------Services------------------------------------------------------------------------------

class Services(models.Model):
    id = models.AutoField(primary_key=True)  # Auto-incrementing primary key
    name = models.CharField(max_length=255)
    display = models.CharField(max_length=255)

    @classmethod
    def create_service_choices(cls, choices):
        for _, choice_name, choice_display in choices:
            cls.objects.update_or_create(name=choice_name, defaults={'display': choice_display})

    def __str__(self):
        try:
            return self.name
        except Exception as e:
            print(f"Error in __str__ for Services: {e}")
            return str(self.id)


# ---------------------------------------- All Categories --------------------------------------------------------------
class AllCategories(models.Model):
    id = models.AutoField(primary_key=True)
    services = models.ForeignKey(Services, on_delete=models.CASCADE)
    categoryName = models.CharField(default='', null=True, blank=True)
    categoryImage = models.FileField(max_length=500, upload_to='Category_Images/', null=True, blank=True)
    categoryImage_size = models.CharField(default='', blank=True, null=True)
    # subCategory = models.CharField(default='', null=True, blank=True)
    status = models.BooleanField(default=False)
    createdAt = models.DateTimeField(default=timezone.now)
    updatedAt = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.categoryName


# ------------------------Boarder/Boarder Booking/Service Facility------------------------------------------------------
class BoarderList(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    token = models.CharField(max_length=500, null=True, blank=True)
    fullName = models.CharField(max_length=55, blank=True, null=True)
    email = models.EmailField(unique=True)
    contact = models.CharField(max_length=10, blank=True, null=True)
    password = models.CharField(max_length=255, blank=True, null=True)
    gender = models.CharField(blank=True, null=True)
    oneDayPrice = models.DecimalField(max_digits=10, decimal_places=2)
    commission = models.JSONField(default=list, blank=True, null=True)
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
    user_role = models.CharField(default='boarder')

    def __str__(self):
        return self.email


class BoardingServiceFacility(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    status = models.BooleanField(default=False)
    createdBy = models.CharField(default='Super Admin')
    createdAt = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.name


class BoardingBookingModel(models.Model):
    id = models.AutoField(primary_key=True)
    boarder = models.ForeignKey(BoarderList, on_delete=models.CASCADE)
    additionalFacility = models.ManyToManyField(BoardingServiceFacility)
    customer = models.ForeignKey(CustomerModel, on_delete=models.CASCADE)
    pet = models.ForeignKey(PetModel, on_delete=models.CASCADE)
    dropOffDate = models.CharField(default='', null=True, blank=True)
    dropOffTime = models.CharField(default='', null=True, blank=True)
    pickupDate = models.CharField(default='', null=True, blank=True)
    pickupTime = models.CharField(default='', null=True, blank=True)
    updatedAt = models.DateTimeField(default=timezone.now)
    status = models.CharField(max_length=55, null=True, blank=True)
    paymentStatus = models.CharField(max_length=55, null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    dropAndPickupAddresses = models.CharField(max_length=255, null=True, blank=True)
    additionalInfo = models.CharField(max_length=255, null=True, blank=True)
    createdAt = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.id


# -------------------------------------------- Veterinary --------------------------------------------------------------


class VetSubCategoryList(models.Model):
    id = models.AutoField(primary_key=True)
    category = models.ForeignKey(AllCategories, on_delete=models.CASCADE, related_name='subcategories')
    subcategoryName = models.CharField(default='', null=True, blank=True)
    subCategoryImage = models.FileField(max_length=500, upload_to='Veterinary_SubCategory_Images/', null=True,
                                        blank=True)
    subCategoryImage_size = models.CharField(default='', blank=True, null=True)
    status = models.BooleanField(default=False)
    createdAt = models.DateTimeField(default=timezone.now)
    updatedAt = models.DateTimeField(default=timezone.now)


class NewVetServiceList(models.Model):
    id = models.AutoField(primary_key=True)
    serviceName = models.CharField(default='', null=True, blank=True)
    staff = models.ManyToManyField('Veterinarian', related_name='vetServices', blank=True)
    serviceDuration = models.CharField(default='', null=True, blank=True)
    serviceImage = models.FileField(upload_to='veterinary_service_image/', null=True, blank=True, max_length=500)
    veterinary_service_image_size = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    defaultPrice = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    category = models.ForeignKey(AllCategories, on_delete=models.CASCADE, related_name='categories')
    subcategory = models.ForeignKey(VetSubCategoryList, on_delete=models.CASCADE, related_name='sub_categories')
    description = models.CharField(default='', null=True, blank=True)
    status = models.BooleanField(default=False)
    createdAt = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.serviceName


class Veterinarian(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    fullName = models.CharField(max_length=55, null=True, blank=True)
    email = models.EmailField(unique=True)
    contact = models.CharField(max_length=10, blank=True, null=True)
    # services = models.ManyToManyField(VeterinaryServiceChoice, related_name='veterinarians', blank=True)
    serviceFacility = models.ForeignKey(NewVetServiceList, on_delete=models.CASCADE)
    gender = models.CharField(blank=True, null=True)
    password = models.CharField(max_length=500, blank=True, null=True)
    commission = models.JSONField(default=list, blank=True, null=True)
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
    avatar = models.ImageField(max_length=500, upload_to='Veterinarian_avatar/', null=True, blank=True)
    avatar_size = models.CharField(max_length=500, blank=True, null=True)
    token = models.CharField(max_length=500, null=True, blank=True)
    reset_password_token = models.CharField(max_length=32, null=True, blank=True)
    reset_password_expiry = models.DateTimeField(null=True, blank=True)
    is_password_created = models.BooleanField(default=False)
    user_role = models.CharField(default='veterinarian')
    verificationStatus = models.BooleanField(default=False)
    blocked = models.BooleanField(default=False)

    def __str__(self):
        return self.email


class VeterinaryBooking(models.Model):
    id = models.AutoField(primary_key=True)
    customer = models.ForeignKey(CustomerModel, on_delete=models.CASCADE)
    pet = models.ForeignKey(PetModel, on_delete=models.CASCADE)
    veterinarian = models.ForeignKey(Veterinarian, on_delete=models.CASCADE)
    vetCategory = models.ForeignKey(AllCategories, on_delete=models.CASCADE)
    vetServiceFacility = models.ForeignKey(NewVetServiceList, on_delete=models.CASCADE)
    bookingDate = models.CharField(default='', null=True, blank=True)
    bookingTime = models.CharField(default='', null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    reason = models.CharField(max_length=255, null=True, blank=True)
    medicalReport = models.FileField(upload_to='veterinaryBooking_medicalReport/', null=True, blank=True,
                                     max_length=500)
    medicalReport_size = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    additionalInfo = models.CharField(max_length=255, null=True, blank=True)
    updatedAt = models.DateTimeField(default=timezone.now)
    status = models.CharField(max_length=55, null=True, blank=True)
    createdAt = models.DateTimeField(default=timezone.now)
    paymentStatus = models.CharField(default='Pending')

    def __str__(self):
        return self.id


# --------------------------------------------- Grooming ---------------------------------------------------------------
class GroomingSubCategoryList(models.Model):
    id = models.AutoField(primary_key=True)
    groomingCategory = models.ForeignKey(AllCategories, on_delete=models.CASCADE, related_name='grooming_subcategories')
    subcategoryName = models.CharField(default='', null=True, blank=True)
    subCategoryImage = models.FileField(max_length=500, upload_to='Grooming_SubCategory_Images/', null=True, blank=True)
    subCategoryImage_size = models.CharField(default='', blank=True, null=True)
    status = models.BooleanField(default=False)
    createdAt = models.DateTimeField(default=timezone.now)
    updatedAt = models.DateTimeField(default=timezone.now)


class GroomingServiceList(models.Model):
    id = models.AutoField(primary_key=True)
    staff = models.ManyToManyField('Groomer', related_name='services', blank=True)
    serviceName = models.CharField(max_length=55, null=True, blank=True)
    serviceDuration = models.CharField(default='', null=True, blank=True)
    serviceImage = models.FileField(upload_to='Grooming_Service_Images/', null=True, blank=True, max_length=500)
    grooming_service_image_size = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    defaultPrice = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    groomingCategory = models.ForeignKey(AllCategories, on_delete=models.CASCADE)
    description = models.CharField(default='', null=True, blank=True)
    status = models.BooleanField(default=False)
    createdAt = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.serviceName


class Groomer(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    fullName = models.CharField(max_length=55, null=True, blank=True)
    email = models.EmailField(unique=True)
    contact = models.CharField(max_length=10, blank=True, null=True)
    # services = models.ManyToManyField(VeterinaryServiceChoice, related_name='veterinarians', blank=True)
    serviceFacility = models.ForeignKey(GroomingServiceList, on_delete=models.CASCADE)
    gender = models.CharField(blank=True, null=True)
    password = models.CharField(max_length=500, blank=True, null=True)
    commission = models.JSONField(default=list, blank=True, null=True)
    petCareCenter = models.JSONField(default=list, null=True, blank=True)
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
    user_role = models.CharField(default='Groomer')
    verificationStatus = models.BooleanField(default=False)
    blocked = models.BooleanField(default=False)

    def __str__(self):
        return self.fullName


class GroomingBooking(models.Model):
    id = models.AutoField(primary_key=True)
    customer = models.ForeignKey(CustomerModel, on_delete=models.CASCADE)
    pet = models.ForeignKey(PetModel, on_delete=models.CASCADE)
    groomer = models.ForeignKey(Groomer, on_delete=models.CASCADE)
    # groomingCategory = models.ForeignKey(AllCategories, on_delete=models.CASCADE)
    groomingServiceFacility = models.ForeignKey(GroomingServiceList, on_delete=models.CASCADE)
    bookingDate = models.CharField(default='', null=True, blank=True)
    bookingTime = models.CharField(default='', null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    additionalInfo = models.CharField(max_length=255, null=True, blank=True)
    updatedAt = models.DateTimeField(default=timezone.now)
    status = models.CharField(default='Pending')
    createdAt = models.DateTimeField(default=timezone.now)
    paymentStatus = models.CharField(default='Pending')

    def __str__(self):
        return self.id


# ------------------------------------------------ Training ------------------------------------------------------------
class Trainer(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    fullName = models.CharField(max_length=55, null=True, blank=True)
    email = models.EmailField(unique=True)
    contact = models.CharField(max_length=10, blank=True, null=True)
    gender = models.CharField(blank=True, null=True)
    password = models.CharField(max_length=500, blank=True, null=True)
    commission = models.JSONField(default=list, blank=True, null=True)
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
    user_role = models.CharField(default='Trainer')
    verificationStatus = models.BooleanField(default=False)
    blocked = models.BooleanField(default=False)
    enableShop = models.BooleanField(default=False)


class TrainingServiceFacility(models.Model):
    id = models.AutoField(primary_key=True)
    employee = models.ForeignKey('SuperAdmin', on_delete=models.CASCADE)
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
    id = models.AutoField(primary_key=True)
    customer = models.ForeignKey(CustomerModel, on_delete=models.CASCADE)
    pet = models.ForeignKey(PetModel, on_delete=models.CASCADE)
    trainer = models.ForeignKey(Trainer, on_delete=models.CASCADE)
    trainingServiceFacility = models.ForeignKey(TrainingServiceFacility, on_delete=models.CASCADE)
    bookingDate = models.CharField(default='', null=True, blank=True)
    bookingTime = models.CharField(default='', null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    additionalInfo = models.CharField(max_length=255, null=True, blank=True)
    updatedAt = models.DateTimeField(default=timezone.now)
    status = models.CharField(default='Pending')
    createdAt = models.DateTimeField(default=timezone.now)
    paymentStatus = models.CharField(default='Pending')
    duration = models.IntegerField(default=0, null=True, blank=True)


# --------------------------------------------- Walking ----------------------------------------------------------------
class WalkingDurationList(models.Model):
    id = models.AutoField(primary_key=True)
    hours = models.IntegerField(default='', null=True, blank=True)
    minutes = models.IntegerField(default='', null=True, blank=True)
    price = models.CharField(default='', null=True, blank=True)
    employee = models.ForeignKey(SuperAdmin, on_delete=models.CASCADE)
    status = models.BooleanField(default=False)
    createdAt = models.DateTimeField(default=timezone.now)  # Ensure this field is defined
    updatedAt = models.DateTimeField(default=timezone.now)
    duration = models.FloatField(default=0)  # Duration in hours

    def save(self, *args, **kwargs):
        # Calculate the duration as total hours
        self.duration = (self.hours or 0) + (self.minutes or 0) / 60
        # Update the updatedAt timestamp on every save
        self.updatedAt = timezone.now()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.hours} hours, {self.minutes} minutes, {self.price} price"


class Walker(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    fullName = models.CharField(max_length=55, null=True, blank=True)
    email = models.EmailField(unique=True)
    contact = models.CharField(max_length=10, blank=True, null=True)
    gender = models.CharField(blank=True, null=True)
    password = models.CharField(max_length=500, blank=True, null=True)
    commission = models.JSONField(default=list, blank=True, null=True)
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
    avatar = models.ImageField(max_length=500, upload_to='Walker_avatar/', null=True, blank=True)
    avatar_size = models.CharField(max_length=500, blank=True, null=True)
    token = models.CharField(max_length=500, null=True, blank=True)
    reset_password_token = models.CharField(max_length=32, null=True, blank=True)
    reset_password_expiry = models.DateTimeField(null=True, blank=True)
    is_password_created = models.BooleanField(default=False)
    user_role = models.CharField(default='Walker')
    verificationStatus = models.BooleanField(default=False)
    blocked = models.BooleanField(default=False)
    enableShop = models.BooleanField(default=False)


class WalkingBookingRequest(models.Model):
    id = models.AutoField(primary_key=True)
    customer = models.ForeignKey(CustomerModel, on_delete=models.CASCADE)
    createdAt = models.DateTimeField(default=timezone.now)
    pet = models.ForeignKey(PetModel, on_delete=models.CASCADE)
    walker = models.ForeignKey(Walker, on_delete=models.CASCADE)
    serviceTime = models.CharField(default='', null=True, blank=True)
    price = models.CharField(default='', null=True, blank=True)
    updatedAt = models.DateTimeField(default=timezone.now)
    status = models.CharField(default='Pending')
    paymentStatus = models.CharField(default='Pending')


class WalkingBooking(models.Model):
    id = models.AutoField(primary_key=True)
    customer = models.ForeignKey(CustomerModel, on_delete=models.CASCADE)
    pet = models.ForeignKey(PetModel, on_delete=models.CASCADE)
    walker = models.ForeignKey(Walker, on_delete=models.CASCADE)
    duration = models.ForeignKey(WalkingDurationList, on_delete=models.CASCADE)
    bookingDate = models.CharField(default='', null=True, blank=True)
    bookingTime = models.CharField(default='', null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    additionalInfo = models.CharField(max_length=255, null=True, blank=True)
    updatedAt = models.DateTimeField(default=timezone.now)
    status = models.CharField(default='Pending')
    createdAt = models.DateTimeField(default=timezone.now)
    paymentStatus = models.CharField(default='Pending')
    dropAndPickupAddress = models.CharField(default='', null=True, blank=True)


# ------------------------------------------- Daycare ------------------------------------------------------------------

class DaycareTaker(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    fullName = models.CharField(max_length=55, null=True, blank=True)
    email = models.EmailField(unique=True)
    contact = models.CharField(max_length=10, blank=True, null=True)
    gender = models.CharField(blank=True, null=True)
    password = models.CharField(max_length=500, blank=True, null=True)
    oneDayPrice = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    commission = models.JSONField(default=list, blank=True, null=True)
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
    avatar = models.ImageField(max_length=500, upload_to='CareTaker_avatar/', null=True, blank=True)
    avatar_size = models.CharField(max_length=500, blank=True, null=True)
    token = models.CharField(max_length=500, null=True, blank=True)
    reset_password_token = models.CharField(max_length=32, null=True, blank=True)
    reset_password_expiry = models.DateTimeField(null=True, blank=True)
    is_password_created = models.BooleanField(default=False)
    user_role = models.CharField(default='DayCareTaker')
    verificationStatus = models.BooleanField(default=False)
    blocked = models.BooleanField(default=False)
    enableShop = models.BooleanField(default=False)


class DayCareBookings(models.Model):
    id = models.AutoField(primary_key=True)
    daycareTaker = models.ForeignKey(DaycareTaker, on_delete=models.CASCADE)
    customer = models.ForeignKey(CustomerModel, on_delete=models.CASCADE)
    pet = models.ForeignKey(PetModel, on_delete=models.CASCADE)
    bookingDate = models.DateField(max_length=50, null=True, blank=True)
    dropOffTime = models.TimeField(max_length=50, null=True, blank=True)
    pickupTime = models.TimeField(max_length=50, null=True, blank=True)
    updatedAt = models.DateTimeField(auto_now=True)
    status = models.CharField(default='pending', null=True, blank=True)
    paymentStatus = models.CharField(default='pending', null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    additionalInfo = models.CharField(max_length=255, null=True, blank=True)
    createdAt = models.DateField(auto_now_add=True)
    favouriteActivity = models.CharField(default='', null=True, blank=True)
    favouriteFood = models.CharField(default='', null=True, blank=True)
    totalAmount = models.DecimalField(default=0.00, null=True, blank=True, max_digits=10, decimal_places=2)
    dropAndPickupAddress = models.CharField(default='', null=True, blank=True)


# -------------------------------------------- Pet Sitter List ---------------------------------------------------------

class PetSitter(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    fullName = models.CharField(max_length=55, null=True, blank=True)
    email = models.EmailField(unique=True)
    contact = models.CharField(max_length=10, blank=True, null=True)
    gender = models.CharField(blank=True, null=True)
    password = models.CharField(max_length=500, blank=True, null=True)
    commission = models.JSONField(default=list, blank=True, null=True)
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
    avatar = models.ImageField(max_length=500, upload_to='PetSitter_avatar/', null=True, blank=True)
    avatar_size = models.CharField(max_length=500, blank=True, null=True)
    token = models.CharField(max_length=500, null=True, blank=True)
    reset_password_token = models.CharField(max_length=32, null=True, blank=True)
    reset_password_expiry = models.DateTimeField(null=True, blank=True)
    is_password_created = models.BooleanField(default=False)
    user_role = models.CharField(default='PetSitter')
    verificationStatus = models.BooleanField(default=False)
    blocked = models.BooleanField(default=False)


class PetStore(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    fullName = models.CharField(max_length=55, null=True, blank=True)
    email = models.EmailField(unique=True)
    contact = models.CharField(max_length=10, blank=True, null=True)
    gender = models.CharField(blank=True, null=True)
    password = models.CharField(max_length=500, blank=True, null=True)
    commission = models.JSONField(default=list, blank=True, null=True)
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
    avatar = models.ImageField(max_length=500, upload_to='PetStore_avatar/', null=True, blank=True)
    avatar_size = models.CharField(max_length=500, blank=True, null=True)
    token = models.CharField(max_length=500, null=True, blank=True)
    reset_password_token = models.CharField(max_length=32, null=True, blank=True)
    reset_password_expiry = models.DateTimeField(null=True, blank=True)
    is_password_created = models.BooleanField(default=False)
    user_role = models.CharField(default='PetStore')
    verificationStatus = models.BooleanField(default=False)
    blocked = models.BooleanField(default=False)
