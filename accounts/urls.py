from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [

    # Registration
    path('register/', views.register, name='register'),

    # Login
    path('login/', views.user_login, name='login'),

    # Logout
    path('logout/', views.user_logout, name='logout'),

    # User Profile
    path('profile/', views.profile, name='profile'),

    # Edit Profile
    path('edit-profile/', views.edit_profile, name='edit_profile'),

    # Change Password
    path('change-password/', views.change_password, name='change_password'),

    # Forgot Password
    path(
        'password-reset/',
        auth_views.PasswordResetView.as_view(
            template_name='password_reset.html'
        ),
        name='password_reset'
    ),

    # Password Reset Done
    path(
        'password-reset/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='password_reset_done.html'
        ),
        name='password_reset_done'
    ),

    # Password Reset Confirm
    path(
        'reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='password_reset_confirm.html'
        ),
        name='password_reset_confirm'
    ),

    # Password Reset Complete
    path(
        'reset/complete/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='password_reset_complete.html'
        ),
        name='password_reset_complete'
    ),

]