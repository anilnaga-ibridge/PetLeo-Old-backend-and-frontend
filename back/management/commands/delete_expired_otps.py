from django.core.management.base import BaseCommand
from django.utils import timezone
from MainApp.models import MainUser


class Command(BaseCommand):
    help = 'Delete expired OTPs from the database'

    def handle(self, *args, **kwargs):
        MainUser.objects.filter(otp_expiry__lt=timezone.now()).update(otp=None, otp_expiry=None)
        self.stdout.write(self.style.SUCCESS('Successfully deleted expired OTPs'))
