
from django.db import transaction

from core.models import PriceObservation

from analytics.models import (
    PriceThresholdAlert,
    PriceNotification
)


@transaction.atomic
def evaluate_price_alerts(observation_id):

    observation = (
        PriceObservation.objects
        .select_related('commodity', 'market', 'unit')
        .get(pk=observation_id)
    )

    # Only approved observations can trigger alerts.
    if observation.verification_status != 'approved':
        return []

    alerts = PriceThresholdAlert.objects.filter(
        is_active=True,
        commodity=observation.commodity,
        unit=observation.unit
    ).select_related('user', 'commodity', 'market')

    if observation.market_id:
        alerts = alerts.filter(
            models_market_filter(observation.market_id)
        )

    notifications = []

    for alert in alerts:

        # A market-specific alert must match the observation.
        if alert.market_id and alert.market_id != observation.market_id:
            continue

        price = observation.price
        threshold = alert.threshold_price

        triggered = False

        if alert.condition == 'above':
            triggered = price > threshold

        elif alert.condition == 'below':
            triggered = price < threshold

        if not triggered:
            continue

        message = (
            f"{alert.commodity.name} at "
            f"{observation.market.name} has reached "
            f"{price} XAF, crossing your "
            f"{alert.condition} threshold of {threshold} XAF."
        )

        notification, created = PriceNotification.objects.get_or_create(
            alert=alert,
            observation=observation,
            defaults={
                'user': alert.user,
                'message': message,
                'observed_price': price,
            }
        )

        if created:
            notifications.append(notification)

    return notifications


def models_market_filter(market_id):
    """
    Retain both market-specific and all-market alerts.
    """
    from django.db.models import Q

    return Q(market_id=market_id) | Q(market__isnull=True)
