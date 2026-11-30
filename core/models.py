
from django.db import models
from django.contrib.auth.models import User


class Commodity(models.Model):
    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class Market(models.Model):
    name = models.CharField(max_length=150)
    location = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class Unit(models.Model):
    name = models.CharField(max_length=100, unique=True)
    abbreviation = models.CharField(max_length=20, unique=True)

    def __str__(self):
        return self.abbreviation

    class Meta:
        ordering = ['name']


class PriceObservation(models.Model):

    AVAILABILITY_CHOICES = [
        ('available', 'Available'),
        ('limited', 'Limited'),
        ('unavailable', 'Unavailable'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    commodity = models.ForeignKey(
        Commodity,
        on_delete=models.PROTECT,
        related_name='observations'
    )

    market = models.ForeignKey(
        Market,
        on_delete=models.PROTECT,
        related_name='observations'
    )

    unit = models.ForeignKey(
        Unit,
        on_delete=models.PROTECT,
        related_name='observations'
    )

    submitted_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='price_observations'
    )

    price = models.DecimalField(max_digits=12, decimal_places=2)
    quantity = models.DecimalField(max_digits=10, decimal_places=3, default=1)

    availability = models.CharField(
        max_length=20,
        choices=AVAILABILITY_CHOICES,
        default='available'
    )

    observed_at = models.DateTimeField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    verification_status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.commodity.name} - {self.market.name}"

    class Meta:
        ordering = ['-observed_at']


class Alert(models.Model):

    ALERT_TYPES = [
        ('price_increase', 'Price Increase'),
        ('price_decrease', 'Price Decrease'),
        ('low_availability', 'Low Availability'),
        ('market_pressure', 'Market Pressure'),
    ]

    commodity = models.ForeignKey(
        Commodity,
        on_delete=models.PROTECT,
        related_name='alerts'
    )

    market = models.ForeignKey(
        Market,
        on_delete=models.PROTECT,
        related_name='alerts'
    )

    alert_type = models.CharField(
        max_length=30,
        choices=ALERT_TYPES
    )

    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.get_alert_type_display()} - {self.commodity.name}"

    class Meta:
        ordering = ['-created_at']

class UserProfile(models.Model):

    ROLE_CHOICES = [
        ('collector', 'Data Collector'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='collector'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"
