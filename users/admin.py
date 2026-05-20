from django.contrib import admin
from .models import User, VehicleOwner, Notification

admin.site.register(User)
admin.site.register(VehicleOwner)
admin.site.register(Notification)