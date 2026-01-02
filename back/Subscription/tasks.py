from celery import shared_task
from datetime import datetime
from .models import Subscription
from django.core.mail import send_mail  # Optional: send an email to the user

@shared_task
def check_and_expire_subscriptions():
    """
    This task checks all active subscriptions and expires those that are past their end date.
    """
    # Get current date
    now = datetime.now().date()

    # Find subscriptions where the end date has passed and the status is not already expired
    expired_subscriptions = Subscription.objects.filter(subscription_end_date__lt=now, status='active')

    for subscription in expired_subscriptions:
        # Update the subscription status to expired
        subscription.status = 'expired'
        subscription.save()

        # Optionally: notify the user about the expiration
        # send_mail(
        #     'Your subscription has expired',
        #     f'Hello {subscription.user.username}, your subscription to {subscription.plan.title} has expired.',
        #     'support@yourdomain.com',
        #     [subscription.user.email],
        #     fail_silently=False,
        # )

        # Optional: Revoke user access if needed (e.g., downgrade the user to a basic plan)
        subscription.user.currentPlan = None
        subscription.user.save()

        print(f"Subscription {subscription.id} expired for user {subscription.user.id}.")
