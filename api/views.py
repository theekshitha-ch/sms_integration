import random
from datetime import timedelta
from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse
from twilio.rest import Client
from .models import SMSMessage, OTPVerification

@api_view(['POST'])
def signup_request_otp(request):
    phone = request.data.get('username')
    # Rate Limit: 3 OTPs per hour
    one_hour_ago = timezone.now() - timedelta(hours=1)
    if OTPVerification.objects.filter(phone=phone, created_at__gte=one_hour_ago).count() >= 3:
        return Response({"error": "Too many attempts. Try again in an hour."}, status=429)

    if User.objects.filter(username=phone).exists():
        return Response({"error": "Phone already registered."}, status=400)

    otp = str(random.randint(100000, 999999))
    OTPVerification.objects.create(phone=phone, otp_code=otp)
    print(f"\n[SERVER] OTP FOR {phone}: {otp}\n")
    return Response({"success": "OTP Sent"}, status=200)

@api_view(['POST'])
def signup_verify_and_create(request):
    phone, password, otp = request.data.get('username'), request.data.get('password'), request.data.get('otp')
    record = OTPVerification.objects.filter(phone=phone, otp_code=otp, is_verified=False).last()
    if record:
        record.is_verified = True
        record.save()
        User.objects.create_user(username=phone, password=password)
        return Response({"success": "Created"}, status=201)
    return Response({"error": "Invalid OTP"}, status=400)

@api_view(['POST'])
def user_login(request):
    u, p = request.data.get('username'), request.data.get('password')
    user = authenticate(username=u, password=p)
    if user: return Response({"user_id": user.id, "username": user.username}, status=200)
    return Response({"error": "Failed Login"}, status=400)

@api_view(['POST'])
def send_sms_api(request):
    user_id, phone, msg = request.data.get('user_id'), request.data.get('phone'), request.data.get('message')
    # Rate Limit: 5 Messages per hour
    one_hour_ago = timezone.now() - timedelta(hours=1)
    if SMSMessage.objects.filter(user_id=user_id, timestamp__gte=one_hour_ago).count() >= 5:
        return Response({"error": "Limit Reached: Max 5 SMS per hour."}, status=429)

    user = User.objects.get(id=user_id)
    db_msg = SMSMessage.objects.create(user=user, recipient=phone, message_body=msg)
    
    try:
        if "YOUR_ACCOUNT_SID" not in settings.TWILIO_ACCOUNT_SID:
            client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
            sent = client.messages.create(
                body=msg, from_=settings.TWILIO_PHONE_NUMBER, to=phone,
                status_callback='http://your-ngrok-url.io/api/status/' 
            )
            db_msg.message_sid = sent.sid
            db_msg.status = "Sent"
            db_msg.save()
        return Response({"success": "Sent"}, status=200)
    except: return Response({"success": "Logged"}, status=200)

@csrf_exempt
@api_view(['POST'])
def sms_status_callback(request):
    """ This is the function that was missing causing your error """
    sid = request.data.get('MessageSid')
    status = request.data.get('MessageStatus')
    msg = SMSMessage.objects.filter(message_sid=sid).first()
    if msg:
        msg.status = status.capitalize()
        msg.save()
    return HttpResponse(status=200)

@api_view(['GET'])
def message_history(request):
    user_id = request.GET.get('user_id')
    msgs = SMSMessage.objects.filter(user_id=user_id).order_by('-timestamp')
    data = [{"recipient": m.recipient, "body": m.message_body, "status": m.status, "time": m.timestamp.strftime("%H:%M")} for m in msgs]
    return Response(data)