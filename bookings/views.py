from urllib import request

from django.shortcuts import render, redirect
from vehicles.models import Vehicle
from .models import Booking
from users.models import User

import math
import json
import urllib.request
import urllib.parse
from datetime import datetime, time, timedelta
from django.utils import timezone
from django.contrib import messages
from .models import Booking
from django.core.mail import send_mail

from django.conf import settings

def get_coordinates(address):
    """
    Get coordinates using OpenStreetMap (Nominatim) - Truly Free & No Key Required.
    """
    try:
        # Nominatim requires a User-Agent to avoid blocking
        url = f"https://nominatim.openstreetmap.org/search?q={urllib.parse.quote(address)}&format=json&limit=1"
        req = urllib.request.Request(url)
        req.add_header('User-Agent', 'DriveEase-Rental-App')
        
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            if data:
                return float(data[0]['lat']), float(data[0]['lon'])
    except Exception as e:
        print(f"OSM Geocoding Error: {e}")
    
    return None, None


def haversine(lat1, lon1, lat2, lon2):
    R = 6371  # Radius of Earth in kilometers
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))

def book_vehicle(request, vehicle_id):

    if 'user_id' not in request.session:
        return redirect('login')

    vehicle = Vehicle.objects.get(id=vehicle_id)

    if request.method == "POST":
        start_date = datetime.strptime(request.POST['start_date'], "%Y-%m-%d").date()
        end_date = datetime.strptime(request.POST['end_date'], "%Y-%m-%d").date()

        today = timezone.now().date()

        if start_date < today:
            messages.error(request, "Pickup date cannot be in the past.")
            return redirect(request.path)
            
        if end_date < start_date:
            messages.error(request, "Return date cannot be earlier than pickup date.")
            return redirect(request.path)

        days = (end_date - start_date).days + 1

        # Check overlapping bookings
        conflict = Booking.objects.filter(
            vehicle=vehicle,
            start_date__lte=end_date,
            end_date__gte=start_date
        ).exclude(status='cancelled').exists()

        if conflict:
            messages.error(request,"Vehicle already booked for selected dates")
            return redirect(request.path)

        license = request.FILES['driving_license']
        aadhar = request.FILES['aadhar_card']

        location_name = request.POST['location']
        lat2 = request.POST.get('lat')
        lng2 = request.POST.get('lng')

        # Check Delivery Distance (Strict Radius Check)
        lat1, lon1 = vehicle.latitude, vehicle.longitude
        
        # Fallback to geocoding only if coordinates are missing from the vehicle object
        if not lat1 or not lon1:
            lat1, lon1 = get_coordinates(vehicle.location)

        if lat1 and lon1:
            # Get user delivery coordinates from form
            if lat2 and lng2:
                distance = haversine(lat1, lon1, float(lat2), float(lng2))
                
                # We use vehicle.max_delivery_range (Owner's set limit)
                if distance > vehicle.max_delivery_range:
                    messages.error(request, f"OUT OF RANGE: This vehicle is located in {vehicle.location} and the owner only delivers up to {vehicle.max_delivery_range} km. Your current selection is {round(distance, 1)} km away. Please choose a closer location.")
                    return redirect(request.path)
            else:
                # If no lat2/lng2 provided, we can't verify, so we force them to use the autocomplete
                messages.error(request, "Please select an address from the location suggestions to verify distance.")
                return redirect(request.path)

                
        driver_option = request.POST['driver_option']
        total = vehicle.price_per_day * days

        user = User.objects.get(id=request.session['user_id'])

        booking = Booking.objects.create(
            user=user,
            vehicle=vehicle,
            start_date=start_date,
            end_date=end_date,
            driving_license=license,
            aadhar_card=aadhar,
            delivery_location=location_name,
            driver_option=driver_option,
            days=days,
            total_amount=total
        )

        request.session['booking_id'] = booking.id
        return redirect('payment')

    return render(request, "book_vehicle.html", {
        "vehicle": vehicle
    })


def my_bookings(request):

    if 'user_id' not in request.session:
        return redirect('login')

    user = User.objects.get(id=request.session['user_id'])

    bookings = Booking.objects.filter(user=user).order_by('-id')
    
    from django.utils import timezone
    today = timezone.now().date()

    return render(request,"my_bookings.html",{"bookings":bookings, "today": today})

def cancel_booking(request, booking_id):
    if 'user_id' not in request.session:
        return redirect('login')
        
    try:
        booking = Booking.objects.get(id=booking_id, user_id=request.session['user_id'])
    except Booking.DoesNotExist:
        return redirect('my_bookings')
        
    if request.method == "POST":
        reason = request.POST.get('reason', '')
        
        # Calculate Refund Percentage
        now = timezone.now()
        # Combine start_date with 9:00 AM
        pickup_time = timezone.make_aware(datetime.combine(booking.start_date, time(9, 0)))
        
        time_diff = pickup_time - now
        hours_diff = time_diff.total_seconds() / 3600
        
        refund_percentage = 0
        if hours_diff > 24:
            refund_percentage = 100
        elif hours_diff > 12:
            refund_percentage = 75
        elif hours_diff > 6:
            refund_percentage = 50
        else:
            refund_percentage = 0
            
        booking.status = 'cancelled'
        booking.cancel_reason = reason
        booking.cancelled_at = now
        booking.refund_amount = int(booking.total_amount * (refund_percentage / 100))
        booking.save()
        
        vehicle = booking.vehicle
        vehicle.status = 'available'
        vehicle.save()
        
        payment = booking.payment_set.first()
        if payment:
            payment.payment_status = 'cancelled'
            payment.status = 'cancelled'
            payment.save()
            
        send_mail(
            "Booking Cancellation - Vehicle Rental System",
            f"Hello {booking.user.name},\n\nYour booking for {booking.vehicle.vehicle_name} from {booking.start_date} to {booking.end_date} has been cancelled.\nReason: {booking.cancel_reason}\n\nRefund Percentage: {refund_percentage}%\nCalculated Refund: ₹{booking.refund_amount}\n\nThank you.",
            "fixflash2@gmail.com",
            [booking.user.email],
            fail_silently=False,
        )
            
        messages.success(request, f"Booking cancelled successfully. Refund of {refund_percentage}% (₹{booking.refund_amount}) will be processed.")
        return redirect('my_bookings')
        
    return render(request, "cancel_booking.html", {"booking": booking})

import razorpay
from django.conf import settings

def process_refund(request, booking_id):
    if request.session.get('role') != 'admin':
        return redirect('home')
        
    if request.method == "POST":
        try:
            booking = Booking.objects.get(id=booking_id)
            payment = booking.payment_set.first()
            
            if payment and payment.payment_id:
                client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
                # Use the calculated refund amount
                refund_amount_cents = int(booking.refund_amount * 100)
                try:
                    if refund_amount_cents > 0:
                        client.payment.refund(payment.payment_id, {
                            "amount": refund_amount_cents
                        })
                        messages.success(request, f"Razorpay Refund of ₹{booking.refund_amount} processed successfully for {booking.user.name}.")
                    else:
                        messages.info(request, f"No refund amount due for {booking.user.name} based on cancellation policy.")
                        
                    payment.payment_status = 'refunded'
                    payment.status = 'refunded'
                    payment.save()
                except Exception as e:
                    messages.error(request, f"Razorpay Error: {str(e)}")
            elif payment:
                payment.payment_status = 'refunded'
                payment.status = 'refunded'
                payment.save()
                messages.success(request, f"Refund of ₹{booking.refund_amount} marked as processed for {booking.user.name} (Manual/No Payment ID).")
            else:
                booking.status = 'dismissed'
                booking.save()
                messages.info(request, f"Cancelled booking for {booking.user.name} dismissed (no payment record).")
        except Booking.DoesNotExist:
            messages.error(request, "Booking not found.")
            
    return redirect('admin_dashboard')

def complete_booking(request, booking_id):
    if request.session.get('role') not in ['admin', 'owner']:
        return redirect('home')
        
    try:
        booking = Booking.objects.get(id=booking_id)
        
        # Check if today is strictly after the return date
        from django.utils import timezone
        today = timezone.now().date()
        
        if today <= booking.end_date:
            messages.error(request, f"Trip cannot be completed yet. The rental period ends on {booking.end_date|date:'d M Y'}. Please wait until the trip is over.")
            return redirect(request.META.get('HTTP_REFERER', 'owner_dashboard'))

        booking.status = 'completed'
        booking.save()
        
        vehicle = booking.vehicle
        vehicle.status = 'available'
        vehicle.save()
        
        messages.success(request, f"Trip completed! Earnings for {vehicle.vehicle_name} are now formally added to your withdrawable balance.")
    except Booking.DoesNotExist:
        pass
        
    return redirect(request.META.get('HTTP_REFERER', 'owner_dashboard'))

def owner_booking_history(request):
    if 'user_id' not in request.session or request.session.get('role') != 'owner':
        return redirect('login')
        
    owner_id = request.session['user_id']
    # Fetch bookings for all vehicles owned by this user
    bookings = Booking.objects.filter(vehicle__owner_id=owner_id).order_by('-id')
    
    from django.utils import timezone
    today = timezone.now().date()
    
    return render(request, "owner_booking_history.html", {"bookings": bookings, "today": today})

def owner_accept_booking(request, booking_id):
    if request.session.get('role') != 'owner':
        return redirect('login')
        
    try:
        booking = Booking.objects.get(id=booking_id, vehicle__owner_id=request.session['user_id'])
        booking.status = 'approved'
        booking.save()
        messages.success(request, f"Booking for {booking.vehicle.vehicle_name} has been accepted. You can now contact the customer.")
    except Booking.DoesNotExist:
        messages.error(request, "Booking not found.")
        
    return redirect('owner_booking_history')

def owner_reject_booking(request, booking_id):
    if request.session.get('role') != 'owner':
        return redirect('login')
        
    try:
        booking = Booking.objects.get(id=booking_id, vehicle__owner_id=request.session['user_id'])
        booking.status = 'rejected'
        booking.save()
        
        # Reset vehicle status to available so it shows on home page
        vehicle = booking.vehicle
        vehicle.status = 'available'
        vehicle.save()
        
        messages.warning(request, f"Booking for {vehicle.vehicle_name} has been rejected. The vehicle is now listed as available again.")
    except Booking.DoesNotExist:
        messages.error(request, "Booking not found.")
        
    return redirect('owner_booking_history')
