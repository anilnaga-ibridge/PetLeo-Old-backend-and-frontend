from django.core.management.base import BaseCommand
from Settings.models import GroomingHours


class Command(BaseCommand):
    help = 'Populate the database with default business hours and break timings'

    def handle(self, *args, **kwargs):
        days_of_week = [
            {"day_of_week": "Monday", "opens_at": "09:00:00", "closes_at": "17:00:00", "is_day_off": False,
             "breaks": [{"start": "12:00:00", "end": "13:00:00"}, {"start": "15:00:00", "end": "15:30:00"}]},
            {"day_of_week": "Tuesday", "opens_at": "09:00:00", "closes_at": "17:00:00", "is_day_off": False,
             "breaks": [{"start": "12:00:00", "end": "13:00:00"}]},
            {"day_of_week": "Wednesday", "opens_at": "09:00:00", "closes_at": "17:00:00", "is_day_off": False,
             "breaks": []},
            {"day_of_week": "Thursday", "opens_at": "09:00:00", "closes_at": "17:00:00", "is_day_off": False,
             "breaks": [{"start": "12:00:00", "end": "13:00:00"}]},
            {"day_of_week": "Friday", "opens_at": "09:00:00", "closes_at": "17:00:00", "is_day_off": False,
             "breaks": [{"start": "12:00:00", "end": "13:00:00"}]},
            {"day_of_week": "Saturday", "opens_at": "10:00:00", "closes_at": "14:00:00", "is_day_off": False,
             "breaks": []},
            {"day_of_week": "Sunday", "opens_at": None, "closes_at": None, "is_day_off": True, "breaks": []},
        ]

        for day in days_of_week:
            GroomingHours.objects.update_or_create(
                day_of_week=day["day_of_week"],
                defaults={
                    "opens_at": day["opens_at"],
                    "closes_at": day["closes_at"],
                    "is_day_off": day["is_day_off"],
                    "breaks": day["breaks"],
                }
            )

        self.stdout.write(self.style.SUCCESS('Successfully populated business hours with breaks.'))
