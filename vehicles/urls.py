from django.urls import path
from . import views
from .views import vehicle_list

urlpatterns = [
path('vehicles/', vehicle_list, name='vehicle_list'),
path('add-vehicle/', views.add_vehicle, name='add_vehicle'),
path('my-vehicles/', views.my_vehicles, name='my_vehicles'),
path('approve-vehicle/<int:id>/', views.approve_vehicle, name='approve_vehicle'),
path('reject-vehicle/<int:id>/', views.reject_vehicle, name='reject_vehicle'),
path('vehicle-details/<int:id>/', views.vehicle_details, name='vehicle_details'),
]
