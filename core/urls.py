
from django.urls import path
from django.contrib.auth import views as auth_views

from . import views

urlpatterns = [
    path(
        'register/',
        views.register_view,
        name='register'
    ),

    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='core/login.html'
        ),
        name='login'
    ),

    path(
        'logout/',
        views.logout_view,
        name='logout'
    ),

    path(
        'dashboard/',
        views.dashboard_view,
        name='dashboard'
    ),

    path(
        'submit-price/',
        views.submit_price_view,
        name='submit_price'
    ),

    path(
        'my-submissions/',
        views.my_submissions_view,
        name='my_submissions'
    ),
]
