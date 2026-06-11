from django.urls import path
from . import views

urlpatterns = [
    path('signup/otp/', views.signup_request_otp),
    path('signup/verify/', views.signup_verify_and_create),
    path('login/', views.user_login),
    path('send/', views.send_sms_api),
    path('status/', views.sms_status_callback), # Ensure this matches the view name
    path('history/', views.message_history),
]