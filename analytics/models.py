
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

from core.models import Commodity, Market, Unit


class PriceThresholdAlert(models.Model):

    ABOVE = 'above'
    BELOW = 'below'

    CONDITION_CHOICES = [
        (ABOVE, 'Price rises above'),
        (BELOW, 'Price falls below'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='price_threshold_alerts'
    )

    commodity = models.ForeignKey(
        Commodity,
        on_delete=models.CASCADE
    )

    market = models.ForeignKey(
        Market,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    unit = models.ForeignKey(
        Unit,
        on_delete=models.PROTECT
    )

    condition = models.CharField(
        max_length=10,
        choices=CONDITION_CHOICES
    )

    threshold_price = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(
        default=timezone.now
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return (
            f"{self.commodity.name} "
            f"{self.condition} {self.threshold_price}"
        )


class PriceNotification(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='price_notifications'
        
    )

    alert = models.ForeignKey(
        PriceThresholdAlert,
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    observation = models.ForeignKey(
        'core.PriceObservation',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    message = models.TextField()

    observed_price = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(
        default=timezone.now
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Notification for {self.user.username}"

