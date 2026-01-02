import requests
from django.conf import settings
from django.core.mail import send_mail


# def send_otp_via_sms(phone_number, otp_code):
#     sms_gateway = 'http://sms.ibridge.digital/v2/sendSMS?username=ibridge&message=OTP for Login Transaction on iBridge Digital is f'{ otp_code }' and valid till 2min. Do not share this OTP to anyone for security reasons.&sendername=IBREDG&smstype=TRANS&numbers=f'
#     {phone_number}
#     '&apikey=36b3bb86-4853-419b-b1b5-5d43e6f0867b&peid=1501479930000044953&templateid=1507165952807192050'
#
#     # sms_gateway = settings.SMS_GATEWAY
#     # payload = {
#     #     'username': sms_gateway['username'],
#     #     'message': f'OTP for Login Transaction on iBridge Digital is {otp_code}'
#     #                f'and valid till 2min. Do not share this OTP to anyone for security reasons.',
#     #     'sendername': sms_gateway['sendername'],
#     #     'smstype': sms_gateway['smstype'],
#     #     'numbers': phone_number,
#     #     'apikey': sms_gateway['apikey'],
#     #     'peid': sms_gateway['peid'],
#     #     'templateid': sms_gateway['templateid']
#     # }
#
#     headers = {
#         'Content-Type': 'application/json'
#     }
#     response = requests.post(sms_gateway['url'], json=payload, headers=headers)
#     return response.json()

def send_otp_via_sms(contact, otp_code):
    sms_gateway = (f'http://sms.ibridge.digital/v2/sendSMS?username=ibridge&message=OTP%20for%20Login%20Transaction'
                   f'%20on%20iBridge%20Digital%20is%20{
                   otp_code}%20and%20valid%20till%202min.%20Do%20not%20share%20this%20OTP%20to%20anyone%20for'
                   f'%20security%20reasons.%20IBREDG&sendername=IBREDG&smstype=TRANS&numbers='
                   f'{contact}&apikey=36b3bb86-4853-419b-b1b5-5d43e6f0867b&peid=1501479930000044953&templateid'
                   f'=1507165952807192050')
    headers = {
        'Content-Type': 'application/json'
    }

    response = requests.post(sms_gateway, data=sms_gateway, headers=headers)

    return response.json()


def send_sms(contact, message):
    sms_gateway = (f'http://sms.ibridge.digital/v2/sendSMS?username=ibridge&message={message}&sendername=IBREDG'
                   f'&smstype=TRANS&numbers={
                   contact}&apikey=36b3bb86-4853-419b-b1b5-5d43e6f0867b&peid=1501479930000044953&templateid'
                   f'=1507165952807192050')
    headers = {
        'Content-Type': 'application/json'
    }

    response = requests.post(sms_gateway, headers=headers)

    return response.json()


def send_booking_confirmation_sms(contact, boarder_name, boarder_email, drop_off_date, drop_off_time, pickup_date, pickup_time, address, pet_name, status, price):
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


# def send_booking_confirmation_sms(contact, boarder_name, boarder_email, drop_off_date, drop_off_time, pickup_date, pickup_time, address, pet_name, status, price):
#     message = (f"Booking Confirmation: "
#                f"Boarder: {boarder_name} "
#                f"Email: {boarder_email} "
#                f"Drop-off Date: {drop_off_date} "
#                f"Drop-off Time: {drop_off_time} "
#                f"Pickup Date: {pickup_date} "
#                f"Pickup Time: {pickup_time} "
#                f"Address: {address} "
#                f"Pet: {pet_name} "
#                f"Status: {status} "
#                f"Price: {price} INR")
#
#     sms_gateway = (f'http://sms.ibridge.digital/v2/sendSMS?username=ibridge&message={message}&sendername=IBREDG'
#                    f'&smstype=TRANS&numbers={contact}&apikey=36b3bb86-4853-419b-b1b5-5d43e6f0867b'
#                    f'&peid=1501479930000044953&templateid=1507165952807192050')
#
#     headers = {
#         'Content-Type': 'application/json'
#     }
#
#     response = requests.post(sms_gateway, headers=headers)
#
#     return response.json()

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


# def send_password_creation_email_customer(user, password_reset_url):
#     subject = 'Create Your Password'
#     message = f'Hello {user.fullname},\n\nPlease create your password using the link below:\n\n{password_reset_url}\n\nThank you!'
#     from_email = settings.EMAIL_HOST_USER
#     recipient_list = [user.email]
#
#     send_mail(subject, message, from_email, recipient_list, fail_silently=False)

 # def send_password_reset_link(self, email, token):
 #        reset_link = reverse('password_reset_confirm', kwargs={'token': token})
 #        full_reset_link = f"{self.request.scheme}://{self.request.get_host()}{reset_link}"
 #        subject = "Create Your Password"
 #        message = f"Click the link to create your password: {full_reset_link}"
 #        send_mail(subject, message, 'noreply@example.com', [email])
