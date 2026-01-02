import requests
from django.conf import settings
from django.core.mail import send_mail

# from RolesAndPermissions.models import RoleChildServicePermission
from Plans.models import PlanChildServicePermission
from SuperAdmin.models import StaffRolesAndPermissions, StaffRoles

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
    sms_gateway_url = (
        'http://sms.ibridge.digital/v2/sendSMS'
    )
    params = {
        'username': 'ibridge',
        'message': f'OTP for Login Transaction on iBridge Digital is {otp_code} and valid till 2 min. Do not share this OTP to anyone for security reasons. IBREDG',
        'sendername': 'IBREDG',
        'smstype': 'TRANS',
        'numbers': contact,
        'apikey': '36b3bb86-4853-419b-b1b5-5d43e6f0867b',
        'peid': '1501479930000044953',
        'templateid': '1507165952807192050'
    }
    headers = {
        'Content-Type': 'application/json'
    }

    response = requests.post(sms_gateway_url, params=params, headers=headers)
    return response.json()



# def send_otp_via_sms(contact, otp_code):
#     sms_gateway = (
#         f'http://sms.ibridge.digital/v2/sendSMS?username=ibridge&message=OTP%20for%20Login%20Transaction'
#         f'%20on%20iBridge%20Digital%20is%20{otp_code}%20and%20valid%20till%202min.%20Do%20not%20share%20this%20OTP%20to%20anyone%20for'
#         f'%20security%20reasons.%20IBREDG&sendername=IBREDG&smstype=TRANS&numbers={contact}'
#         f'&apikey=36b3bb86-4853-419b-b1b5-5d43e6f0867b&peid=1501479930000044953&templateid=1507165952807192050'
#     )
#     headers = {
#         'Content-Type': 'application/json'
#     }

#     response = requests.post(sms_gateway, headers=headers)
#     return response.json()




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


def get_role_and_permissions(role):
    """
    Fetch role details along with its associated permissions and child services.
    """
    role_data = []
    for child_service in role.child_services.all():  # Access child services related to the role
        service_data = {
            "service": child_service.name,
            "value": child_service.value,
            "permissions": []
        }

        permissions = PlanChildServicePermission.objects.filter(child_service=child_service, plan=role)
        for permission in permissions:
            permission_data = {
                "name": permission.child_service.name,
                "value": permission.child_service.value,
                "viewOnly": permission.can_view,
                "viewGlobally": permission.can_view_globally,
                "create": permission.can_create,
                "edit": permission.can_edit,
                "delete": permission.can_delete,
            }
            service_data["permissions"].append(permission_data)

        role_data.append(service_data)

    return {
        'role_id': role.id,
        'role_name': role.role_name,
        'status': role.status,
        # 'serial_number': role.serial_number,
        'services': role_data
    }


def get_plan_and_permissions(plan):
    # print('plan', plan)
    """
    Fetch plan details along with its associated permissions and child services.
    """
    plan_data = []
    for child_service in plan.child_services.all():  # Access child services related to the plan
        # print('child_service:', child_service)
        service_data = {
            "service": child_service.name,
            "value": child_service.value,
            "permissions": []
        }
        # print('service_data:', service_data)
        permissions = PlanChildServicePermission.objects.filter(child_service=child_service, plan=plan)
        # print('permissions', permissions)
        for permission in permissions:
            permission_data = {
                # "name": permission.child_service.name,
                # "value": permission.child_service.value,
                "viewOnly": permission.can_view,
                "viewGlobally": permission.can_view_globally,
                "create": permission.can_create,
                "edit": permission.can_edit,
                "delete": permission.can_delete,
            }
            service_data["permissions"].append(permission_data)

        plan_data.append(service_data)

    return {
        'plan_id': plan.id,
        "role": plan.role,
        'plan_name': plan.title,
        'role_name': plan.role_name,
        'sub_title': plan.sub_title,
        'description': plan.description,
        'monthly_price': plan.monthlyPrice,
        'yearly_price': plan.yearlyPrice,
        'coupon_discount': plan.coupon_discount,
        'status': plan.status,
        'created_at': plan.createdAt,
        'updated_at': plan.updatedAt,
        # 'plan_period': plan.planPeriod,
        'current': plan.current,
        'services': plan_data
    }


# def get_staff_role_and_permissions(role_id):
#     print('role_id:', role_id)
#     try:
#         role = StaffRolesAndPermissions.objects.select_related('role').filter(role_id=role_id).first().role
#     except AttributeError:
#         return {}

#     # Fetch all child services (permissions) for the given role_id
#     permissions = StaffRolesAndPermissions.objects.filter(role_id=role_id).select_related('child_service__service')

#     permission_data = []
#     for perm in permissions:
#         permission_data.append({
#             'child_service_id': perm.child_service.id,
#             'child_service_name': perm.child_service.name,
#             'service_id': perm.child_service.service.id if perm.child_service.service else None,
#             'service_name': perm.child_service.service.name if perm.child_service.service else None
#         })

#     return {
#         'role_id': str(role.id),
#         'user': str(role.user.id) if role.user else None,
#         'main_user_role': role.main_user_role,
#         'emp_role': role.emp_role,
#         'role_value': role.role_value,
#         'description': role.description,
#         'status': role.is_active,
#         'current': role.current,
#         'blocked': role.blocked,
#         'is_active': role.is_active,
#         'services': permission_data,
#     }


def get_staff_role_and_permissions(role_id):
    try:
        staff_role = StaffRolesAndPermissions.objects.select_related('role').filter(role_id=role_id).first().role
    except AttributeError:
        return {}

    # Get all permissions for this staff role
    permissions = StaffRolesAndPermissions.objects.filter(role_id=role_id).select_related('child_service__service')

    # Organize permissions by service
    service_map = {}
    for perm in permissions:
        child_service = perm.child_service
        service = child_service.service

        if not service:
            continue

        if service.id not in service_map:
            service_map[service.id] = {
                "service": service.name,
                "value": service.display, 
                "permissions": []
            }

        service_map[service.id]["permissions"].append({
            "name": child_service.name,
            "value": child_service.value,
            "viewOnly": perm.can_view,
            "viewGlobally": perm.can_view_globally,
            "create": perm.can_create,
            "edit": perm.can_edit,
            "delete": perm.can_delete
        })

    return {
        'role_id': str(staff_role.id),
        'user': str(staff_role.user.id) if staff_role.user else None,
        'role': staff_role.main_user_role,
        'role_name': staff_role.role_value,
        'description': staff_role.description,
        'status': staff_role.is_active,
        'current': staff_role.current,
        'blocked': staff_role.blocked,
        'is_active': staff_role.is_active,
        'services': list(service_map.values())
    }


# def get_staff_role_and_permissions(role):
    
#     role_data = []
#     for child_service in role.child_services.all():
#         print('inside for')
#         print('child_service:', child_service)
#         service_data = {
#             "service": child_service.name,
#             "value": child_service.value,
#             "permissions": []
#         }
#         print('service_data', service_data)

#         # Fetch the permissions for this specific role and child service
#         permissions = StaffRolesAndPermissions.objects.filter(role=role, child_service=child_service)
#         print('permissions:', permissions)

#         for permission in permissions:
#             print('for loop--permission, permissions', permission, permissions)
#             permission_data = {
#                 "name": permission.child_service.name,
#                 "value": permission.child_service.value,
#                 "viewOnly": permission.can_view,
#                 "viewGlobally": permission.can_view_globally,
#                 "create": permission.can_create,
#                 "edit": permission.can_edit,
#                 "delete": permission.can_delete,
#             }
#             print('permission_data:', permission_data)
#             service_data["permissions"].append(permission_data)
#             print('service_data2:', service_data)

#         role_data.append(service_data)

#     return {
#         'role_id': role.id,
#         'main_user_role': role.main_user_role,
#         'emp_role': role.emp_role,
#         'description': role.description,
#         'status': role.is_active,
#         'created_at': role.createdAt,
#         'updated_at': role.updatedAt,
#         'current': role.current,
#         'services': role_data
#     }


# def get_staff_role_and_permissions(role):
#     print('role', role)
#     """
#     Fetch StaffRoles details along with its associated child services and permissions.
#     Returns the same format as get_plan_and_permissions.
#     """
#     role_data = []
#     for child_service in role.child_services.all():
#         print('role_data:', role_data)
#         service_data = {
#             "service": child_service.name,
#             "value": child_service.value,
#             "permissions": []
#         }
#         print('service_data:', service_data)

#         permissions = StaffRolesAndPermissions.objects.filter(role=role, child_service=child_service)
#         print('permissions:', permissions)

#         for permission in permissions:
#             print('permission:', permission)
#             permission_data = {
#                 "name": permission.child_service.name,
#                 "value": permission.child_service.value,
#                 "viewOnly": permission.can_view,
#                 "viewGlobally": permission.can_view_globally,
#                 "create": permission.can_create,
#                 "edit": permission.can_edit,
#                 "delete": permission.can_delete,
#             }
#             service_data["permissions"].append(permission_data)
#             print('service_data["permissions"].append(permission_data)', service_data["permissions"].append(permission_data))

#         role_data.append(service_data)
#         print('role_data:::', role_data)
#         print('role_data.append(service_data)', role_data.append(service_data))

#     return {
#         'role_id': role.id,
#         'main_user_role': role.main_user_role,
#         'emp_role': role.emp_role,
#         'description': role.description,
#         'status': role.is_active,
#         'created_at': role.createdAt,
#         'updated_at': role.updatedAt,
#         'current': role.current,
#         'services': role_data
#     }


def get_plans_and_permissions(plan):
    """
    Fetch plan details along with its associated permissions and child services.
    """
    services_data = []  # To hold all child services and their permissions for the given plan

    # Loop through all child services associated with the plan
    for child_service in plan.child_services.all():
        service_data = {
            "service": child_service.name,
            "value": child_service.value,
            "permissions": []
        }

        # Fetch permissions for the current child service and plan
        permissions = PlanChildServicePermission.objects.filter(child_service=child_service, plan=plan)
        for permission in permissions:
            permission_data = {
                "name": permission.child_service.name,
                "value": permission.child_service.value,
                "viewOnly": permission.can_view,
                "viewGlobally": permission.can_view_globally,
                "create": permission.can_create,
                "edit": permission.can_edit,
                "delete": permission.can_delete,
                "add": getattr(permission, "can_add", False),  # Default `can_add` to False if not present
            }
            service_data["permissions"].append(permission_data)

        services_data.append(service_data)

    # Build the full plan details dictionary
    plan_details = {
        "plan_id": plan.id,
        "role": plan.role,
        "plan_name": plan.title,
        "role_name": plan.role_name,
        "sub_title": plan.sub_title,
        "description": plan.description,
        "monthly_price": plan.monthlyPrice,
        "yearly_price": plan.yearlyPrice,
        "coupon_discount": plan.coupon_discount,
        "status": plan.status,
        "created_at": plan.createdAt,
        "updated_at": plan.updatedAt,
        # "plan_period": plan.planPeriod,
        "current": plan.current,
        "services": services_data  # Attach the child services and permissions
    }

    return plan_details, services_data


# def get_user_from_token(token):
#     """
#     Validate the token and retrieve the associated user.
#     """
#     try:
#         UntypedToken(token)  # Validate the token
#         try:
#             user = MainUser.objects.get(token=token)
#         except MainUser.DoesNotExist:
#             user = SuperAdmin.objects.get(token=token)
#         return user
#     except (InvalidToken, TokenError, MainUser.DoesNotExist, SuperAdmin.DoesNotExist):
#         return None