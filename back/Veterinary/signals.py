# signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from Subscription.models import Subscription
from Veterinary.models import Veterinarian

@receiver(post_save, sender=Subscription)
def handle_mainuser_subscription_update(sender, instance, **kwargs):
    if instance.status != 'active':
        Veterinarian.objects.filter(created_by=instance.user).update(is_active=False)
