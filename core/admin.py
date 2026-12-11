
from django.contrib import admin
from .models import ProviderService, ServiceRequest


@admin.register(ProviderService)
class ProviderServiceAdmin(admin.ModelAdmin):

    list_display = (
        'provider',
        'service_category',
        'phone_number',
        'location',
        'is_available',
        'created_at',
    )

    list_filter = (
        'service_category',
        'is_available',
    )

    search_fields = (
        'provider__username',
        'phone_number',
        'location',
    )


@admin.register(ServiceRequest)
class ServiceRequestAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'provider_service',
        'status',
        'created_at',
    )

    list_filter = (
        'status',
        'created_at',
    )

    search_fields = (
        'user__username',
        'provider_service__provider__username',
    )
