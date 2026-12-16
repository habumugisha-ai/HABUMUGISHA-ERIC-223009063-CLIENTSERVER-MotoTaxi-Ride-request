
import requests

from django.conf import settings
from django.contrib.auth import get_user_model

from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed


User = get_user_model()


class SupabaseIdentity:
    """
    Represents a verified Supabase user who does not
    yet have a Django profile.
    """

    def __init__(self, supabase_uid, email):
        self.supabase_uid = supabase_uid
        self.email = email
        self.is_authenticated = True
        self.is_anonymous = False


def verify_supabase_token(access_token):
    """
    Verify the access token using Supabase Auth.
    """

    supabase_url = getattr(settings, 'SUPABASE_URL', '')
    publishable_key = getattr(
        settings,
        'SUPABASE_PUBLISHABLE_KEY',
        ''
    )

    if not supabase_url or not publishable_key:
        raise AuthenticationFailed(
            'Supabase authentication is not configured.'
        )

    try:
        response = requests.get(
            f'{supabase_url}/auth/v1/user',
            headers={
                'apikey': publishable_key,
                'Authorization': f'Bearer {access_token}',
            },
            timeout=10
        )

    except requests.RequestException:
        raise AuthenticationFailed(
            'Could not connect to Supabase.'
        )

    if response.status_code != 200:
        raise AuthenticationFailed(
            'Invalid or expired Supabase access token.'
        )

    try:
        supabase_user = response.json()
    except ValueError:
        raise AuthenticationFailed(
            'Invalid response from Supabase.'
        )

    supabase_uid = supabase_user.get('id')
    email = supabase_user.get('email')

    if not supabase_uid:
        raise AuthenticationFailed(
            'Supabase account information is incomplete.'
        )

    return supabase_uid, email


def get_bearer_token(request):
    authorization = request.headers.get('Authorization')

    if not authorization:
        return None

    parts = authorization.split()

    if len(parts) != 2 or parts[0].lower() != 'bearer':
        raise AuthenticationFailed(
            'Invalid authorization header. Use Bearer token.'
        )

    return parts[1]


class SupabaseTokenAuthentication(BaseAuthentication):
    """
    Authentication for Supabase users with an existing
    Django profile.
    """

    def authenticate(self, request):
        access_token = get_bearer_token(request)

        if not access_token:
            return None

        supabase_uid, email = verify_supabase_token(access_token)

        user = User.objects.filter(
            supabase_uid=supabase_uid
        ).first()

        if user is None:
            raise AuthenticationFailed(
                'Your Supabase account is not linked to a Django profile.'
            )

        if not user.is_active:
            raise AuthenticationFailed(
                'This account is inactive.'
            )

        return user, access_token

    def authenticate_header(self, request):
        return 'Bearer'


class SupabaseProfileAuthentication(BaseAuthentication):
    """
    Authentication for verified Supabase users who need
    to create their Django profile.
    """

    def authenticate(self, request):
        access_token = get_bearer_token(request)

        if not access_token:
            return None

        supabase_uid, email = verify_supabase_token(access_token)

        identity = SupabaseIdentity(
            supabase_uid=supabase_uid,
            email=email
        )

        return identity, access_token

    def authenticate_header(self, request):
        return 'Bearer'
