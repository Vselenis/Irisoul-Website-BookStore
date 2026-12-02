import csv

from django.http import HttpResponse
from django.utils import timezone
from django.contrib import admin
from .models import ContactMessage,Subscriber
# Register your models here.
CSV_UNSAFE_START = ('=', '+', '-', '@')

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'phone', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('full_name', 'email', 'phone', 'message')
    date_hierarchy = 'created_at'
    fields = ('full_name', 'email', 'phone', 'message', 'created_at')
    readonly_fields = ('created_at',)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False



def csv_safe(value):
    return f"'{value}" if value.startswith(CSV_UNSAFE_START) else value

@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    list_display = ('email', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('email',)
    date_hierarchy = 'created_at'
    fields = ('email', 'is_active', 'created_at')
    readonly_fields = ('created_at',)
    actions = ('export_csv',)

    @admin.action(description='Export selected subscribers to CSV')
    def export_csv(self, request, queryset):
        response = HttpResponse(content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = 'attachment; filename="newsletter_subscribers.csv"'
        writer = csv.writer(response)
        writer.writerow(['Email', 'Active', 'Subscribed'])
        for subscriber in queryset.order_by('created_at'):
            writer.writerow([
                csv_safe(subscriber.email),
                'Yes' if subscriber.is_active else 'No',
                timezone.localtime(subscriber.created_at).strftime('%Y-%m-%d %H:%M'),
            ])
        return response
