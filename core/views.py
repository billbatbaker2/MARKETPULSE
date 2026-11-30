
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegistrationForm, PriceObservationForm
from .models import PriceObservation

def register_view(request):

    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            messages.success(
                request,
                'Your MARKETPULSE account was created successfully.'
            )

            return redirect('dashboard')

    else:
        form = RegistrationForm()

    return render(
        request,
        'core/register.html',
        {'form': form}
    )


@login_required
def dashboard_view(request):

    if request.user.is_superuser or request.user.is_staff:
        role = 'Administrator'
    else:
        role = 'Data Collector'

    return render(
        request,
        'core/dashboard.html',
        {'role': role}
    )


@login_required
def logout_view(request):

    if request.method == 'POST':
        logout(request)
        messages.success(request, 'You have logged out successfully.')
        return redirect('login')

    return redirect('dashboard')
@login_required
def submit_price_view(request):

    if request.method == 'POST':
        form = PriceObservationForm(request.POST)

        if form.is_valid():
            observation = form.save(commit=False)

            # Associate the submission with the logged-in user
            observation.submitted_by = request.user

            # New observations must always await verification
            observation.verification_status = 'pending'

            observation.save()

            messages.success(
                request,
                'Your price observation was submitted successfully '
                'and is awaiting verification.'
            )

            return redirect('my_submissions')

    else:
        form = PriceObservationForm()

    return render(
        request,
        'core/submit_price.html',
        {'form': form}
    )
    
@login_required

def my_submissions_view(request):

    observations = PriceObservation.objects.filter(
        submitted_by=request.user
    ).select_related(
        'commodity',
        'market',
        'unit'
    ).order_by('-submitted_at')

    return render(
        request,
        'core/submit_price.html',
        {'observations': observations}
    )
    