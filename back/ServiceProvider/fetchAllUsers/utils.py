from Veterinary.models import Veterinarian
from Daycare.models import DaycareTaker
from Boarding.models import Boarder
from Grooming.models import Groomer
from Walking.models import Walker
from PetSitterList.models import PetSitter
from PetStoreList.models import PetStore
from Training.models import Trainer


EMPLOYEE_MODEL_MAP = {
    "veterinary": Veterinarian,
    "dayCare": DaycareTaker,
    "boarding": Boarder,
    "grooming": Groomer,
    "walking": Walker,
    "petsitting": PetSitter,
    "petStore": PetStore,
    "training": Trainer,
}

def create_employee_instance(role_key: str, employee_data: dict):
    model_class = EMPLOYEE_MODEL_MAP.get(role_key.lower())
    if not model_class:
        raise ValueError(f"No model found for role '{role_key}'")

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