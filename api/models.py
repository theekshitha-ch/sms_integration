from django.db import models
from django.contrib.auth.models import User

class SMSMessage(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="messages", null=True)
    recipient = models.CharField(max_length=20)
    message_body = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    message_sid = models.CharField(max_length=50, null=True, blank=True)
    status = models.CharField(max_length=20, default="Sent")

    def __str__(self):
        return f"To {self.recipient} - {self.status}"

class OTPVerification(models.Model):
    phone = models.CharField(max_length=20)
    otp_code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)