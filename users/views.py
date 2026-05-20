from django.shortcuts import render, redirect
from django.core.exceptions import ObjectDoesNotExist
from razorpay import Payment

from vehicles.models import Vehicle
from payments.models import Payment, WithdrawalRequest
from bookings.models import Booking
from .models import User, OwnerRequest
from django.contrib.auth.hashers import make_password, check_password
from django.contrib import messages

def register(request):
    if request.method == "POST":
        name = request.POST['name']
        email = request.POST['email'].strip().lower()
        phone = request.POST['phone']
        password = request.POST['password']
        role = request.POST.get('role', 'user')

        if User.objects.filter(email=email).exists():
            return render(request, "register.html", {"error": "Email already registered"})

        hashed_password = make_password(password)
        User.objects.create(
            name=name,
            email=email,
            phone=phone,
            password=hashed_password,
            role=role
        )

        return redirect('login')

    return render(request,"register.html")

def login_view(request):
    if request.method == "POST":
        email = request.POST['email']
        password = request.POST['password']

        try:
            email_norm = email.strip().lower()
            password_norm = password.strip()
            user = User.objects.get(email__iexact=email_norm)
            if not check_password(password_norm, user.password):
                raise ValueError("Invalid password")


            request.session['user_id'] = user.id
            request.session['user_name'] = user.name
            request.session['role'] = user.role

            if user.role == "admin":
                return redirect('admin_dashboard')

            elif user.role == "owner":
                return redirect('owner_dashboard')

            else:
                return redirect('home')

        except:
            return render(request,"login.html",{"error":"Invalid login"})

    return render(request,"login.html")

def logout_view(request):
    request.session.flush()
    return redirect('home')


def user_dashboard(request):
    return render(request,"home.html")


from vehicles.models import Vehicle
from bookings.models import Booking
from django.db.models import Sum

def owner_dashboard(request):

    if request.session.get('role') != 'owner':
        return redirect('home')

    owner = User.objects.get(id=request.session['user_id'])

    vehicles = Vehicle.objects.filter(owner=owner)

    bookings = Booking.objects.filter(vehicle__owner=owner)

    total_vehicles = vehicles.count()

    total_bookings = bookings.count()

    total_earnings = bookings.exclude(status__in=['cancelled', 'completed']).aggregate(Sum('total_amount'))['total_amount__sum'] or 0

    from payments.models import WithdrawalRequest
    pending_payouts = WithdrawalRequest.objects.filter(owner=owner, status='pending').aggregate(Sum('amount'))['amount__sum'] or 0
    completed_payouts = WithdrawalRequest.objects.filter(owner=owner, status='paid').aggregate(Sum('amount'))['amount__sum'] or 0

    from django.utils import timezone
    today = timezone.now().date()

    pending_approvals = bookings.filter(status='pending').count()
    recent_bookings = bookings.order_by('-id')[:5]

    context = {
        "total_vehicles": total_vehicles,
        "total_bookings": total_bookings,
        "total_earnings": total_earnings,
        "pending_payouts": pending_payouts,
        "completed_payouts": completed_payouts,
        "pending_approvals": pending_approvals,
        "recent_bookings": recent_bookings,
        "today": today
    }

    return render(request, "owner_dashboard.html", context)


def owner_payout_settings(request):
    if request.session.get('role') != 'owner':
        return redirect('home')

    owner = User.objects.get(id=request.session['user_id'])

    if request.method == "POST":
        razorpay_account_id = request.POST.get('razorpay_account_id', '').strip()
        owner.razorpay_account_id = razorpay_account_id
        owner.save()
        messages.success(request, "Payout settings updated successfully! Your automated split is now active.")
        return redirect('owner_payout_settings')

    return render(request, "owner_payout_settings.html", {"owner": owner})

def owner_help(request):
    if request.session.get('role') != 'owner':
        return redirect('home')
    return render(request, "owner_help.html")


def admin_dashboard(request):
    from vehicles.models import Vehicle
    from bookings.models import Booking
    from payments.models import Payment

    users_count = User.objects.filter(role="user").count()
    owners_count = User.objects.filter(role="owner").count()
    vehicles_count = Vehicle.objects.filter(status="approved").count()
    bookings_count = Booking.objects.filter(status="completed").count()
    payments_count = Payment.objects.count()
    total_collected = Payment.objects.aggregate(t=Sum('amount'))['t'] or 0
    total_refunded = Payment.objects.filter(status='refunded').aggregate(t=Sum('amount'))['t'] or 0
    total_amount = total_collected - total_refunded

    cancelled_bookings = Booking.objects.filter(status='cancelled')
    
    # Calculate Total Refund: Only bookings with successfully paid but not yet refunded payments
    from django.db.models import Exists, OuterRef
    has_payment = Payment.objects.filter(booking=OuterRef('pk'))
    pending_refund_bookings = cancelled_bookings.annotate(has_pay=Exists(has_payment)).filter(has_pay=True).exclude(payment__status='refunded')
    
    total_refund = pending_refund_bookings.aggregate(Sum('refund_amount'))['refund_amount__sum'] or 0

    context = {
        "users_count": users_count,
        "owners_count": owners_count,
        "vehicles_count": vehicles_count,
        "bookings_count": bookings_count,
        "payments_count": payments_count,
        "total_amount":total_amount,
        "cancelled_bookings": cancelled_bookings,
        "total_refund": total_refund
    }

    pending_payouts = WithdrawalRequest.objects.filter(status='pending')
    context["pending_payouts"] = pending_payouts

    # Add pending owner requests count
    context["pending_owner_requests_count"] = OwnerRequest.objects.filter(status='pending').count()

    return render(request,"admin_dashboard.html",context)

def admin_reviews(request):
    reviews= Vehicle.objects.all()
    return render(request,"admin_vehicles.html",{"reviews":reviews})

def approve_vehicle(request,vehicle_id):
    vehicle = Vehicle.objects.get(id=vehicle_id)
    vehicle.status = "approved"
    vehicle.save()
    return redirect("admin_dashboard")


def reject_vehicle(request,vehicle_id):
    vehicle = Vehicle.objects.get(id=vehicle_id)
    vehicle.status = "rejected"
    vehicle.save()
    return redirect("admin_dashboard")


def admin_users(request):
    # Include both standard users and owners in the 'Users' list
    # but exclude admins.
    users = User.objects.exclude(role="admin")
    return render(request, "admin_users.html", {"users": users})



def admin_owners(request):
    owners_qs = User.objects.filter(role="owner")
    owner_data = []
    for owner in owners_qs:
        active_vehicles = owner.vehicle_set.exclude(status__in=['pending', 'rejected'])
        owner_data.append({
            'owner': owner,
            'active_vehicles': active_vehicles,
            'count': active_vehicles.count()
        })
    return render(request,"admin_owners.html",{"owner_data": owner_data})


def admin_vehicles(request):
    vehicles = Vehicle.objects.all()
    return render(request,"admin_vehicles.html",{"vehicles":vehicles})


def admin_bookings(request):
    bookings = Booking.objects.all()
    return render(request,"admin_bookings.html",{"bookings":bookings})


def admin_payments(request):
    payments = Payment.objects.all()
    return render(request,"admin_payments.html",{"payments":payments})

def become_owner(request):
    if request.method == "POST":
        user_id = request.session.get('user_id')
        if not user_id:
            return redirect('login')
        
        try:
            user = User.objects.get(id=user_id)
            if user.role == 'owner':
                messages.info(request, "You are already a vehicle owner.")
                return redirect('owner_dashboard')
            
            # Check if a pending request already exists
            if OwnerRequest.objects.filter(email=user.email, status='pending').exists():
                messages.info(request, "Your request is already pending review.")
                return redirect('become_owner')

            # Create the request
            OwnerRequest.objects.create(
                name=user.name,
                email=user.email,
                phone=user.phone,
                address="Profile Upgrade Request", # Since they are already a user
                status="pending"
            )
            messages.success(request, "Your request to become an owner has been sent! Admin will review it shortly.")
            return redirect('become_owner')
        except User.DoesNotExist:
            return redirect('login')

    return render(request, "become_owner.html")



def create_owner(request):

    if request.session.get('role') != 'admin':
        return redirect('home')

    if request.method == "POST":

        name = request.POST['name']
        email = request.POST['email']
        phone = request.POST['phone']
        password = request.POST['password']

        if User.objects.filter(email=email).exists():
            return render(request, "create_owner.html", {"error": "Email already exists"})

        hashed_password = make_password(password)
        User.objects.create(
            name=name,
            email=email,
            phone=phone,
            password=hashed_password,
            role="owner"
        )

        from django.core.mail import send_mail
        send_mail(
            "Owner Account Created",
            f"Hello {name},\n\nYour owner account has been created.\n\nLogin Email: {email}\nPassword: {password}\n\nYou can now login and add your vehicles.\n",
            "fixflash2@gmail.com",
            [email],
            fail_silently=False,
        )

        return redirect('admin_owners')

    return render(request, "create_owner.html")


def create_admin(request):
    if request.session.get('role') != 'admin':
        return redirect('home')

    if request.method == "POST":
        name = request.POST['name']
        email = request.POST['email']
        phone = request.POST['phone']
        password = make_password(request.POST['password'])
        if User.objects.filter(email=email).exists():
            return render(request, "create_admin.html", {"error": "Email already exists"})

        User.objects.create(
            name=name,
            email=email,
            phone=phone,
            password=password,
            role="admin"
        )
        return redirect('admin_owners')

    return render(request, "create_admin.html")

def owner_requests(request):
    requests = OwnerRequest.objects.all()
    return render(request,"owner_requests.html",{"requests":requests})



from django.core.mail import send_mail
import random

def approve_owner(request, id):
    req = OwnerRequest.objects.get(id=id)
    
    # Check if a user with this email already exists
    try:
        existing_user = User.objects.get(email=req.email)
        # Upgrade existing user
        existing_user.role = "owner"
        existing_user.save()
        
        status_msg = f"User account for {req.name} has been upgraded to Owner."
        email_body = f"Hello {req.name},\n\nYour request to become a Vehicle Owner has been approved! Your existing account has been upgraded.\n\nYou can now access the Owner Dashboard using your existing login credentials.\n"
        
    except User.DoesNotExist:
        # Create new user
        password = str(random.randint(100000, 999999))
        hashed_password = make_password(password)
        
        User.objects.create(
            name=req.name,
            email=req.email,
            phone=req.phone,
            password=hashed_password,
            role="owner"
        )
        status_msg = f"New Owner account created for {req.name}."
        email_body = f"Hello {req.name},\n\nYour owner account has been created.\n\nLogin Email: {req.email}\nPassword: {password}\n\nYou can now login and add your vehicles.\n"

    req.status = "approved"
    req.save()

    # Send email
    send_mail(
        "Owner Account Approved - DriveEase",
        email_body,
        "fixflash2@gmail.com",
        [req.email],
        fail_silently=False,
    )

    messages.success(request, status_msg)
    return redirect('owner_requests')


import requests
import csv
from io import StringIO
from .models import OwnerRequest

def fetch_google_responses(request):
    url="https://docs.google.com/spreadsheets/d/1cSSg3Jg5LOmIIwfYNl98jB_DNwvyqQWwqwjAeu1gxJo/export?format=csv"

    response = requests.get(url)
    data = response.content.decode('utf-8')

    csv_file = StringIO(data)
    reader = csv.reader(csv_file)

    next(reader)  # skip header

    for row in reader:

        name = row[1]
        email = row[2]
        phone = row[3]

        if not OwnerRequest.objects.filter(email=email).exists():

            OwnerRequest.objects.create(
                name=name,
                email=email,
                phone=phone
            )

    return redirect('owner_requests')

def request_booking_payout(request, booking_id):
    if request.session.get('role') != 'owner':
        return redirect('home')
        
    try:
        booking = Booking.objects.get(id=booking_id)
        from django.utils import timezone
        today = timezone.now().date()
        
        if booking.status not in ['cancelled', 'withdraw_requested', 'done'] and today >= booking.end_date:
            WithdrawalRequest.objects.create(
                owner=booking.vehicle.owner, 
                amount=booking.total_amount, 
                booking=booking
            )
            booking.status = 'withdraw_requested'
            booking.save()
            messages.success(request, f"Successfully requested a payout for the {booking.vehicle.vehicle_name} trip.")
    except Booking.DoesNotExist:
        pass
            
    return redirect('owner_dashboard')

def approve_withdrawal(request, req_id):
    if request.session.get('role') != 'admin':
        return redirect('home')
        
    try:
        req = WithdrawalRequest.objects.get(id=req_id)
        from django.utils import timezone
        req.status = 'paid'
        req.paid_at = timezone.now()
        req.save()
        
        if req.booking:
            req.booking.status = 'done'
            req.booking.save()
            
            vehicle = req.booking.vehicle
            vehicle.status = 'available'
            vehicle.save()
            
        messages.success(request, f"Payout of ₹{req.amount} for {req.owner.name} marked as paid. Vehicle unlocked for next trips.")
    except WithdrawalRequest.DoesNotExist:
        pass
        
    return redirect('admin_dashboard')

def forgot_password(request):
    if request.method == "POST":
        email = request.POST.get('email')
        try:
            user = User.objects.get(email__iexact=email.strip().lower())
            otp = str(random.randint(100000, 999999))
            request.session['reset_email'] = user.email
            request.session['reset_otp'] = otp
            
            send_mail(
                "Password Reset OTP",
                f"Your OTP for password reset is {otp}",
                "fixflash2@gmail.com",
                [user.email],
                fail_silently=False,
            )
            return redirect('verify_otp')
        except User.DoesNotExist:
            return render(request, "forgot_password.html", {"error": "Email not found"})
            
    return render(request, "forgot_password.html")

def verify_otp(request):
    if 'reset_email' not in request.session:
        return redirect('forgot_password')
        
    if request.method == "POST":
        otp = request.POST.get('otp')
        if otp == request.session.get('reset_otp'):
            request.session['otp_verified'] = True
            return redirect('reset_password')
        else:
            return render(request, "verify_otp.html", {"error": "Invalid OTP"})
            
    return render(request, "verify_otp.html")

def reset_password(request):
    if not request.session.get('otp_verified'):
        return redirect('forgot_password')
        
    if request.method == "POST":
        new_password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        
        if new_password != confirm_password:
            return render(request, "reset_password.html", {"error": "Passwords do not match"})
            
        email = request.session.get('reset_email')
        try:
            user = User.objects.get(email=email)
            user.password = make_password(new_password)
            user.save()
            
            # Clear session variables
            if 'reset_email' in request.session:
                del request.session['reset_email']
            if 'reset_otp' in request.session:
                del request.session['reset_otp']
            if 'otp_verified' in request.session:
                del request.session['otp_verified']
            
            return redirect('login')
        except User.DoesNotExist:
            return redirect('forgot_password')
            
    return render(request, "reset_password.html")

def profile(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
    
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return redirect('logout')

    if request.method == "POST":
        user.name = request.POST.get('name')
        user.phone = request.POST.get('phone')
        user.save()
        
        # Update session name if it changed
        request.session['user_name'] = user.name
        
        messages.success(request, "Your profile has been updated successfully!")
        return redirect('profile')

    # Fetch stats based on role
    stats = {}
    if user.role == 'user':
        stats['bookings_count'] = Booking.objects.filter(user=user).count()
        stats['active_bookings'] = Booking.objects.filter(user=user, status__in=['pending', 'approved', 'active']).count()
    elif user.role == 'owner':
        stats['vehicles_count'] = Vehicle.objects.filter(owner=user).count()
        stats['total_bookings'] = Booking.objects.filter(vehicle__owner=user).count()
    elif user.role == 'admin':
        stats['pending_vehicles'] = Vehicle.objects.filter(status='pending').count()
        stats['total_users'] = User.objects.count()

    context = {
        'user': user,
        'stats': stats
    }
    return render(request, 'profile.html', context)
