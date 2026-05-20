import os
import django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "vehicle_rental_system.settings")
django.setup()

from users.models import User
print("All users:")
for u in User.objects.all():
    print(f"ID: {u.id}, Name: {u.name}, Email: {u.email}, Role: {u.role}, Password: {u.password}")
