
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    USER_TYPE_CHOICES = [
        ('RIDER', 'Rider'),
        ('DRIVER', 'Driver'),
    ]

    # Supabase account ID. Null for existing accounts
    # that have not yet been connected to Supabase.
    supabase_uid = models.CharField(
        max_length=255,
        unique=True,
        null=True,
        blank=True
    )

    user_type = models.CharField(
        max_length=10,
        choices=USER_TYPE_CHOICES
    )

    phone_number = models.CharField(
        max_length=15,
        unique=True
    )

    profile_picture = models.ImageField(
        upload_to='profile_pictures/',
        blank=True,
        null=True
    )

    # Driver availability
    is_available = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.username} - {self.user_type}"
