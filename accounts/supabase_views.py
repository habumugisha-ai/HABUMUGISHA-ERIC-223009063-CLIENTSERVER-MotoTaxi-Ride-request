
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction

from rest_framework import serializers, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .authentication import SupabaseProfileAuthentication


User = get_user_model()


class SupabaseProfileInputSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    first_name = serializers.CharField(
        max_length=150,
        required=False,
        allow_blank=True
    )
    last_name = serializers.CharField(
        max_length=150,
        required=False,
        allow_blank=True
    )
    phone_number = serializers.CharField(max_length=15)


def profile_response(user):
    return {
        'message': 'Profile retrieved successfully.',
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'phone_number': user.phone_number,
            'user_type': user.user_type,
            'is_available': user.is_available,
        }
    }


class SupabaseProfileAPIView(APIView):
    """
    Creates a Django RIDER profile for a verified Supabase user.
    """

    authentication_classes = [SupabaseProfileAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):

        identity = request.user

        # Check whether this Supabase account is already linked.
        existing_user = User.objects.filter(
            supabase_uid=identity.supabase_uid
        ).first()

        if existing_user:
            if not existing_user.is_active:
                return Response(
                    {'error': 'This account is inactive.'},
                    status=status.HTTP_403_FORBIDDEN
                )

            return Response(
                profile_response(existing_user),
                status=status.HTTP_200_OK
            )

        serializer = SupabaseProfileInputSerializer(
            data=request.data
        )

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        username = serializer.validated_data['username']
        phone_number = serializer.validated_data['phone_number']

        first_name = serializer.validated_data.get(
            'first_name', ''
        )

        last_name = serializer.validated_data.get(
            'last_name', ''
        )

        # Do not automatically link an existing account by email.
        if User.objects.filter(username=username).exists():
            return Response(
                {'error': 'This username is already in use.'},
                status=status.HTTP_409_CONFLICT
            )

        if User.objects.filter(phone_number=phone_number).exists():
            return Response(
                {'error': 'This phone number is already registered.'},
                status=status.HTTP_409_CONFLICT
            )

        try:
            with transaction.atomic():

                user = User(
                    username=username,
                    email=identity.email or '',
                    first_name=first_name,
                    last_name=last_name,
                    phone_number=phone_number,
                    user_type='RIDER',
                    supabase_uid=identity.supabase_uid,
                    is_available=False,
                )

                user.set_unusable_password()
                user.save()

        except IntegrityError:
            # Handle possible duplicate records created concurrently.
            existing_user = User.objects.filter(
                supabase_uid=identity.supabase_uid
            ).first()

            if existing_user:
                return Response(
                    profile_response(existing_user),
                    status=status.HTTP_200_OK
                )

            return Response(
                {
                    'error': (
                        'The username or phone number is already '
                        'registered. Please use different details.'
                    )
                },
                status=status.HTTP_409_CONFLICT
            )

        return Response(
            {
                'message': 'Django profile created successfully.',
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'phone_number': user.phone_number,
                    'user_type': user.user_type,
                    'is_available': user.is_available,
                }
            },
            status=status.HTTP_201_CREATED
        )


class SupabaseMeAPIView(APIView):
    """
    Returns the profile of the currently authenticated user.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(
            profile_response(request.user),
            status=status.HTTP_200_OK
        )
