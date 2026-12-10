from django.contrib import admin
from django.urls import path, include
from core import views

urlpatterns = [

    # Django Admin
    path('admin/', admin.site.urls),

    # Home
    path('', views.home, name='home'),

    # Admin Dashboard
    path(
        'admin-dashboard/',
        views.admin_dashboard,
        name='admin_dashboard'
    ),

    # User Management
    path(
        'admin-dashboard/users/',
        views.user_management,
        name='user_management'
    ),

    # Edit User
    path(
        'admin-dashboard/users/<int:user_id>/edit/',
        views.edit_user,
        name='edit_user'
    ),

    # Delete User
    path(
        'admin-dashboard/users/<int:user_id>/delete/',
        views.delete_user,
        name='delete_user'
    ),

    # Services
    path(
        'services/',
        views.services,
        name='services'
    ),

    # Service Details
    path(
        'services/<slug:service_slug>/',
        views.service_detail,
        name='service_detail'
    ),

    # Accounts
    path(
        'accounts/',
        include('accounts.urls')
    ),

]