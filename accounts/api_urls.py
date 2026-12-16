
from django.urls import path

from .supabase_views import (
    SupabaseProfileAPIView,
    SupabaseMeAPIView,
)


urlpatterns = [
    path(
        'profile/',
        SupabaseProfileAPIView.as_view(),
        name='supabase_profile'
    ),

    path(
        'me/',
        SupabaseMeAPIView.as_view(),
        name='supabase_me'
    ),
]

from django.urls import path

from .supabase_views import (
    SupabaseProfileAPIView,
    SupabaseMeAPIView,
)


urlpatterns = [
    path(
        'profile/',
        SupabaseProfileAPIView.as_view(),
        name='supabase_profile'
    ),

    path(
        'me/',
        SupabaseMeAPIView.as_view(),
        name='supabase_me'
    ),
]
