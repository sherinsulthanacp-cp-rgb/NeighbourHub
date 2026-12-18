
from django.contrib import admin
from django.urls import path, include
from core import views

urlpatterns = [

    # Django Admin
    path('admin/', admin.site.urls),

    # Home
    path('', views.home, name='home'),

    # Admin Dashboard
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),

    # User Management
    path('admin-dashboard/users/', views.user_management, name='user_management'),

    # Edit User
    path('admin-dashboard/users/<int:user_id>/edit/', views.edit_user, name='edit_user'),

    # Delete User
    path('admin-dashboard/users/<int:user_id>/delete/', views.delete_user, name='delete_user'),

    # Provider Management
    path('admin-dashboard/providers/', views.provider_management, name='provider_management'),

    # Edit Provider
    path('admin-dashboard/providers/<int:user_id>/edit/', views.edit_provider, name='edit_provider'),

    # Services
    path('services/', views.services, name='services'),

    # Service Details
    path('services/<slug:service_slug>/', views.service_detail, name='service_detail'),

    # Accounts
    path('accounts/', include('accounts.urls')),

    # Provider Add Service
    path('provider-dashboard/add-service/', views.add_provider_service, name='add_provider_service'),

    # Provider Dashboard
    path('provider-dashboard/', views.provider_dashboard, name='provider_dashboard'),

    # User Service Request
    path('service-request/<int:provider_id>/', views.service_request, name='service_request'),

    # Provider Received Requests
    path('provider-dashboard/requests/', views.provider_received_requests, name='provider_received_requests'),

    # Provider Accept / Reject Request
    path('provider-dashboard/request/<int:request_id>/<str:action>/', views.update_service_request, name='update_service_request'),

    # User My Service Requests
    path('my-service-requests/', views.my_service_requests, name='my_service_requests'),

    # Community
    path('community/', views.community, name='community'),

    # Community Edit
    path('community/edit/<int:post_id>/', views.edit_community_post, name='edit_community_post'),

    # Community Delete
    path('community/delete/<int:post_id>/', views.delete_community_post, name='delete_community_post'),

    # Help & Assistance
    path('help-assistance/', views.help_assistance, name='help_assistance'),

    # My Help Requests
    path('my-help-requests/', views.my_help_requests, name='my_help_requests'),

    # Cancel Help Request
    path('cancel-help-request/<int:request_id>/', views.cancel_help_request, name='cancel_help_request'),

    # Admin Help Request Management
    path('admin-help-requests/', views.admin_help_request_management, name='admin_help_request_management'),

    # Admin Update Help Request
    path('update-help-request/<int:request_id>/<str:action>/', views.update_help_request, name='update_help_request'),

    # Admin Community Management
    path('admin-dashboard/community/', views.admin_community_management, name='admin_community_management'),

    # Admin Service Request Management
    path('admin-dashboard/service-requests/', views.admin_service_request_management, name='admin_service_request_management'),

    # Admin Complaint Management
    path('admin-complaints/', views.admin_complaint_management, name='admin_complaint_management'),


path(
    'update-complaint/<int:complaint_id>/',
    views.update_complaint,
    name='update_complaint'
),

    path(
    'submit-complaint/',
    views.submit_complaint,
    name='submit_complaint'
),

path(
    'my-complaints/',
    views.my_complaints,
    name='my_complaints'
),

# Notifications
path(
    'notifications/',
    views.my_notifications,
    name='my_notifications'
),

# Mark Notification as Read
path(
    'notifications/mark-read/<int:notification_id>/',
    views.mark_notification_read,
    name='mark_notification_read'
),

# About Page
path('about/', views.about, name='about'),
]
