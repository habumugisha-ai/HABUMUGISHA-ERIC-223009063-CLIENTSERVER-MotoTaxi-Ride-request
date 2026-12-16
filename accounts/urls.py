
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    path('register/', views.register, name='register'),

    path('login/', views.user_login, name='login'),

    path('logout/', views.user_logout, name='logout'),

    path('rider-dashboard/', views.rider_dashboard, name='rider_dashboard'),

    path('driver-dashboard/', views.driver_dashboard, name='driver_dashboard'),

    path('driver-profile/', views.driver_profile, name='driver_profile'),

    path(
        'toggle-availability/',
        views.toggle_driver_availability,
        name='toggle_driver_availability'
    ),
]
