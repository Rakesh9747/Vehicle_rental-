from django.db import models
from users.models import User

class Vehicle(models.Model):

    STATUS_CHOICES = (
        ('booked','Booked'),
        ('available','Available')
    )

    VEHICLE_TYPE_CHOICES = (
        ('car', 'Car'),
        ('bike', 'Bike'),
        ('scooty', 'Scooty'),
        ('other', 'Other'),
    )

    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    vehicle_name = models.CharField(max_length=100)
    brand = models.CharField(max_length=100)
    vehicle_type = models.CharField(max_length=20, choices=VEHICLE_TYPE_CHOICES, default='car')
    engine_cc = models.IntegerField()
    year_purchased = models.IntegerField()
    price_per_day = models.IntegerField()

    image = models.ImageField(upload_to='vehicles/', blank=True, null=True)

    document = models.FileField(upload_to='vehicle_documents/', blank=True, null=True)

    location = models.CharField(max_length=100, default="Not Specified")
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    max_delivery_range = models.IntegerField(default=50)

    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='available')


    def __str__(self):
        return self.vehicle_name
    
class VehicleImage(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE)
    image = models.ImageField(upload_to='vehicle')

    def __str__(self):
        return str(self.vehicle)
    
from users.models import User

class Review(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE)
    rating = models.IntegerField()
    comment = models.TextField()

    def __str__(self):
        return str(self.rating)