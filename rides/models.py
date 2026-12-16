
from django.conf import settings
from django.db import models


class Ride(models.Model):

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]

    FARE_STATUS_CHOICES = [
        ('NOT_PROPOSED', 'Not Proposed'),
        ('WAITING', 'Waiting for Rider'),
        ('ACCEPTED', 'Fare Accepted'),
        ('DECLINED', 'Fare Declined'),
    ]

    rider = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='ride_requests'
    )

    driver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_rides'
    )

    pickup_location = models.CharField(max_length=255)

    destination = models.CharField(max_length=255)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING'
    )

    # Proposed ride fare in Rwandan francs
    proposed_fare = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        null=True,
        blank=True
    )

    # Rider's decision about the proposed fare
    fare_status = models.CharField(
        max_length=20,
        choices=FARE_STATUS_CHOICES,
        default='NOT_PROPOSED'
    )

    # Date and time when the driver proposes the fare
    fare_proposed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    requested_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Ride from {self.pickup_location} to {self.destination}"


class DriverNotification(models.Model):

    driver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='driver_notifications'
    )

    ride = models.ForeignKey(
        Ride,
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    message = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"Notification for {self.driver.username}"


# NEW PAYMENT MODEL
class Payment(models.Model):

    PAYMENT_METHOD_CHOICES = [
        ('CASH', 'Cash'),
        ('MOBILE_MONEY', 'Mobile Money'),
        ('CARD', 'Card'),
    ]

    PAYMENT_STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
    ]

    ride = models.OneToOneField(
        Ride,
        on_delete=models.CASCADE,
        related_name='payment'
    )

    rider = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='payments'
    )

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=0
    )

    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHOD_CHOICES
    )

    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default='PENDING'
    )

    transaction_reference = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    paid_at = models.DateTimeField(
        blank=True,
        null=True
    )

    def __str__(self):
        return (
            f"Payment for Ride {self.ride.id} - "
            f"{self.payment_status}"
        )
