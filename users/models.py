from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User as DjangoUser

class User(models.Model):

    ROLE_CHOICES = (
        ('user','User'),
        ('owner','Vehicle Owner'),
        ('admin','Admin'),
    )

    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    password = models.CharField(max_length=100)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    
    # Razorpay Route integration
    razorpay_account_id = models.CharField(max_length=50, null=True, blank=True)

    def __str__(self):
        return self.name

class VehicleOwner(models.Model):
    owner_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    password = models.CharField(max_length=100)

    def __str__(self):
        return self.owner_name
    
class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.message
    
class OwnerRequest(models.Model):

    name = models.CharField(max_length=100)
    email = models.EmailField()
    address = models.TextField(max_length=500)
    phone = models.CharField(max_length=15)

    status = models.CharField(max_length=20, default="pending")

    created_at = models.DateTimeField(auto_now_add=True)
    
@receiver(post_save, sender=DjangoUser)
def sync_custom_admin(sender, instance, **kwargs):
    if instance.is_superuser:
        email = instance.email if instance.email else f"{instance.username}@example.com"
        
        custom_user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'name': instance.username,
                'phone': '0000000000',
                'password': instance.password,
                'role': 'admin'
            }
        )
        if not created:
            custom_user.password = instance.password
            custom_user.role = 'admin'
            custom_user.save()
