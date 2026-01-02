# Backup/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser, Group, Permission


class MainUser_backup(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('pending', 'Pending'),
        ('in_active', 'In Active'),
        ('blocked', 'Blocked'),
    ]
    original_id = models.UUIDField()
    fullName = models.CharField(max_length=255)
    email = models.EmailField(null=True, blank=True)
    contact = models.CharField(max_length=20)
    role = models.CharField(max_length=50)
    user_role = models.CharField(max_length=50)
    deleted_at = models.DateTimeField()
    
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

    # groups = models.ManyToManyField(Group, related_name='serviceProvider_user_set', blank=True)
    # user_permissions = models.ManyToManyField(Permission, related_name='serviceProvider_user_set', blank=True)

    is_allFields_verified = models.BooleanField(default=False)