# import requests
# from datetime import datetime
# from Subscription.models import Subscription


# def notify_user_about_expiration(contact, message):
#     sms_gateway = (
#         f'http://sms.ibridge.digital/v2/sendSMS?username=ibridge&message={message}&sendername=IBREDG'
#         f'&smstype=TRANS&numbers={contact}&apikey=36b3bb86-4853-419b-b1b5-5d43e6f0867b'
#         f'&peid=1501479930000044953&templateid=1507165952807192050'
#     )
#     headers = {
#         'Content-Type': 'application/json'
#     }

#     response = requests.post(sms_gateway, headers=headers)
#     return response.json()

# def check_and_expire_subscriptions():
#     # Get current date
#     now = datetime.now().date()

#     # Find subscriptions where the end date has passed and the status is not already expired
#     expired_subscriptions = Subscription.objects.filter(subscription_end_date__lt=now, status='active')

#     for subscription in expired_subscriptions:
#         # Update the subscription status to expired
#         subscription.status = 'expired'
#         subscription.save()

#         message = 'Your Subscription has expired'
#         # Optionally: notify the user about the expiration (email, push notification, etc.)
#         notify_user_about_expiration(subscription.user, message)
        
#         # Optional: Revoke user access if needed (e.g., downgrade the user to a basic plan)
#         subscription.user.currentPlan = None
#         subscription.user.save()
        
#         print(f"Subscription {subscription.id} expired for user {subscription.user.id}.")

import requests
from datetime import datetime
from Subscription.models import Subscription
from ServiceProvider.models import ClientPlanHistory
from django.core.management.base import BaseCommand


def notify_user_about_expiration(contact, message):
    # Properly encode the message to handle spaces and special characters
    import urllib.parse
    encoded_message = urllib.parse.quote(message)
    sms_gateway = (
        f'http://sms.ibridge.digital/v2/sendSMS?username=ibridge&message={encoded_message}&sendername=IBREDG'
        f'&smstype=TRANS&numbers={contact}&apikey=36b3bb86-4853-419b-b1b5-5d43e6f0867b'
        f'&peid=1501479930000044953&templateid=1507165952807192050'
    )
    headers = {
        'Content-Type': 'application/json'
    }

    try:
        response = requests.post(sms_gateway, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"❌ Failed to send SMS to {contact}. Error: {str(e)}")
        return None
    

def check_and_expire_subscriptions():
    now = datetime.now().date()

    expired_subscriptions = Subscription.objects.filter(
        end_date__lt=now,
        status='active'
    )

    for subscription in expired_subscriptions:
        user = subscription.user

        # Update subscription status
        subscription.status = 'expired'
        subscription.auto_renew = False
        subscription.save()

        # Nullify user's current plan
        user.currentPlan = None
        user.save()

        # Update plan history
        ClientPlanHistory.objects.filter(
            user=user,
            plan=subscription.plan,
            end_date=subscription.end_date,
            status='active'
        ).update(status='expired')

        # Prepare SMS notification
        message = 'Your subscription has expired. Please renew to continue enjoying our services.'

        # Get contact number
        user_contact = getattr(user, 'contact_number', None) or getattr(user, 'phone', None)

        if user_contact:
            notify_user_about_expiration(user_contact, message)
        else:
            print(f"⚠️ User {user.id} has no contact number for SMS notification.")

        print(f"✅ Subscription {subscription.id} expired for user {user.id}.")

    print(f"✔️ Total expired subscriptions: {expired_subscriptions.count()}")
    

class Command(BaseCommand):
    help = 'Expire subscriptions and notify users'

    def handle(self, *args, **kwargs):
        check_and_expire_subscriptions()