
from django.shortcuts import render
from django.core.serializers.json import DjangoJSONEncoder
import json

from core.models import Commodity, Market
from .services.price_analysis import generate_market_report
from .services.price_analysis import get_approved_price_data
from .services.advanced_analysis import generate_advanced_report
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required

from .forms import PriceThresholdAlertForm
from .models import PriceThresholdAlert, PriceNotification
from analytics.services.alert_engine import evaluate_price_alerts
from django.contrib.auth.decorators import login_required

from .services.report_generator import (
    generate_csv_report,
    generate_pdf_report
)
def analytics_dashboard(request):

    commodity_id = request.GET.get('commodity')
    market_id = request.GET.get('market')

    report = generate_market_report(
        commodity_id=commodity_id or None,
        market_id=market_id or None
    )

    advanced_report = None

    # Advanced analysis is calculated only after a commodity is selected.
    if commodity_id:
        price_df = get_approved_price_data(
            commodity_id=commodity_id,
            market_id=market_id or None
        )

        advanced_report = generate_advanced_report(price_df)

    context = {
        'report': report,
        'commodities': Commodity.objects.filter(is_active=True),
        'markets': Market.objects.filter(is_active=True),
        'selected_commodity': commodity_id,
        'selected_market': market_id,

        'chart_data': json.dumps({
            'trends': report['price_trends'],
            'markets': report['market_comparison'],
            'availability': report['availability'],
            'anomalies': report['anomalies'],
            'advanced_report': advanced_report,
        }, cls=DjangoJSONEncoder),
    }

    return render(
        request,
        'analytics/dashboard.html',
        context
    )


@login_required
def create_price_alert(request):

    if request.method == 'POST':

        form = PriceThresholdAlertForm(request.POST)

        if form.is_valid():

            alert = form.save(commit=False)
            alert.user = request.user
            alert.save()

            messages.success(
                request,
                'Your price alert has been created.'
            )

            return redirect('my_price_alerts')

    else:
        form = PriceThresholdAlertForm()

    return render(
        request,
        'analytics/create_alert.html',
        {'form': form}
    )


@login_required
def my_price_alerts(request):

    alerts = PriceThresholdAlert.objects.filter(
        user=request.user
    ).select_related(
        'commodity', 'market', 'unit'
    )

    notifications = PriceNotification.objects.filter(
        user=request.user
    )

    return render(
        request,
        'analytics/my_alerts.html',
        {
            'alerts': alerts,
            'notifications': notifications,
        }
    )


@login_required
def mark_notification_read(request, notification_id):

    if request.method == 'POST':

        notification = PriceNotification.objects.filter(
            id=notification_id,
            user=request.user
        ).first()

        if notification:
            notification.is_read = True
            notification.save(update_fields=['is_read'])

    return redirect('my_price_alerts')

@staff_member_required
def approve_observation(request, observation_id):

    if request.method == 'POST':

        from core.models import Observation

        observation = Observation.objects.filter(
            id=observation_id
        ).first()

        if observation:
            observation.verification_status = 'approved'
            observation.save()

            evaluate_price_alerts(observation.id)

            messages.success(
                request,
                'Observation approved successfully.'
            )

        else:
            messages.error(
                request,
                'Observation not found.'
            )

    return redirect('my_price_alerts')


@login_required
def export_csv(request):

    commodity_id = request.GET.get('commodity')
    market_id = request.GET.get('market')

    return generate_csv_report(
        commodity_id=commodity_id or None,
        market_id=market_id or None
    )


@login_required
def export_pdf(request):

    commodity_id = request.GET.get('commodity')
    market_id = request.GET.get('market')

    report = generate_market_report(
        commodity_id=commodity_id or None,
        market_id=market_id or None
    )

    return generate_pdf_report(report)