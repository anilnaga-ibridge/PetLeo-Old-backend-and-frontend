import requests
from django.db.models import Q
from django.conf import settings
from django.core.mail import send_mail

# from firebase_admin.messaging import Message, Notification as FirebaseNotification, send
# from Notifications.models import FirebaseToken

from Boarding.models import Booking as BoardingBooking
from Daycare.models import DayCareBookings
from Grooming.models import GroomingBooking
from Training.models import TrainingBooking
from Veterinary.models import VeterinaryBooking
from Walking.models import WalkingBooking
from PetSitterList.models import PetSitter
from PetStoreList.models import PetStore
from SuperAdmin.models import StaffRolesAndPermissions


# def send_firebase_notification(super_admin, ticket):
#     """
#     Sends a Firebase push notification to the SuperAdmin about a new ticket.
#     """
#     try:
#         firebase_token = FirebaseToken.objects.filter(user=super_admin).first()  # Ensure correct field reference
#         if firebase_token:
#             message = Message(
#                 notification=FirebaseNotification(
#                     title="New Support Ticket",
#                     body=f"A new ticket '{ticket.title}' has been created."
#                 ),
#                 token=firebase_token.token
#             )
#             send(message)
#     except Exception as e:
#         print(f"Error sending Firebase notification: {e}")


def send_otp_via_sms(contact, otp_code):
    sms_gateway = (
        f'http://sms.ibridge.digital/v2/sendSMS?username=ibridge&message=OTP%20for%20Login%20Transaction'
        f'%20on%20iBridge%20Digital%20is%20{otp_code}%20and%20valid%20till%202min.%20Do%20not%20share%20this%20OTP%20to%20anyone%20for'
        f'%20security%20reasons.%20IBREDG&sendername=IBREDG&smstype=TRANS&numbers={contact}'
        f'&apikey=36b3bb86-4853-419b-b1b5-5d43e6f0867b&peid=1501479930000044953&templateid=1507165952807192050'
    )
    headers = {
        'Content-Type': 'application/json'
    }

    response = requests.post(sms_gateway, data=sms_gateway, headers=headers)

    return response.json()


def send_sms(contact, message):
    sms_gateway = (
        f'http://sms.ibridge.digital/v2/sendSMS?username=ibridge&message={message}&sendername=IBREDG'
        f'&smstype=TRANS&numbers={contact}&apikey=36b3bb86-4853-419b-b1b5-5d43e6f0867b'
        f'&peid=1501479930000044953&templateid=1507165952807192050'
    )
    headers = {
        'Content-Type': 'application/json'
    }

    response = requests.post(sms_gateway, headers=headers)
    return response.json()


def notify_user_about_expiration(contact, message):
    sms_gateway = (
        f'http://sms.ibridge.digital/v2/sendSMS?username=ibridge&message={message}&sendername=IBREDG'
        f'&smstype=TRANS&numbers={contact}&apikey=36b3bb86-4853-419b-b1b5-5d43e6f0867b'
        f'&peid=1501479930000044953&templateid=1507165952807192050'
    )
    headers = {
        'Content-Type': 'application/json'
    }

    response = requests.post(sms_gateway, headers=headers)
    return response.json()


def send_booking_confirmation_sms(contact, boarder_name, boarder_email, drop_off_date, drop_off_time, pickup_date,
                                  pickup_time, address, pet_name, status, price):
    # Construct the SMS gateway URL directly with the message
    sms_gateway = (f'http://sms.ibridge.digital/v2/sendSMS?username=ibridge&message=Booking%20Confirmation%3A%20'
                   f'Boarder%3A%20{boarder_name}%20Email%3A%20{boarder_email}%20'
                   f'Drop-off%20Date%3A%20{drop_off_date}%20Drop-off%20Time%3A%20{drop_off_time}%20'
                   f'Pickup%20Date%3A%20{pickup_date}%20Pickup%20Time%3A%20{pickup_time}%20'
                   f'Address%3A%20{address}%20Pet%3A%20{pet_name}%20Status%3A%20{status}%20'
                   f'Price%3A%20{price}%20INR&sendername=IBREDG&smstype=TRANS&numbers={contact}'
                   f'&apikey=36b3bb86-4853-419b-b1b5-5d43e6f0867b&peid=1501479930000044953'
                   f'&templateid=1507165952807192050')

    headers = {
        'Content-Type': 'application/json'
    }

    # Send the request
    response = requests.post(sms_gateway, headers=headers)

    return response.json()


def send_otp_via_email(user, otp):
    subject = "Your OTP for Verification"
    message = f"Dear {user.contactName},\n\nYour OTP for verification is {otp}. This OTP is valid for 10 minutes."
    from_email = settings.EMAIL_HOST_USER
    recipient_list = [user.email]

    send_mail(subject, message, from_email, recipient_list, fail_silently=False)


def send_password_creation_email(user, password_reset_url):
    subject = 'Create Your Password'
    message = f'Hello {user.fullname},\n\nPlease create your password using the link below:\n\n{password_reset_url}\n\nThank you!'
    from_email = settings.EMAIL_HOST_USER
    recipient_list = [user.email]

    send_mail(subject, message, from_email, recipient_list, fail_silently=False)


def has_conflicting_booking(user, booking_start, booking_end, exclude_booking_id=None):

    # Add other services here

    active_statuses = ['pending', 'confirmed', 'in_progress']
    overlapping = Q(
        booking_start__lt=booking_end,
        booking_end__gt=booking_start,
        status__in=active_statuses,
        user=user
    )

    if exclude_booking_id:
        overlapping &= ~Q(id=exclude_booking_id)

    service_models = [BoardingBooking, DayCareBookings, GroomingBooking, PetSitter, PetStore, TrainingBooking, VeterinaryBooking, WalkingBooking]  # Add more here

    for model in service_models:
        if model.objects.filter(overlapping).exists():
            return True

    return False


def check_overlapping_bookings(user, booking_start, booking_end):
    """
    Checks if the service provider has any active booking in any service table that overlaps
    with the requested booking time range.
    """
    # List of booking models to check (can be extended to other service booking tables)
    booking_models = [BoardingBooking, DayCareBookings, GroomingBooking, PetSitter, PetStore, TrainingBooking, VeterinaryBooking, WalkingBooking]  # Add more services as needed
    
    for model in booking_models:
        conflicting_booking = model.objects.filter(
            user=user,
            status__in=['pending', 'confirmed', 'in_progress'],  # Only check for active bookings
            booking_start__lt=booking_end,
            booking_end__gt=booking_start
        ).exists()

        if conflicting_booking:
            return True  # Conflict found

    return False  # No conflicts

"""
def send_password_creation_email_customer(user, password_reset_url):
    subject = 'Create Your Password'
    message = f'Hello {user.fullname},\n\nPlease create your password using the link below:\n\n{password_reset_url}\n\nThank you!'
    from_email = settings.EMAIL_HOST_USER
    recipient_list = [user.email]

    send_mail(subject, message, from_email, recipient_list, fail_silently=False)

def send_password_reset_link(self, email, token):
       reset_link = reverse('password_reset_confirm', kwargs={'token': token})
       full_reset_link = f"{self.request.scheme}://{self.request.get_host()}{reset_link}"
       subject = "Create Your Password"
       message = f"Click the link to create your password: {full_reset_link}"
       send_mail(subject, message, 'noreply@example.com', [email])

def send_otp_via_sms(phone_number, otp_code):
    sms_gateway = 'http://sms.ibridge.digital/v2/sendSMS?username=ibridge&message=OTP for Login Transaction on iBridge Digital is f'{ otp_code }' and valid till 2min. Do not share this OTP to anyone for security reasons.&sendername=IBREDG&smstype=TRANS&numbers=f'
    {phone_number}
    '&apikey=36b3bb86-4853-419b-b1b5-5d43e6f0867b&peid=1501479930000044953&templateid=1507165952807192050'

    # sms_gateway = settings.SMS_GATEWAY
    # payload = {
    #     'username': sms_gateway['username'],
    #     'message': f'OTP for Login Transaction on iBridge Digital is {otp_code}'
    #                f'and valid till 2min. Do not share this OTP to anyone for security reasons.',
    #     'sendername': sms_gateway['sendername'],
    #     'smstype': sms_gateway['smstype'],
    #     'numbers': phone_number,
    #     'apikey': sms_gateway['apikey'],
    #     'peid': sms_gateway['peid'],
    #     'templateid': sms_gateway['templateid']
    # }

    headers = {
        'Content-Type': 'application/json'
    }
    response = requests.post(sms_gateway['url'], json=payload, headers=headers)
    return response.json()
"""
"""
    import requests
from urllib.parse import urlencode


def send_otp_via_sms(contact, otp_code):
    # Construct the message
    message = f"OTP for Login Transaction on iBridge Digital is {otp_code} and valid till 2 minutes. Do not share this OTP to anyone for security reasons. IBREDG"

    # URL-encode the message
    encoded_message = urlencode({'message': message})  # This ensures special characters are properly encoded

    # Prepare the query parameters
    params = {
        'username': 'ibridge',
        'message': message,
        'sendername': 'IBREDG',
        'smstype': 'TRANS',
        'numbers': contact,
        'apikey': '36b3bb86-4853-419b-b1b5-5d43e6f0867b',
        'peid': '1501479930000044953',
        'templateid': '1507165952807192050'
    }

    # Construct the full URL with encoded parameters
    base_url = 'http://sms.ibridge.digital/v2/sendSMS'
    sms_gateway = f"{base_url}?{urlencode(params)}"

    headers = {
        'Content-Type': 'application/json'
    }

    try:
        # It's common for such APIs to use GET requests, but since you're using POST, ensure it's correct
        response = requests.post(sms_gateway, headers=headers)

        # Check for successful request
        response.raise_for_status()

        return response.json()
    except requests.exceptions.RequestException as e:
        # Log the exception or handle it as needed
        print(f"Error sending OTP via SMS: {e}")
        return {'error': 'Failed to send OTP'}


def send_otp_via_sms(contact, otp_code):
    sms_gateway = (
        f'http://sms.ibridge.digital/v2/sendSMS?username=ibridge&message=OTP%20for%20Login%20Transaction'
        f'%20on%20iBridge%20Digital%20is%20{otp_code}%20and%20valid%20till%202min.%20Do%20not%20share%20this%20OTP%20to%20anyone%20for'
        f'%20security%20reasons.%20IBREDG&sendername=IBREDG&smstype=TRANS&numbers={contact}'
        f'&apikey=36b3bb86-4853-419b-b1b5-5d43e6f0867b&peid=1501479930000044953&templateid=1507165952807192050'
    )
    headers = {
        'Content-Type': 'application/json'
    }

    response = requests.post(sms_gateway, data=sms_gateway, headers=headers)

    return response.json()
"""
"""def send_booking_confirmation_sms(contact, boarder_name, boarder_email, drop_off_date, drop_off_time, pickup_date, pickup_time, address, pet_name, status, price):
    message = (f"Booking Confirmation: "
               f"Boarder: {boarder_name} "
               f"Email: {boarder_email} "
               f"Drop-off Date: {drop_off_date} "
               f"Drop-off Time: {drop_off_time} "
               f"Pickup Date: {pickup_date} "
               f"Pickup Time: {pickup_time} "
               f"Address: {address} "
               f"Pet: {pet_name} "
               f"Status: {status} "
               f"Price: {price} INR")

    sms_gateway = (f'http://sms.ibridge.digital/v2/sendSMS?username=ibridge&message={message}&sendername=IBREDG'
                   f'&smstype=TRANS&numbers={contact}&apikey=36b3bb86-4853-419b-b1b5-5d43e6f0867b'
                   f'&peid=1501479930000044953&templateid=1507165952807192050')

    headers = {
        'Content-Type': 'application/json'
    }

    response = requests.post(sms_gateway, headers=headers)

    return response.json()
"""
"""def send_sms(contact, message):
    sms_gateway = (f'http://sms.ibridge.digital/v2/sendSMS?username=ibridge&message={message}&sendername=IBREDG'
                   f'&smstype=TRANS&numbers={
                   contact}&apikey=36b3bb86-4853-419b-b1b5-5d43e6f0867b&peid=1501479930000044953&templateid'
                   f'=1507165952807192050')
    headers = {
        'Content-Type': 'application/json'
    }

    response = requests.post(sms_gateway, headers=headers)

    return response.json()"""