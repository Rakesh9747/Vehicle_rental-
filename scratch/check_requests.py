import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'vehicle_rental_system.settings')
django.setup()

from users.models import OwnerRequest

requests = OwnerRequest.objects.all()
print(f"Total Requests: {requests.count()}")
for r in requests:
    print(f"ID: {r.id}, Name: {r.name}, Email: {r.email}, Status: {r.status}")
