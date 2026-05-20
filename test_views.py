import os
import django
from django.test import Client

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "vehicle_rental_system.settings")
django.setup()

from users.models import User
from bookings.models import Booking

# Create a user with no bookings
user, _ = User.objects.get_or_create(email="nobookings@test.com", defaults={"name":"Test", "password":"123", "role":"user"})

# Log in the user via session
client = Client()
session = client.session
session['user_id'] = user.id
session['role'] = 'user'
session.save()

# Fetch my_bookings
try:
    response = client.get('/my_bookings/')
    print("my_bookings status:", response.status_code)
    if response.status_code == 500:
         print("Error in my_bookings view")
except Exception as e:
    import traceback
    traceback.print_exc()

# Make User owner with no bookings
user.role = 'owner'
user.save()
session['role'] = 'owner'
session.save()

# Fetch owner_dashboard
try:
    response = client.get('/owner-dashboard/') # Assuming the URL is owner_dashboard or something similar
    print("owner_dashboard status:", response.status_code)
except Exception as e:
    import traceback
    traceback.print_exc()
