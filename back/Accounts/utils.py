# accounts/utils.py (or wherever makes sense)
from Veterinary.models import Veterinarian
from Daycare.models import DaycareTaker
from Boarding.models import Boarder
from Grooming.models import Groomer
from Walking.models import Walker
from PetSitterList.models import PetSitter
from Training.models import Trainer

EMPLOYEE_MODELS = [
    ("veterinarian", Veterinarian),
    ("daycaretaker", DaycareTaker),
    ("boarder", Boarder),
    ("groomer", Groomer),
    ("walker", Walker),
    ("petsitter", PetSitter),
    ("trainer", Trainer),
]
