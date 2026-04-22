from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class TourPackage(models.Model):
    destination = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    duretion = models.TextField(blank=True, null=True)  # Duration in days
    meals_included = models.BooleanField(default=False)
    persons = models.IntegerField(blank=True, null=True)  # Number of persons allowed
    transportation = models.CharField(max_length=100,blank=True, null=True)  # e.g., Bus, Train, Flight
    activities = models.TextField(blank=True, null=True)  # Activities included in the package
    details = models.TextField()
    image= models.ImageField(upload_to='media/', blank=True, null=True)
    
    

    def __str__(self):
        return self.destination

class Booking(models.Model):
    PAYMENT_METHOD_CHOICES = [
        ('razorpay', 'Razorpay'),
        ('upi', 'UPI'),
        ('card', 'Card'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    tour_package = models.ForeignKey(TourPackage, on_delete=models.CASCADE)
    travel_date = models.DateField(blank=True, null=True)
    number_of_people = models.PositiveIntegerField(default=1)
    contact_name = models.CharField(max_length=120, blank=True)
    contact_email = models.EmailField(blank=True)
    contact_phone = models.CharField(max_length=20, blank=True)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, blank=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    status = models.CharField(max_length=20, default='Pending')
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Booking {self.id} by {self.user.username}"

class CustomerFeedback(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    tour_package = models.ForeignKey(TourPackage, on_delete=models.CASCADE)
    rating = models.PositiveIntegerField()
    review = models.TextField()

    def __str__(self):
        return f"Feedback by {self.user.username} on {self.tour_package.destination}"
    
class Enquiry(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.email})"
