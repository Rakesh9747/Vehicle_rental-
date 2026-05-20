from django.db import models
from users.models import User
from vehicles.models import Vehicle

class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ]

    user = models.ForeignKey(User,on_delete=models.CASCADE)
    vehicle = models.ForeignKey(Vehicle,on_delete=models.CASCADE)

    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)

    driving_license = models.FileField(upload_to='documents/',blank=True, null=True)
    aadhar_card = models.FileField(upload_to='documents/',blank=True, null=True)

    delivery_location = models.CharField(max_length=200)

    driver_option = models.CharField(max_length=20)

    days = models.IntegerField()

    total_amount = models.IntegerField()

    status = models.CharField(max_length=20,default="pending")
    cancel_reason = models.TextField(blank=True, null=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    refund_amount = models.IntegerField(default=0)

    def __str__(self):
        return str(self.user)