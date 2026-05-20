import os
import django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "vehicle_rental_system.settings")
django.setup()

from users.models import User
from django.contrib.auth.hashers import make_password

for u in User.objects.all():
    if not u.password.startswith("pbkdf2_sha"):
        print(f"Fixing password for {u.email} (plain text was {u.password})")
        u.password = make_password(u.password)
        u.save()
print("Done fixing passwords.")
