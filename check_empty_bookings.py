import os
import django
from django.test import Client

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "vehicle_rental_system.settings")
django.setup()

from users.models import User
from bookings.models import Booking

admin, _ = User.objects.get_or_create(email="adminbot@test.com", defaults={"name":"Admin", "password":"123", "role":"admin"})

client = Client()
session = client.session
session['user_id'] = admin.id
session['role'] = 'admin'
session.save()

try:
    response = client.get('/admin-bookings/')
    print("admin-bookings status:", response.status_code)
except Exception as e:
    import traceback
    traceback.print_exc()

owner, _ = User.objects.get_or_create(email="ownerbot@test.com", defaults={"name":"Owner", "password":"123", "role":"owner"})
session['user_id'] = owner.id
session['role'] = 'owner'
session.save()

try:
    response = client.get('/owner-dashboard/')  # Will print 404 if not found
    print("owner_dashboard status:", response.status_code)
except Exception as e:
    import traceback
    traceback.print_exc()
