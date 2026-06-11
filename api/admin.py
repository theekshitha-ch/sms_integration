from django.contrib import admin
from django.utils.html import format_html
from .models import SMSMessage, OTPVerification

@admin.register(SMSMessage)
class SMSMessageAdmin(admin.ModelAdmin):
    list_display = ('user', 'recipient', 'colored_status', 'timestamp', 'message_summary')
    list_filter = ('status', 'timestamp')
    search_fields = ('recipient', 'message_body')

    def message_summary(self, obj):
        return obj.message_body[:30] + "..." if len(obj.message_body) > 30 else obj.message_body

    def colored_status(self, obj):
        colors = {'Delivered': 'green', 'Sent': 'blue', 'Failed': 'red', 'Processing': 'orange'}
        color = colors.get(obj.status, 'black')
        return format_html('<b style="color: {};">{}</b>', color, obj.status)

admin.site.register(OTPVerification)
