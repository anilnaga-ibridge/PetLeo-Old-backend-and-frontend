from celery import shared_task
from django.utils import timezone
from .models import MainUser


@shared_task
def delete_expired_otps():
    expired_otps = MainUser.objects.filter(otp_expiry__lt=timezone.now())
    if expired_otps.exists():
        count = expired_otps.count()
        expired_otps.update(otp=None, otp_expiry=None)
        print(f"Deleted {count} expired OTPs")
