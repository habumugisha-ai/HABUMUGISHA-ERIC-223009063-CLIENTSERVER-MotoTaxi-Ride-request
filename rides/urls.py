
from django.urls import path
from . import views

urlpatterns = [
    path('request/', views.request_ride, name='request_ride'),

    path(
        'driver-requests/',
        views.driver_ride_requests,
        name='driver_ride_requests'
    ),

    path(
        'my-rides/',
        views.driver_my_rides,
        name='driver_my_rides'
    ),

    path(
        'accept/<int:ride_id>/',
        views.accept_ride,
        name='accept_ride'
    ),

    path(
        'reject/<int:ride_id>/',
        views.reject_ride,
        name='reject_ride'
    ),

    path(
        'propose-fare/<int:ride_id>/',
        views.propose_fare,
        name='propose_fare'
    ),

    path(
        'notification/read/<int:notification_id>/',
        views.mark_notification_read,
        name='mark_notification_read'
    ),

    path(
        'accept-fare/<int:ride_id>/',
        views.accept_fare,
        name='accept_fare'
    ),

    path(
        'decline-fare/<int:ride_id>/',
        views.decline_fare,
        name='decline_fare'
    ),

    path(
        'payment/<int:ride_id>/',
        views.make_payment,
        name='make_payment'
    ),

    path(
        'start/<int:ride_id>/',
        views.start_ride,
        name='start_ride'
    ),

    path(
        'complete/<int:ride_id>/',
        views.complete_ride,
        name='complete_ride'
    ),

    path(
        'confirm-payment/<int:ride_id>/',
        views.confirm_payment,
        name='confirm_payment'
    ),
]
