from django.urls import path
from . import views

urlpatterns = [

path('login/', views.login_view, name='login'),
path('register/', views.register, name='register'),
path('logout/', views.logout_view, name='logout'),
path('owner-dashboard/', views.owner_dashboard, name='owner_dashboard'),
path('owner-payout-settings/', views.owner_payout_settings, name='owner_payout_settings'),
path('owner-help/', views.owner_help, name='owner_help'),
path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
path('admin-reviews/', views.admin_reviews, name='admin_review'),
path('approve-vehicle/<int:vehicle_id>/', views.approve_vehicle, name='approve_vehicle'),
path('reject-vehicle/<int:vehicle_id>/', views.reject_vehicle, name='reject_vehicle'),
path('forgot-password/', views.forgot_password, name='forgot_password'),
path('verify-otp/', views.verify_otp, name='verify_otp'),
path('reset-password/', views.reset_password, name='reset_password'),
path('admin-users/', views.admin_users, name='admin_users'),

path('admin-owners/', views.admin_owners, name='admin_owners'),

path('admin-vehicles/', views.admin_vehicles, name='admin_vehicles'),

path('admin-bookings/', views.admin_bookings, name='admin_bookings'),
path('become-owner/', views.become_owner, name='become_owner'),

path('admin-payments/', views.admin_payments, name='admin_payments'),
path('create-owner/', views.create_owner, name='create_owner'),
path('create-admin/', views.create_admin, name='create_admin'),
path('fetch-owners/', views.fetch_google_responses, name='fetch_owners'),
path('owner-requests/', views.owner_requests, name='owner_requests'),
path('approve-owner/<int:id>/', views.approve_owner, name='approve_owner'),
path('request-booking-payout/<int:booking_id>/', views.request_booking_payout, name='request_booking_payout'),
path('approve-withdrawal/<int:req_id>/', views.approve_withdrawal, name='approve_withdrawal'),
path('profile/', views.profile, name='profile'),
]
