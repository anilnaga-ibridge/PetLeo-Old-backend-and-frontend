# Backup/signals.py
from django.db.models.signals import pre_delete
from django.dispatch import receiver
from ServiceProvider.models import MainUser
from Backup.utils import DynamicBackupManager
from Backup.models import MainUser_backup
from django.utils.timezone import now

@receiver(pre_delete, sender=MainUser)
def backup_main_user(sender, instance, **kwargs):
    MainUser_backup.objects.create(
        original_id=instance.id,
        fullName=instance.fullName,
        email=instance.email or "",
        contact=instance.contact or "",
        user_role=instance.user_role or "",
        business_type=instance.business_type or "",
        business_category=instance.business_category or "",
        business_description=instance.business_description or "",
        is_businessOverview_verified=instance.is_businessOverview_verified or False,
        business_pan=instance.business_pan or "",
        business_name=instance.business_name or "",
        authorised_signatory_pan=instance.authorised_signatory_pan or "",
        pan_owner_name=instance.pan_owner_name or "",
        billing_label=instance.billing_label or "",
        address=instance.address or "",
        pincode=instance.pincode or "",
        landmark=instance.landmark or "",
        city=instance.city or "",
        state=instance.state or "",
        operational_address=instance.operational_address or "",
        other_address=instance.other_address or "",
        gstIn=instance.gstIn or "",
        is_businessDetails_verified=instance.is_businessDetails_verified or False,
        aadharCardNumber=instance.aadharCardNumber or "",
        business_registration_proof=instance.business_registration_proof or "",
        business_registration_proof_size=instance.business_registration_proof_size or "",
        company_pan_file=instance.company_pan_file or "",
        company_pan_file_size=instance.company_pan_file_size or "",
        is_documents_verified=instance.is_documents_verified or False,
        is_allFields_verified=instance.is_allFields_verified or False,
        deleted_at=now()
    )
    DynamicBackupManager(instance).backup_all_related_data()
