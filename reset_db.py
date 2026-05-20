import os
import django
from django.contrib.auth.hashers import make_password

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'vehicle_rental_system.settings')
django.setup()

from users.models import User, OwnerRequest, Notification, VehicleOwner
from vehicles.models import Vehicle, VehicleImage, Review
from bookings.models import Booking
from payments.models import Payment

def reset_and_seed():
    print("Deleting all existing data...")
    # Delete all records from all relevant models
    Payment.objects.all().delete()
    Booking.objects.all().delete()
    Review.objects.all().delete()
    VehicleImage.objects.all().delete()
    Vehicle.objects.all().delete()
    OwnerRequest.objects.all().delete()
    Notification.objects.all().delete()
    VehicleOwner.objects.all().delete()
    User.objects.all().delete()
    
    print("Database cleared.")

    print("Seeding initial accounts...")
    
    # 1. Create Admin
    User.objects.create(
        name="System Admin",
        email="admin@admin.com",
        phone="9998887776",
        password=make_password("admin123"),
        role="admin"
    )
    print("Created Admin: admin@admin.com / admin123")

    # 2. Create Owner
    User.objects.create(
        name="John Owner",
        email="owner@owner.com",
        phone="8887776665",
        password=make_password("owner123"),
        role="owner"
    )
    print("Created Owner: owner@owner.com / owner123")

    # 3. Create Standard User
    User.objects.create(
        name="Alice User",
        email="user@user.com",
        phone="7776665554",
        password=make_password("user123"),
        role="user"
    )
    print("Created User: user@user.com / user123")

    print("\nDatabase reset and seeding complete!")

if __name__ == "__main__":
    reset_and_seed()
