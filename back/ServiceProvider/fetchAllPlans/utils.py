from django.db import IntegrityError
from Veterinary.models import Veterinarian
from Daycare.models import DaycareTaker
from Boarding.models import Boarder
from Grooming.models import Groomer
from Walking.models import Walker
from PetSitterList.models import PetSitter
from PetStoreList.models import PetStore
from Training.models import Trainer
from ServiceProvider.models import MainUser
from Settings.models import Commission

EMPLOYEE_MODEL_MAP = {
    "veterinary": Veterinarian,
    "daycare": DaycareTaker,
    "boarding": Boarder,
    "grooming": Groomer,
    "walking": Walker,
    "petsitting": PetSitter,
    "petstore": PetStore,
    "training": Trainer,
}

def extract_employee_data_from_user(user: MainUser):
    return {
        "user": user,
        "contact": user.contact,
        "fullName": user.fullName,
        "email": user.email,
        "user_role": user.user_role,
        "is_individual": user.user_role == "individual",
        # "activity_status": "in_active",
        # "role": user.user_role,
        "role_name": user.user_role,
        "status": False,
        "verificationStatus": False
    }
def create_employee_instance(role_key: str, employee_data: dict):
    print(f"Creating employee for role: {role_key}")
    print(f"Incoming employee data: {employee_data}")

    model_class = EMPLOYEE_MODEL_MAP.get(role_key.lower())
    if not model_class:
        raise ValueError(f"No model found for role '{role_key}'")

    # Set default fields
    employee_data.setdefault("user_role", "individual")
    employee_data.setdefault("is_individual", True)
    employee_data.setdefault("role_name", role_key.lower())
    employee_data.setdefault("status", False)
    employee_data.setdefault("verificationStatus", False)

    # Handle PetSitting or PetStore commission
    if role_key.lower() in ("petsitting", "petstore"):
        default_commission = Commission.objects.filter(is_default=True).first()
        if not default_commission:
            default_commission = Commission.objects.create(
                title="Default Commission",
                commission_value=10,
                commissionType='percentage',
                is_default=True
            )
        employee_data["commission"] = default_commission

    # Extract m2m fields before update_or_create
    service_facility = employee_data.pop("serviceFacility", None)

    try:
        # Try to find by `user` field, fallback to email if needed
        employee, created = model_class.objects.update_or_create(
            user=employee_data["user"],
            defaults=employee_data
        )

        # Set serviceFacility if applicable
        if service_facility and hasattr(employee, "serviceFacility"):
            employee.serviceFacility.set(service_facility)

        print(f"{'Created' if created else 'Updated'} employee for role: {role_key}")
        return employee

    except IntegrityError as e:
        print(f"[ERROR] IntegrityError in create_employee_instance: {e}")
        raise

    except Exception as e:
        print(f"[ERROR] Unexpected error in create_employee_instance: {e}")
        raise
# def create_employee_instance(role_key: str, employee_data: dict):
#     print(f"Creating employee for role: {role_key}")
#     print(f"Incoming employee data: {employee_data}")
#     model_class = EMPLOYEE_MODEL_MAP.get(role_key.lower())
#     if not model_class:
#         raise ValueError(f"No model found for role '{role_key}'")
    
#      # Default fields for all employee models
#     employee_data.setdefault("user_role", "individual")
#     employee_data.setdefault("is_individual", True)
#     # employee_data.setdefault("activity_status", "in_active")
#     # employee_data.setdefault("role", role_key.lower())
#     employee_data.setdefault("role_name", role_key.lower())
#     employee_data.setdefault("status", False)  # Boolean field
#     employee_data.setdefault("verificationStatus", False)  # Boolean field
    
#      # Handle PetSitter commission requirement
#     if role_key.lower() == "petsitting" or role_key.lower() == 'petstore':
#         default_commission = Commission.objects.filter(is_default=True).first()

#         if not default_commission:
#             default_commission = Commission.objects.create(
#                 title="Default Commission",
#                 commission_value=10,
#                 commissionType='percentage',
#                 is_default=True
#             )

#         employee_data["commission"] = default_commission

#     service_facility = employee_data.pop("serviceFacility", None)
#     employee = model_class.objects.create(**employee_data)

#     if service_facility and hasattr(employee, "serviceFacility"):
#         employee.serviceFacility.set(service_facility)

#     return employee