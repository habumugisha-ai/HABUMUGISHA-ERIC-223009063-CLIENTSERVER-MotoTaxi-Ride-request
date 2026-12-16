
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.utils import timezone

from .forms import RideRequestForm, FareProposalForm, PaymentForm
from .models import Ride, DriverNotification, Payment
from accounts.models import User


# ==========================================
# 1. RIDER REQUESTS A RIDE
# ==========================================
@login_required
def request_ride(request):

    if request.user.user_type != 'RIDER':
        return redirect('login')

    if request.method == 'POST':
        form = RideRequestForm(request.POST)

        if form.is_valid():
            ride = form.save(commit=False)
            ride.rider = request.user
            ride.save()

            drivers = User.objects.filter(user_type='DRIVER')

            for driver in drivers:
                notification_message = (
                    f"New Motorcycle Taxi Request! "
                    f"Pickup: {ride.pickup_location}. "
                    f"Destination: {ride.destination}. "
                    f"Please log in to respond."
                )

                DriverNotification.objects.create(
                    driver=driver,
                    ride=ride,
                    message=notification_message
                )

            messages.success(
                request,
                'Your ride request was submitted successfully!'
            )

            return redirect('rider_dashboard')

    else:
        form = RideRequestForm()

    return render(
        request,
        'rides/request_ride.html',
        {'form': form}
    )


# ==========================================
# 2. DRIVER VIEWS PENDING RIDE REQUESTS
# ==========================================
@login_required
def driver_ride_requests(request):

    if request.user.user_type != 'DRIVER':
        return redirect('login')

    rides = Ride.objects.filter(
        status='PENDING'
    ).order_by('-requested_at')

    return render(
        request,
        'rides/driver_requests.html',
        {'rides': rides}
    )


# ==========================================
# 3. DRIVER VIEWS ASSIGNED RIDES
# ==========================================
@login_required
def driver_my_rides(request):

    if request.user.user_type != 'DRIVER':
        return redirect('login')

    rides = Ride.objects.filter(
        driver=request.user,
        status__in=['ACCEPTED', 'IN_PROGRESS', 'COMPLETED']
    ).select_related(
        'rider',
        'payment'
    ).order_by('-requested_at')

    return render(
        request,
        'rides/driver_my_rides.html',
        {'rides': rides}
    )


# ==========================================
# 4. DRIVER ACCEPTS A RIDE
# ==========================================
@login_required
@require_POST
def accept_ride(request, ride_id):

    if request.user.user_type != 'DRIVER':
        return redirect('login')

    get_object_or_404(Ride, id=ride_id)

    updated = Ride.objects.filter(
        id=ride_id,
        status='PENDING',
        driver__isnull=True
    ).update(
        driver=request.user,
        status='ACCEPTED'
    )

    if updated == 1:
        messages.success(
            request,
            'You have successfully accepted this ride!'
        )
    else:
        messages.warning(
            request,
            'Sorry, this ride has already been accepted or is no longer available.'
        )

    return redirect('driver_ride_requests')


# ==========================================
# 5. DRIVER REJECTS A RIDE
# ==========================================
@login_required
@require_POST
def reject_ride(request, ride_id):

    if request.user.user_type != 'DRIVER':
        return redirect('login')

    get_object_or_404(Ride, id=ride_id)

    updated = Ride.objects.filter(
        id=ride_id,
        status='PENDING',
        driver__isnull=True
    ).update(status='REJECTED')

    if updated == 1:
        messages.success(request, 'Ride request rejected.')
    else:
        messages.warning(request, 'This ride is no longer available.')

    return redirect('driver_ride_requests')


# ==========================================
# 6. DRIVER PROPOSES A FARE
# ==========================================
@login_required
def propose_fare(request, ride_id):

    if request.user.user_type != 'DRIVER':
        return redirect('login')

    ride = get_object_or_404(Ride, id=ride_id)

    if request.method == 'POST':
        form = FareProposalForm(request.POST)

        if form.is_valid():

            fare = form.cleaned_data['proposed_fare']

            updated = Ride.objects.filter(
                id=ride_id,
                status='PENDING',
                driver__isnull=True
            ).update(
                driver=request.user,
                status='ACCEPTED',
                proposed_fare=fare,
                fare_status='WAITING',
                fare_proposed_at=timezone.now()
            )

            if updated == 1:
                messages.success(
                    request,
                    'Your fare proposal was sent to the rider.'
                )
            else:
                messages.warning(
                    request,
                    'This ride has already been accepted.'
                )

            return redirect('driver_ride_requests')

    else:
        form = FareProposalForm()

    return render(
        request,
        'rides/propose_fare.html',
        {'form': form, 'ride': ride}
    )


# ==========================================
# 7. DRIVER MARKS NOTIFICATION AS READ
# ==========================================
@login_required
@require_POST
def mark_notification_read(request, notification_id):

    if request.user.user_type != 'DRIVER':
        return redirect('login')

    notification = get_object_or_404(
        DriverNotification,
        id=notification_id,
        driver=request.user
    )

    notification.is_read = True
    notification.save(update_fields=['is_read'])

    return redirect('driver_ride_requests')


# ==========================================
# 8. RIDER ACCEPTS PROPOSED FARE
# ==========================================
@login_required
@require_POST
def accept_fare(request, ride_id):

    if request.user.user_type != 'RIDER':
        return redirect('login')

    get_object_or_404(
        Ride,
        id=ride_id,
        rider=request.user
    )

    updated = Ride.objects.filter(
        id=ride_id,
        rider=request.user,
        fare_status='WAITING'
    ).update(fare_status='ACCEPTED')

    if updated == 1:
        messages.success(request, 'You accepted the proposed fare.')
    else:
        messages.warning(request, 'The fare proposal is no longer available.')

    return redirect('rider_dashboard')


# ==========================================
# 9. RIDER DECLINES PROPOSED FARE
# ==========================================
@login_required
@require_POST
def decline_fare(request, ride_id):

    if request.user.user_type != 'RIDER':
        return redirect('login')

    get_object_or_404(
        Ride,
        id=ride_id,
        rider=request.user
    )

    updated = Ride.objects.filter(
        id=ride_id,
        rider=request.user,
        fare_status='WAITING'
    ).update(fare_status='DECLINED')

    if updated == 1:
        messages.warning(request, 'You declined the proposed fare.')
    else:
        messages.warning(request, 'The fare proposal is no longer available.')

    return redirect('rider_dashboard')


# ==========================================
# 10. RIDER MAKES PAYMENT
# ==========================================
@login_required
def make_payment(request, ride_id):

    if request.user.user_type != 'RIDER':
        return redirect('login')

    ride = get_object_or_404(
        Ride,
        id=ride_id,
        rider=request.user
    )

    if ride.fare_status != 'ACCEPTED':
        messages.warning(
            request,
            'Accept the proposed fare before making payment.'
        )
        return redirect('rider_dashboard')

    if ride.proposed_fare is None:
        messages.error(request, 'The ride does not have a valid fare.')
        return redirect('rider_dashboard')

    if Payment.objects.filter(ride=ride).exists():
        messages.warning(
            request,
            'A payment record already exists for this ride.'
        )
        return redirect('rider_dashboard')

    if request.method == 'POST':
        form = PaymentForm(request.POST)

        if form.is_valid():
            payment = form.save(commit=False)
            payment.ride = ride
            payment.rider = request.user
            payment.amount = ride.proposed_fare
            payment.save()

            messages.success(
                request,
                'Your payment record has been created.'
            )

            return redirect('rider_dashboard')

    else:
        form = PaymentForm()

    return render(
        request,
        'rides/payment.html',
        {'form': form, 'ride': ride}
    )


# ==========================================
# 11. DRIVER STARTS A RIDE
# ==========================================
@login_required
@require_POST
def start_ride(request, ride_id):

    if request.user.user_type != 'DRIVER':
        return redirect('login')

    get_object_or_404(
        Ride,
        id=ride_id,
        driver=request.user
    )

    updated = Ride.objects.filter(
        id=ride_id,
        driver=request.user,
        status='ACCEPTED'
    ).update(status='IN_PROGRESS')

    if updated == 1:
        messages.success(request, 'Ride started successfully.')
    else:
        messages.warning(request, 'This ride cannot be started.')

    return redirect('driver_my_rides')


# ==========================================
# 12. DRIVER COMPLETES A RIDE
# ==========================================
@login_required
@require_POST
def complete_ride(request, ride_id):

    if request.user.user_type != 'DRIVER':
        return redirect('login')

    get_object_or_404(
        Ride,
        id=ride_id,
        driver=request.user
    )

    updated = Ride.objects.filter(
        id=ride_id,
        driver=request.user,
        status='IN_PROGRESS'
    ).update(status='COMPLETED')

    if updated == 1:
        messages.success(request, 'Ride completed successfully.')
    else:
        messages.warning(request, 'This ride cannot be completed.')

    return redirect('driver_my_rides')


# ==========================================
# 13. DRIVER CONFIRMS PAYMENT
# ==========================================
@login_required
@require_POST
def confirm_payment(request, ride_id):

    if request.user.user_type != 'DRIVER':
        return redirect('login')

    ride = get_object_or_404(
        Ride,
        id=ride_id,
        driver=request.user
    )

    payment = get_object_or_404(
        Payment,
        ride=ride
    )

    updated = Payment.objects.filter(
        id=payment.id,
        payment_status='PENDING'
    ).update(
        payment_status='COMPLETED',
        paid_at=timezone.now()
    )

    if updated == 1:
        messages.success(
            request,
            'Payment confirmed successfully.'
        )
    else:
        messages.warning(
            request,
            'This payment has already been processed.'
        )

    return redirect('driver_my_rides')
