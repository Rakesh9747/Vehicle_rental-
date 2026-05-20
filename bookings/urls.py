from django.urls import path
from . import views

urlpatterns = [
    path('book_vehicle/<int:vehicle_id>/', views.book_vehicle, name='book_vehicle'),
    path('my_bookings/', views.my_bookings, name='my_bookings'),
    path('cancel-booking/<int:booking_id>/', views.cancel_booking, name='cancel_booking'),
    path('process-refund/<int:booking_id>/', views.process_refund, name='process_refund'),
    path('complete-booking/<int:booking_id>/', views.complete_booking, name='complete_booking'),
    path('owner_booking_history/', views.owner_booking_history, name='owner_booking_history'),
    path('owner_accept_booking/<int:booking_id>/', views.owner_accept_booking, name='owner_accept_booking'),
    path('owner_reject_booking/<int:booking_id>/', views.owner_reject_booking, name='owner_reject_booking'),
]