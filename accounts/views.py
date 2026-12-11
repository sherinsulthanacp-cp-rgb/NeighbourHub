from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from django.contrib.auth import (
    login,
    authenticate,
    logout,
    update_session_auth_hash
)
from django.contrib.auth.decorators import login_required
from django.utils.http import url_has_allowed_host_and_scheme

from django.contrib import messages


# User Registration
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')

    else:
        form = UserCreationForm()

    return render(request, 'register.html', {'form': form})


# User Login
def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)

            next_url = (
                request.POST.get('next')
                or request.GET.get('next')
            )

            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()}
            ):
                return redirect(next_url)

            # Provider Login Redirect
            if hasattr(user, 'profile') and user.profile.role == 'provider':
                return redirect('provider_dashboard')

            # Normal User Login
            return redirect('home')

        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'login.html')


# User Logout
def user_logout(request):
    logout(request)
    return redirect('home')


# User Profile
@login_required
def profile(request):
    return render(request, 'profile.html')


# Edit Profile
@login_required
def edit_profile(request):
    if request.method == 'POST':
        request.user.first_name = request.POST.get('first_name')
        request.user.last_name = request.POST.get('last_name')
        request.user.email = request.POST.get('email')

        request.user.save()

        return redirect('profile')

    return render(request, 'edit_profile.html')


# Change Password
@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)

        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)

            return redirect('profile')

    else:
        form = PasswordChangeForm(request.user)

    for field in form.fields.values():
        field.help_text = ''

    return render(
        request,
        'change_password.html',
        {'form': form}
    )