import razorpay
from django.conf import settings
from django.shortcuts import render, redirect
from bookings.models import Booking
import os
from users.models import User
from django.core.mail import send_mail

def payment(request):

    booking = Booking.objects.get(id=request.session['booking_id'])

    amount = booking.total_amount * 100

    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID,
                                   settings.RAZORPAY_KEY_SECRET))

    order = client.order.create({
        "amount": amount,
        "currency": "INR",
        "payment_capture": "1"
    })

    return render(request, "payment.html", {
        "order": order,
        "booking": booking,
        "razorpay_key": settings.RAZORPAY_KEY_ID
    })

def my_bookings(request):

    if 'user_id' not in request.session:
        return redirect('login')

    user = User.objects.get(id=request.session['user_id'])

    bookings = Booking.objects.filter(user=user)

    return render(request,"my_bookings.html",{"bookings":bookings})

from django.shortcuts import redirect
from bookings.models import Booking
from payments.models import Payment

def payment_success(request):

    payment_id = request.GET.get("payment_id")
    order_id = request.GET.get("order_id")

    booking = Booking.objects.get(id=request.session['booking_id'])

    Payment.objects.create(

        booking=booking,
        user=booking.user,
        amount=booking.total_amount,
        payment_method='Razorpay',
        transaction_id=order_id or payment_id,
        payment_status='completed',
        payment_id=payment_id,
        status="success"

    )

    vehicle = booking.vehicle
    vehicle.status = 'booked'
    vehicle.save()

    # --- RAZORPAY ROUTE AUTOMATED TRANSFER ---
    owner = vehicle.owner
    if owner.razorpay_account_id:
        try:
            client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
            
            # Amount to transfer (90% commission to owner)
            transfer_amount = int(booking.total_amount * 0.90 * 100) # In cents
            
            client.transfer.create({
                "account": owner.razorpay_account_id,
                "amount": transfer_amount,
                "currency": "INR",
                "notes": {
                    "booking_id": str(booking.id),
                    "vehicle": vehicle.vehicle_name
                },
                "linked_account_notes": [
                    "booking_id"
                ]
            })
            # Optionally log success in a model field or separate log
        except Exception as e:
            print(f"Razorpay Route Transfer Error: {str(e)}")
            # You might want to flag this for manual review if it fails
    # ----------------------------------------

    send_mail(
        "Booking Confirmation - Vehicle Rental System",
        f"Hello {booking.user.name},\n\nYour booking for {vehicle.vehicle_name} from {booking.start_date} to {booking.end_date} has been successfully confirmed.\n\nTotal Amount Paid: ₹{booking.total_amount}\n\nThank you for choosing our service!",
        "fixflash2@gmail.com",
        [booking.user.email],
        fail_silently=False,
    )

    return redirect("my_bookings")
