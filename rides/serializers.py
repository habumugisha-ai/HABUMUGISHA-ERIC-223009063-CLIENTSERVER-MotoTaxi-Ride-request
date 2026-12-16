from rest_framework import serializers
from .models import Ride, Payment


class RideSerializer(serializers.ModelSerializer):
    rider_username = serializers.CharField(
        source='rider.username',
        read_only=True
    )

    driver_username = serializers.CharField(
        source='driver.username',
        read_only=True
    )

    class Meta:
        model = Ride
        fields = [
            'id',
            'rider',
            'rider_username',
            'driver',
            'driver_username',
            'pickup_location',
            'destination',
            'status',
            'proposed_fare',
            'fare_status',
            'requested_at',
        ]

        read_only_fields = [
            'id',
            'rider',
            'driver',
            'status',
            'proposed_fare',
            'fare_status',
            'requested_at',
        ]


class PaymentSerializer(serializers.ModelSerializer):
    rider_username = serializers.CharField(
        source='rider.username',
        read_only=True
    )

    class Meta:
        model = Payment
        fields = [
            'id',
            'ride',
            'rider',
            'rider_username',
            'amount',
            'payment_method',
            'payment_status',
            'transaction_reference',
            'created_at',
            'paid_at',
        ]

        read_only_fields = [
            'id',
            'rider',
            'amount',
            'payment_status',
            'created_at',
            'paid_at',
        ]