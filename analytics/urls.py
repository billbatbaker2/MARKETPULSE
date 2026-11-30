
from django.urls import path
from . import views

urlpatterns = [
    path(
        '',
        views.analytics_dashboard,
        name='analytics_dashboard'
    ),

    path(
        'alerts/create/',
        views.create_price_alert,
        name='create_price_alert'
    ),

    path(
        'alerts/',
        views.my_price_alerts,
        name='my_price_alerts'
    ),

    path(
        'notifications/<int:notification_id>/read/',
        views.mark_notification_read,
        name='mark_notification_read'
    ),
    path(
    'export/csv/',
     views.export_csv, 
     name='export_csv'
     ),

path(
    'export/pdf/',
     views.export_pdf,
      name='export_pdf'
      ),
]
