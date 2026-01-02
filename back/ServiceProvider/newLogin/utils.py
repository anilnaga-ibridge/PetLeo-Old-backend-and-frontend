from Veterinary.models import Veterinarian
from Daycare.models import DaycareTaker
from Boarding.models import Boarder
from Grooming.models import Groomer
from Walking.models import Walker
from PetSitterList.models import PetSitter
from PetStoreList.models import PetStore
from Training.models import Trainer
from ServiceProvider.models import MainUser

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
        "role": user.user_role,
        "role_name": user.user_role,
        "status": False,
        "verificationStatus": False
    }

def create_employee_instance(role_key: str, employee_data: dict):
    model_class = EMPLOYEE_MODEL_MAP.get(role_key.lower())
    if not model_class:
        raise ValueError(f"No model found for role '{role_key}'")
    
     # Default fields for all employee models
    employee_data.setdefault("user_role", "individual")
    employee_data.setdefault("is_individual", True)
    employee_data.setdefault("activity_status", "in_active")
    employee_data.setdefault("role", role_key.lower())
    employee_data.setdefault("role_name", role_key.lower())
    employee_data.setdefault("status", False)  # Boolean field
    employee_data.setdefault("verificationStatus", False)  # Boolean field

    service_facility = employee_data.pop("serviceFacility", None)
    employee = model_class.objects.create(**employee_data)

    if service_facility and hasattr(employee, "serviceFacility"):
        employee.serviceFacility.set(service_facility)

    return employee


# EMPLOYEE_MODEL_MAP  = [
#     ("veterinarian", Veterinarian),
#     ("daycaretaker", DaycareTaker),
#     ("boarder", Boarder),
#     ("groomer", Groomer),
#     ("walker", Walker),
#     ("petsitter", PetSitter),
#     ("trainer", Trainer),
# ]


# def create_employee_instance(role_key: str, employee_data: dict):
    # model_class = EMPLOYEE_MODEL_MAP .get(role_key.lower())
    # if not model_class:
    #     raise Exception(f"No model found for role '{role_key}'")

    # # Separate ManyToMany fields
    # service_facility = employee_data.pop("serviceFacility", None)

    # # Create the instance
    # employee = model_class.objects.create(**employee_data)

    # if service_facility and hasattr(employee, "serviceFacility"):
    #     employee.serviceFacility.set(service_facility)

    # return employee 