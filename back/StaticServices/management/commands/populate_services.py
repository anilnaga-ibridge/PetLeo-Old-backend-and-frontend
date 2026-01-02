from django.core.management.base import BaseCommand
from StaticServices.models import Services, ChildServices


# class Command(BaseCommand):
#     help = 'Populate Category and Service Choices'
#
#     def handle(self, *args, **kwargs):
#         services = [
#             (1, 'boarding', 'Boarding'),
#             (2, 'veterinary', 'Veterinary'),
#             (3, 'grooming', 'Grooming'),
#             (4, 'training', 'Training'),
#             (5, 'walking', 'Walking'),
#             (6, 'daycare', 'Daycare'),
#             (7, 'pet_sitter_list', 'Pet Sitter'),
#             (8, 'pet_store_list', 'Pet Store'),
#         ]
#
#         Services.create_service_choices(services)
#
#         self.stdout.write(self.style.SUCCESS('Successfully populated Services.'))


class Command(BaseCommand):
    help = "Populate Services and Permissions"

    def handle(self, *args, **kwargs):
        services_and_permissions = [
            {
                "service": {"name": "boarding", "display": "Boarding"},
                "permissions": [
                    {"name": "Boarding Bookings", "value": "boardingBookings"},
                    {"name": "Boarders", "value": "boarderList"},
                    {"name": "Service Facility", "value": "boardingFacilityList"},
                ],
            },
            
            {
                "service": {"name": "daycare", "display": "Daycare"},
                "permissions": [
                    {"name": "Daycare Bookings", "value": "daycareBookings"},
                    {"name": "Daycare Taker", "value": "daycareTakerList"},
                ],
            },
            
            {
                "service": {"name": "walking", "display": "Walking"},
                "permissions": [
                    {"name": "Walking Bookings", "value": "walkingBookings"},
                    {"name": "Walkers", "value": "walkerList"},
                    {"name": "Duration List", "value": "durationList"},
                ],
            },
            
            {
                "service": {"name": "petstore", "display": "Pet Store"},
                "permissions": [
                    {"name": "Pet Store", "value": "petStoreList"},
                ],
            },
            
            {
                "service": {"name": "petsitting", "display": "Pet Sitter"},
                "permissions": [
                    {"name": "Pet Sitter", "value": "petSittersList"},
                ],
            },
            
            {
                "service": {"name": "grooming", "display": "Grooming"},
                "permissions": [
                    {"name": "Grooming Bookings", "value": "groomingBookings"},
                    {"name": "Groomers", "value": "groomerList"},
                    {"name": "Service Facility", "value": "groomingServiceList"},
                    {"name": "Category List", "value": "groomingCategoryList"},
                ],
            },
            
            {
                "service": {"name": "training", "display": "Training"},
                "permissions": [
                    {"name": "Training Bookings", "value": "trainingBookings"},
                    {"name": "Trainers", "value": "trainerList"},
                    {"name": "Service Facility", "value": "trainingServiceList"},
                ],
            },
            
            {
                "service": {"name": "veterinary", "display": "Veterinary"},
                "permissions": [
                    {"name": "Veterinary Bookings", "value": "veterinaryBookings"},
                    {"name": "Veterinarians", "value": "veterinarianList"},
                    {"name": "Service Facility", "value": "vetServiceList"},
                    {"name": "Category List", "value": "vetCategoryList"},
                ],
            },
            
            {
                "service": {"name": "allservicecategories", "display": "Categories"},
                "permissions": [
                    {"name": "Categories", "value": "allServiceCategories"},
                ],
            },
            
            {
                "service": {"name": "settings", "display": "Settings"},
                "permissions": [
                    {"name": "Booking Configuration", "value": "bookingConfiguration"},
                    {"name": "Business Hours", "value": "businessHours"},
                    {"name": "Grooming Business Hours", "value": "groomingBusinessHours"},
                    {"name": "Training Business Hours", "value": "trainingBusinessHours"},
                    {"name": "Commission", "value": "commission"},
                ],
            },

            # Add more services and permissions here...
        ]

        for entry in services_and_permissions:
            service_data = entry["service"]
            service, _ = Services.objects.update_or_create(
                name=service_data["name"],
                defaults={"display": service_data["display"]},
            )

            for permission_data in entry["permissions"]:
                ChildServices.objects.update_or_create(
                    service=service,
                    value=permission_data["value"],
                    defaults={"name": permission_data["name"]},
                )

        self.stdout.write(self.style.SUCCESS("Successfully populated services and permissions."))


