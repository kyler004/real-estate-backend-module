from django.conf import settings
from django.db import models
from django.utils import timezone

User = settings.AUTH_USER_MODEL

class Address(models.Model):
    street_address = models.CharField(max_length=255, blank=True, null=True)
    city = models.CharField(max_length=120)
    postal_code = models.CharField(max_length=20, blank=True, null=True)
    district = models.CharField(max_length=120, blank=True, null=True)
    latitude = models.FloatField(blank=True, null=True)
    longitude = models.FloatField(blank=True, null=True)

    def __str__(self):
        return f"{self.city} - {self.street_address or ''}"

class Property(models.Model):
    TYPE_CHOICES = [
        ("APARTMENT", "Apartment"),
        ("HOUSE", "House"),
        ("STUDIO", "Studio"),
        ("VILLA", "Villa"),
        ("OFFICE", "Office"),
        ("COMMERCIAL", "Commercial"),
        ("ROOM", "Room"),
    ]

    STATUS_CHOICES = [
        ("DRAFT", "Draft"),
        ("PENDING", "Pending"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
        ("PUBLISHED", "Published"),
        ("RENTED", "Rented"),
        ("DELETED", "Deleted"),
        ("EXPIRED", "Expired"),
    ]

    landlord = models.ForeignKey(User, on_delete=models.CASCADE, related_name="properties")
    title = models.CharField(max_length=200)
    description = models.TextField()
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    surface = models.FloatField(null=True, blank=True)
    number_of_rooms = models.IntegerField(null=True, blank=True)
    number_of_bedrooms = models.IntegerField(null=True, blank=True)
    number_of_bathrooms = models.IntegerField(null=True, blank=True)
    floor = models.IntegerField(null=True, blank=True)
    furnished = models.BooleanField(default=False)
    monthly_rent = models.DecimalField(max_digits=12, decimal_places=2)
    charges = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    charges_included = models.BooleanField(default=False)
    deposit = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    agency_fees = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="DRAFT")
    view_count = models.IntegerField(default=0)
    address = models.OneToOneField(Address, on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.title} ({self.type})"

class Photo(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name="photos")
    file = models.ImageField(upload_to="properties/")
    thumbnail = models.ImageField(upload_to="properties/thumbnails/", null=True, blank=True)
    is_primary = models.BooleanField(default=False)
    order = models.IntegerField(default=0)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Photo {self.id} - {self.property_id}"
