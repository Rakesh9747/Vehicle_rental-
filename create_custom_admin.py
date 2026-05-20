import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'vehicle_rental_system.settings')
django.setup()

from users.models import User
from django.contrib.auth.hashers import make_password

email = 'admin@example.com'
password = 'admin'

if not User.objects.filter(email=email).exists():
    User.objects.create(
        name='Admin User',
        email=email,
        phone='1234567890',
        password=make_password(password),
        role='admin'
    )
    print(f"Custom Admin created successfully!\nEmail: {email}\nPassword: {password}")
else:
    print(f"Admin already exists! ({email})")
