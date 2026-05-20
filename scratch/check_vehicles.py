import os
import django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "vehicle_rental_system.settings")
django.setup()

from vehicles.models import Vehicle

print(f"{'ID':<4} | {'Name':<20} | {'Status':<10} | {'Lat':<10} | {'Lng':<10} | {'Location'}")
print("-" * 80)
for v in Vehicle.objects.all():
    print(f"{v.id:<4} | {v.vehicle_name[:20]:<20} | {v.status:<10} | {str(v.latitude):<10} | {str(v.longitude):<10} | {v.location}")
