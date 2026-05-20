import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'vehicle_rental_system.settings')
django.setup()

from bookings.models import Booking
from payments.models import Payment

print("Checking Cancelled Bookings status:")
cancelled = Booking.objects.filter(status='cancelled')

for b in cancelled:
    payment = b.payment_set.first()
    pay_status = payment.status if payment else "NO PAYMENT"
    pay_id = payment.payment_id if payment else "N/A"
    print(f"Booking ID: {b.id}, User: {b.user.name}, Payment Status: {pay_status}, Payment ID: {pay_id}")

print("\nTotal cancelled:", cancelled.count())
