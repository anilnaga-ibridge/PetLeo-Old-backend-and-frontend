from datetime import timedelta
import random
import string
import uuid
from django.utils.text import slugify
from hashlib import sha256

from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.db import models
from django.utils import timezone

from StaticServices.models import Services
from ServiceProvider.models import MainUser
from StaticServices.models import ChildServices
# from auth_utils import generate_superadmin_token

"""
To reflect the static data into the database, we need to create a file called signals.py which is responsible for the 
detailed information about the SuperAdmin like email, password and etc..

# This is apps.py file, where we call the signals.py file to reflect our static data..

// class SuperadminConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'SuperAdmin'

    def ready(self):
        import SuperAdmin.signals //
"""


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


def generate_random_id(length=12):
    """Generate a random alphanumeric string of given length."""
    chars = string.ascii_letters + string.digits  # a-z, A-Z, 0-9
    return ''.join(random.choices(chars, k=length))


class SuperAdmin(AbstractBaseUser):
    @property
    def is_authenticated(self):
        return True
    # user_id = models.CharField(
    #     primary_key=False, 
    #     max_length=12, 
    #     unique=True, 
    #     editable=False, 
    #     default=generate_random_id
    # )
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('pending', 'Pending'),
        ('in_active', 'In Active'),
        ('blocked', 'Blocked'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(max_length=255, unique=True)
    contact = models.CharField(max_length=15, unique=True)
    # token = models.CharField(max_length=500, null=True, blank=True)
    # reset_password_token = models.CharField(max_length=32, null=True, blank=True)
    reset_password_expiry = models.DateTimeField(null=True, blank=True)
    first_name = models.CharField(max_length=30, blank=True)
    last_name = models.CharField(max_length=30, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=True)
    is_superuser = models.BooleanField(default=True)
    user_role = models.CharField(default='superAdmin')
    services = models.ManyToManyField(Services, related_name='superadmins', blank=True)
    is_super_admin = models.BooleanField(default=True)
    activity_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_active')

    objects = SuperAdminManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['contact']

    def __str__(self):
        return self.email

    def has_perm(self, perm, obj=None):
        return True

    def has_module_perms(self, app_label):
        return True
    
    # def generate_auth_token(self):
    #     self.token = generate_superadmin_token(self)
    #     self.save()
    #     return self.token


class GlobalServiceFacility(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(default='')
    description = models.CharField(default='')
    status = models.BooleanField(default=False)
    createdAt= models.DateTimeField(default=timezone.now)
    updatedAt = models.DateTimeField(null=True, blank=True)
    service = models.ForeignKey(Services, on_delete=models.SET_NULL, null=True, blank=True)
    
    def __str__(self):
        return super().__str__()


class GlobalServiceCategory(models.Model):
    id = models.AutoField(primary_key=True)
    services = models.ForeignKey(Services, on_delete=models.CASCADE)
    name = models.CharField(default='', null=True, blank=True)
    categoryImage = models.FileField(max_length=500, upload_to='Category_Images/', null=True, blank=True)
    categoryImage_size = models.CharField(default='', blank=True, null=True)
    status = models.BooleanField(default=False)
    createdAt = models.DateTimeField(default=timezone.now)
    updatedAt = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return self.name if self.name is not None else ""

# Dynamic Module
class ModuleChoice(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255, unique=True)
    value = models.CharField(max_length=255, unique=True, blank=True)
    description = models.TextField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    status = models.BooleanField(default=True)
    created_by = models.CharField(default='', null=True, blank=True)
    is_superadmin = models.BooleanField(default=False)
    is_admin = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if not self.value:  # Automatically generate value only if it's not provided
            self.value = slugify(self.name).lower()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

# Dynamic Property(keys)
class DynamicProperty(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    group = models.CharField(max_length=255, blank=True, null=True, db_index=True)  # Grouping within a module
    module = models.ForeignKey(ModuleChoice, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    key = models.CharField(max_length=255, default='', null=True, blank=False)
    unit = models.CharField(max_length=50, blank=True, null=True)  # Optional
    input_type = models.CharField(max_length=50)  # e.g., text, number, select, etc.
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    tag = models.JSONField(default=list, blank=True, null=True)
    created_by = models.CharField(default='', null=True, blank=True)
    is_superadmin = models.BooleanField(default=False)
    is_admin = models.BooleanField(default=False)
    is_identifier = models.BooleanField(default=False)
    
    def save(self, *args, **kwargs):
        if not self.key:  # Automatically generate value only if it's not provided
            self.key = slugify(self.name).replace("-", "_")  
        
        if not self.group:
            unique_string = f"{self.module.name}-{self.name}"
            unique_hash = sha256(unique_string.encode()).hexdigest()[:8]  # Short hash
            self.group = slugify(f"{self.module.name}-{unique_hash}")
        
        super().save(*args, **kwargs)

    class Meta:
        unique_together = ('module', 'name')

    def __str__(self):
         return f"{self.module.name} - {self.group} - {self.name}"

# Dynamic Property values
class DynamicPropertyValue(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    property = models.ForeignKey(DynamicProperty, on_delete=models.CASCADE, related_name="values")
    # instance = models.ForeignKey(DynamicPropertyInstance, on_delete=models.CASCADE, related_name="values", default='')
    owner = models.ForeignKey(SuperAdmin, on_delete=models.CASCADE, blank=True, null=True)  # Optional: Track who added the value
    value = models.JSONField()  # To handle various input types dynamically
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.CharField(default='', null=True, blank=True)
    is_superadmin = models.BooleanField(default=False)
    is_admin = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.property.name} - {self.value}"

class StaffRoles(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(MainUser or SuperAdmin, on_delete=models.CASCADE, null=True, blank=True)
    main_user_role = models.CharField(default='', null=True, blank=False)
    staff_role_name = models.CharField(default='', null=True, blank=True)
    staff_role_value = models.CharField(default='', null=True, blank=True)
    staff_service = models.CharField(default='')
    role_value = models.CharField(default='')
    child_services = models.ManyToManyField(
        ChildServices,
        related_name='servicePermissions',
        blank=True
    )
    created_by = models.EmailField(max_length=255, null=True, blank=True)
    createdAt = models.DateTimeField(default=timezone.now)
    updatedAt = models.DateTimeField(default=timezone.now)
    is_default = models.BooleanField(default=False)  # True if SuperAdmin-created template
    description = models.TextField(default='', null=True, blank=True)
    tag = models.CharField(default='', null=True, blank=True)
    is_active = models.BooleanField(default=True)
    blocked = models.BooleanField(default=False)
    current = models.BooleanField(default=False)
    status = models.BooleanField(default=True)

    
    def save(self, *args, **kwargs):
        if not self.role_value:  # Automatically generate value only if it's not provided
            self.role_value = slugify(self.staff_service).lower()
        if not self.staff_role_value:
            name_to_slugify = self.staff_role_name if self.staff_role_name is not None else ""
            self.staff_role_value = slugify(name_to_slugify).lower()
        super().save(*args, **kwargs)
        
    
    def __str__(self):
        return self.staff_role_name if self.staff_role_name is not None else ""


class StaffRolesAndPermissions(models.Model):
    role = models.ForeignKey(StaffRoles, on_delete=models.CASCADE, related_name='permissions')
    child_service = models.ForeignKey(ChildServices, on_delete=models.CASCADE, related_name='superAdmin_role_permissions')
    can_view = models.BooleanField(default=False)
    can_view_globally = models.BooleanField(default=False)
    can_create = models.BooleanField(default=False)
    can_edit = models.BooleanField(default=False)
    can_delete = models.BooleanField(default=False)

    class Meta:
        unique_together = ('role', 'child_service')

    def __str__(self):
        return f"Role: {self.role.staff_service}, Child Service: {self.child_service.name}"
    