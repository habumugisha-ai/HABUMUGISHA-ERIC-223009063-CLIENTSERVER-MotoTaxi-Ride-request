
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST

from .forms import RegisterForm, ProfileUpdateForm
from rides.models import Ride, DriverNotification


# HOMEPAGE
def home(request):
    return render(request, 'accounts/home.html')


# USER REGISTRATION
def register(request):

    if request.method == 'POST':

        form = RegisterForm(request.POST)

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Your account has been created successfully. Please log in.'
            )

            return redirect('login')

    else:
        form = RegisterForm()

    return render(
        request,
        'accounts/register.html',
        {'form': form}
    )


# USER LOGIN
def user_login(request):

    if request.method == 'POST':

        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():

            user = form.get_user()

            login(request, user)

            if user.user_type == 'RIDER':
                return redirect('rider_dashboard')

            elif user.user_type == 'DRIVER':
                return redirect('driver_dashboard')

    else:
        form = AuthenticationForm()

    return render(
        request,
        'accounts/login.html',
        {'form': form}
    )


# RIDER DASHBOARD
@login_required
def rider_dashboard(request):

    if request.user.user_type != 'RIDER':
        return redirect('login')

    rider_rides = Ride.objects.filter(
        rider=request.user
    ).select_related(
        'driver'
    ).order_by('-requested_at')

    return render(
        request,
        'accounts/rider_dashboard.html',
        {
            'rider_rides': rider_rides
        }
    )


# DRIVER DASHBOARD WITH NOTIFICATIONS
@login_required
def driver_dashboard(request):

    if request.user.user_type != 'DRIVER':
        return redirect('login')

    pending_count = Ride.objects.filter(
        status='PENDING'
    ).count()

    driver_notifications = DriverNotification.objects.filter(
        driver=request.user
    ).select_related(
        'ride',
        'ride__rider'
    ).order_by('-created_at')

    unread_count = driver_notifications.filter(
        is_read=False
    ).count()

    total_notifications = driver_notifications.count()

    return render(
        request,
        'accounts/driver_dashboard.html',
        {
            'pending_count': pending_count,
            'driver_notifications': driver_notifications,
            'unread_count': unread_count,
            'total_notifications': total_notifications,
        }
    )


# DRIVER AVAILABILITY: ONLINE / OFFLINE
@login_required
@require_POST
def toggle_driver_availability(request):

    if request.user.user_type != 'DRIVER':
        return redirect('login')

    request.user.is_available = not request.user.is_available

    request.user.save(update_fields=['is_available'])

    if request.user.is_available:
        messages.success(
            request,
            'You are now ONLINE and available for ride requests.'
        )
    else:
        messages.warning(
            request,
            'You are now OFFLINE and unavailable for new ride requests.'
        )

    return redirect('driver_dashboard')


# DRIVER PROFILE
@login_required
def driver_profile(request):

    if request.user.user_type != 'DRIVER':
        return redirect('login')

    if request.method == 'POST':

        form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=request.user
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Your profile has been updated successfully!'
            )

            return redirect('driver_profile')

    else:

        form = ProfileUpdateForm(
            instance=request.user
        )

    return render(
        request,
        'accounts/profile.html',
        {
            'form': form
        }
    )


# USER LOGOUT
@login_required
def user_logout(request):

    logout(request)

    return redirect('home')
