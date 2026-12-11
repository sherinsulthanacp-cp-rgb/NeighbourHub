from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.models import User
from django.db.models import Q
from django.contrib import messages
from django.views.decorators.http import require_POST
from accounts.models import Profile


# Home Page
def home(request):
    return render(request, 'home.html')


# Services Page
def services(request):
    return render(request, 'services.html')


# Service Details Page
def service_detail(request, service_slug):

    services = {
        'home-repair': {
            'name': 'Home Repair',
            'description': 'Get help with home maintenance, repairs and household improvements.',
            'features': ['Home Maintenance', 'Repair Support', 'Local Professionals']
        },

        'plumbing': {
            'name': 'Plumbing',
            'description': 'Find skilled plumbers for water pipe repairs, leak fixing and plumbing maintenance.',
            'features': ['Pipe Repair', 'Leak Fixing', 'Bathroom Maintenance']
        },

        'electrical': {
            'name': 'Electrical Services',
            'description': 'Connect with electricians for electrical repairs and installations.',
            'features': ['Wiring Support', 'Electrical Repairs', 'Light Installation']
        },

        'cleaning': {
            'name': 'Cleaning Services',
            'description': 'Find local cleaning professionals for your home and surroundings.',
            'features': ['Home Cleaning', 'Deep Cleaning', 'Kitchen Cleaning']
        },

        'tuition': {
            'name': 'Tuition & Education',
            'description': 'Find tutors and educational support in your neighbourhood.',
            'features': ['Home Tuition', 'Subject Support', 'Personal Coaching']
        },

        'gardening': {
            'name': 'Gardening',
            'description': 'Connect with gardening professionals for plant care and garden maintenance.',
            'features': ['Plant Care', 'Garden Maintenance', 'Landscaping']
        }
    }

    service = services.get(service_slug)

    if not service:
        return render(request, 'service_detail.html', {'service': None})

    return render(request, 'service_detail.html', {
        'service': service
    })


# Admin Dashboard
@user_passes_test(lambda user: user.is_authenticated and user.is_superuser)
def admin_dashboard(request):

    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    inactive_users = User.objects.filter(is_active=False).count()

    recent_users = User.objects.order_by('-date_joined')[:5]

    context = {
        'total_users': total_users,
        'active_users': active_users,
        'inactive_users': inactive_users,
        'recent_users': recent_users,
    }

    return render(request, 'admin_dashboard.html', context)


# User Management
@user_passes_test(lambda user: user.is_authenticated and user.is_superuser)
def user_management(request):

    search_query = request.GET.get('search', '')

    # Change User Role
    if request.method == 'POST':

        user_id = request.POST.get('user_id')
        new_role = request.POST.get('role')

        selected_user = get_object_or_404(User, id=user_id)

        if selected_user.is_superuser:
            messages.error(request, "Admin role cannot be changed.")

        elif new_role not in dict(Profile.ROLE_CHOICES):
            messages.error(request, "Invalid role selected.")

        else:
            profile, created = Profile.objects.get_or_create(
                user=selected_user
            )

            profile.role = new_role
            profile.save()

            messages.success(
                request,
                "User role updated successfully!"
            )

        return redirect('user_management')

    users = User.objects.all().order_by('-date_joined')

    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query)
        )

    # Get each user's role
    for user in users:

        if user.is_superuser:
            user.display_role = 'Admin'
            user.profile_role = ''

        else:
            profile, created = Profile.objects.get_or_create(
                user=user
            )

            user.display_role = profile.get_role_display()
            user.profile_role = profile.role

    context = {
        'users': users,
        'search_query': search_query,
    }

    return render(request, 'user_management.html', context)


# Edit User
@user_passes_test(lambda user: user.is_authenticated and user.is_superuser)
def edit_user(request, user_id):

    user = get_object_or_404(User, id=user_id)

    if user.is_superuser:
        messages.error(request, "Admin account cannot be edited here.")
        return redirect('user_management')

    if request.method == 'POST':

        username = request.POST.get('username', '').strip()
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip()
        is_active = request.POST.get('is_active') == 'on'

        if not username:
            messages.error(request, "Username is required.")

        elif User.objects.filter(username=username).exclude(id=user.id).exists():
            messages.error(request, "Username already exists.")

        elif email and User.objects.filter(email=email).exclude(id=user.id).exists():
            messages.error(request, "Email already exists.")

        else:
            user.username = username
            user.first_name = first_name
            user.last_name = last_name
            user.email = email
            user.is_active = is_active

            user.save()

            messages.success(request, "User updated successfully!")
            return redirect('user_management')

    return render(request, 'edit_user.html', {'user': user})


# Delete User
@user_passes_test(lambda user: user.is_authenticated and user.is_superuser)
@require_POST
def delete_user(request, user_id):

    user = get_object_or_404(User, id=user_id)

    if user.is_superuser:
        messages.error(request, "Admin account cannot be deleted.")
        return redirect('user_management')

    user.delete()

    messages.success(request, "User deleted successfully!")
    return redirect('user_management')