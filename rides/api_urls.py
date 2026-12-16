
from django.urls import path

from .api_views import (
    RideListCreateAPIView,
    RideDetailAPIView,
    PaymentListCreateAPIView,
    RideAnalyticsAPIView,
    RideAcceptAPIView,
)

urlpatterns = [
    # List rides and create a new ride
    path(
        'rides/',
        RideListCreateAPIView.as_view(),
        name='api_rides'
    ),

    # Retrieve, update, or delete a ride
    path(
        'rides/<int:ride_id>/',
        RideDetailAPIView.as_view(),
        name='api_ride_detail'
    ),

    # Accept an available ride (drivers only)
    path(
        'rides/<int:ride_id>/accept/',
        RideAcceptAPIView.as_view(),
        name='api_accept_ride'
    ),

    # List payments and create a payment
    path(
        'payments/',
        PaymentListCreateAPIView.as_view(),
        name='api_payments'
    ),

    # Rides per hour analytics
    path(
        'analytics/rides-per-hour/',
        RideAnalyticsAPIView.as_view(),
        name='api_rides_per_hour'
    ),
]
