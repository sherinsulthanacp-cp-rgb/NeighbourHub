
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import user_passes_test, login_required
from django.contrib.auth.models import User
from django.db.models import Q
from django.contrib import messages
from django.views.decorators.http import require_POST

from accounts.models import Profile
from .models import (
    ProviderService,
    ServiceRequest,
    CommunityPost,
    HelpRequest,
    Complaint,
    Notification
)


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

    providers = ProviderService.objects.filter(
        service_category=service_slug,
        is_available=True
    ).select_related('provider')

    context = {
        'service': service,
        'providers': providers
    }

    return render(request, 'service_detail.html', context)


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

            messages.success(request, "User role updated successfully!")

        return redirect('user_management')

    users = User.objects.all().order_by('-date_joined')

    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query)
        )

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


# Provider Management
@user_passes_test(lambda user: user.is_authenticated and user.is_superuser)
def provider_management(request):

    search_query = request.GET.get('search', '')

    providers = Profile.objects.filter(
        role='provider'
    ).select_related('user').order_by('-user__date_joined')

    if search_query:
        providers = providers.filter(
            Q(user__username__icontains=search_query) |
            Q(user__first_name__icontains=search_query) |
            Q(user__last_name__icontains=search_query) |
            Q(user__email__icontains=search_query)
        )

    context = {
        'providers': providers,
        'search_query': search_query,
    }

    return render(request, 'provider_management.html', context)


# Edit Provider
@user_passes_test(lambda user: user.is_authenticated and user.is_superuser)
def edit_provider(request, user_id):

    provider = get_object_or_404(
        User,
        id=user_id,
        profile__role='provider'
    )

    if request.method == 'POST':

        username = request.POST.get('username', '').strip()
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip()
        is_active = request.POST.get('is_active') == 'on'

        if not username:
            messages.error(request, "Username is required.")

        elif User.objects.filter(username=username).exclude(id=provider.id).exists():
            messages.error(request, "Username already exists.")

        elif email and User.objects.filter(email=email).exclude(id=provider.id).exists():
            messages.error(request, "Email already exists.")

        else:
            provider.username = username
            provider.first_name = first_name
            provider.last_name = last_name
            provider.email = email
            provider.is_active = is_active

            provider.save()

            messages.success(request, "Provider details updated successfully!")
            return redirect('provider_management')

    context = {
        'provider': provider,
    }

    return render(request, 'edit_provider.html', context)


# Provider Add Service
@user_passes_test(
    lambda user: user.is_authenticated
    and hasattr(user, 'profile')
    and user.profile.role == 'provider'
)
def add_provider_service(request):

    if request.method == 'POST':

        service_category = request.POST.get('service_category')
        phone_number = request.POST.get('phone_number', '').strip()
        location = request.POST.get('location', '').strip()
        description = request.POST.get('description', '').strip()
        is_available = request.POST.get('is_available') == 'on'

        if not service_category or not phone_number or not location:
            messages.error(request, "Please fill all required fields.")

        elif service_category not in dict(ProviderService.SERVICE_CHOICES):
            messages.error(request, "Invalid service category.")

        else:
            ProviderService.objects.create(
                provider=request.user,
                service_category=service_category,
                phone_number=phone_number,
                location=location,
                description=description,
                is_available=is_available
            )

            messages.success(request, "Your service has been added successfully!")
            return redirect('add_provider_service')

    context = {
        'service_choices': ProviderService.SERVICE_CHOICES,
    }

    return render(request, 'add_provider_service.html', context)


# Provider Dashboard
@login_required
def provider_dashboard(request):

    if not hasattr(request.user, 'profile') or request.user.profile.role != 'provider':
        return redirect('home')

    return render(request, 'provider_dashboard.html')


# Provider Received Service Requests
@login_required
def provider_received_requests(request):

    if not hasattr(request.user, 'profile') or request.user.profile.role != 'provider':
        return redirect('home')

    received_requests = ServiceRequest.objects.filter(
        provider_service__provider=request.user
    ).select_related(
        'user',
        'provider_service'
    ).order_by('-created_at')

    context = {
        'received_requests': received_requests
    }

    return render(request, 'provider_received_requests.html', context)


# User Service Request
@login_required
def service_request(request, provider_id):

    provider_service = get_object_or_404(
        ProviderService,
        id=provider_id,
        is_available=True
    )

    if provider_service.provider == request.user:
        messages.error(request, "You cannot request your own service.")
        return redirect(
            'service_detail',
            service_slug=provider_service.service_category
        )

    if request.method == 'POST':

        request_message = request.POST.get(
            'request_message', ''
        ).strip()

        if not request_message:
            messages.error(
                request,
                "Please enter your service requirements."
            )

        else:
            ServiceRequest.objects.create(
                user=request.user,
                provider_service=provider_service,
                request_message=request_message
            )

            # Create Notification for Provider
            Notification.objects.create(
                recipient=provider_service.provider,
                title="New Service Request",
                message=(
                    f"{request.user.username} has submitted "
                    f"a request for your "
                    f"{provider_service.get_service_category_display()} service."
                ),
                notification_type='service'
            )

            messages.success(
                request,
                "Your service request has been submitted successfully!"
            )

            return redirect(
                'service_detail',
                service_slug=provider_service.service_category
            )

    context = {
        'provider_service': provider_service
    }

    return render(request, 'service_request.html', context)


# Provider Accept / Reject / Complete Service Request
@login_required
@require_POST
def update_service_request(request, request_id, action):

    if not hasattr(request.user, 'profile') or request.user.profile.role != 'provider':
        return redirect('home')

    service_request = get_object_or_404(
        ServiceRequest,
        id=request_id,
        provider_service__provider=request.user
    )

    if action == 'accept':

        if service_request.status != 'pending':
            messages.error(request, "This request has already been processed.")
            return redirect('provider_received_requests')

        service_request.status = 'accepted'
        notification_title = "Service Request Accepted"
        notification_message = "Your service request has been accepted by the provider."
        messages.success(request, "Service request accepted successfully!")

    elif action == 'reject':

        if service_request.status != 'pending':
            messages.error(request, "This request has already been processed.")
            return redirect('provider_received_requests')

        service_request.status = 'rejected'
        notification_title = "Service Request Rejected"
        notification_message = "Your service request has been rejected by the provider."
        messages.success(request, "Service request rejected.")

    elif action == 'complete':

        if service_request.status != 'accepted':
            messages.error(request, "Only accepted requests can be completed.")
            return redirect('provider_received_requests')

        service_request.status = 'completed'
        notification_title = "Service Completed"
        notification_message = "Your requested service has been marked as completed."
        messages.success(request, "Service marked as completed!")

    else:
        return redirect('provider_received_requests')

    service_request.save()

    # Notify User
    Notification.objects.create(
        recipient=service_request.user,
        title=notification_title,
        message=notification_message,
        notification_type='service'
    )

    return redirect('provider_received_requests')


# User My Service Requests
@login_required
def my_service_requests(request):

    my_requests = ServiceRequest.objects.filter(
        user=request.user
    ).select_related(
        'provider_service',
        'provider_service__provider'
    ).order_by('-created_at')

    context = {
        'my_requests': my_requests
    }

    return render(request, 'my_service_requests.html', context)


# Community Page
@login_required
def community(request):

    if request.method == 'POST':

        title = request.POST.get('title', '').strip()
        content = request.POST.get('content', '').strip()

        if not title or not content:
            messages.error(request, "Please fill all fields.")

        else:
            CommunityPost.objects.create(
                user=request.user,
                title=title,
                content=content
            )

            messages.success(request, "Your post has been published successfully!")
            return redirect('community')

    posts = CommunityPost.objects.select_related('user').order_by('-created_at')

    return render(request, 'community.html', {'posts': posts})


# Edit Community Post
@login_required
def edit_community_post(request, post_id):

    post = get_object_or_404(CommunityPost, id=post_id)

    if post.user != request.user and not request.user.is_superuser:
        messages.error(request, "You are not allowed to edit this post.")
        return redirect('community')

    if request.method == 'POST':

        title = request.POST.get('title', '').strip()
        content = request.POST.get('content', '').strip()

        if not title or not content:
            messages.error(request, "Please fill all fields.")

        else:
            post.title = title
            post.content = content
            post.save()

            messages.success(request, "Community post updated successfully!")

            if request.user.is_superuser:
                return redirect('admin_community_management')

            return redirect('community')

    return render(request, 'edit_community_post.html', {'post': post})


# Delete Community Post
@login_required
@require_POST
def delete_community_post(request, post_id):

    post = get_object_or_404(CommunityPost, id=post_id)

    if post.user != request.user and not request.user.is_superuser:
        messages.error(request, "You are not allowed to delete this post.")
        return redirect('community')

    post.delete()

    messages.success(request, "Community post deleted successfully!")

    if request.user.is_superuser:
        return redirect('admin_community_management')

    return redirect('community')


# Admin Community Post Management
@user_passes_test(lambda user: user.is_authenticated and user.is_superuser)
def admin_community_management(request):

    posts = CommunityPost.objects.select_related('user').order_by('-created_at')

    return render(
        request,
        'admin_community_management.html',
        {'posts': posts}
    )


# Admin Service Request Management
@user_passes_test(lambda user: user.is_authenticated and user.is_superuser)
def admin_service_request_management(request):

    service_requests = ServiceRequest.objects.select_related(
        'user',
        'provider_service',
        'provider_service__provider'
    ).order_by('-created_at')

    context = {
        'requests': service_requests
    }

    return render(
        request,
        'admin_service_request_management.html',
        context
    )



# Help & Assistance Page
@login_required
def help_assistance(request):

    if request.method == 'POST':

        title = request.POST.get('title', '').strip()
        category = request.POST.get('category', '')
        description = request.POST.get('description', '').strip()
        location = request.POST.get('location', '').strip()
        contact_number = request.POST.get('contact_number', '').strip()

        if not all([title, category, description, location, contact_number]):
            messages.error(request, "Please fill all required fields.")

        elif category not in dict(HelpRequest.CATEGORY_CHOICES):
            messages.error(request, "Invalid help category.")

        else:
            HelpRequest.objects.create(
                user=request.user,
                title=title,
                category=category,
                description=description,
                location=location,
                contact_number=contact_number
            )

            # Notify Admins
            admins = User.objects.filter(
                is_superuser=True,
                is_active=True
            )

            for admin in admins:
                Notification.objects.create(
                    recipient=admin,
                    title="New Help Request",
                    message=(
                        f"{request.user.username} has submitted "
                        f"a new help request: {title}"
                    ),
                    notification_type='help'
                )

            messages.success(
                request,
                "Your help request has been submitted successfully!"
            )
            return redirect('help_assistance')

    help_requests = HelpRequest.objects.select_related('user').exclude(
        status='cancelled'
    ).order_by('-created_at')

    context = {
        'help_requests': help_requests,
        'category_choices': HelpRequest.CATEGORY_CHOICES,
    }

    return render(request, 'help_assistance.html', context)



# My Help Requests
@login_required
def my_help_requests(request):

    help_requests = HelpRequest.objects.filter(
        user=request.user
    ).order_by('-created_at')

    return render(
        request,
        'my_help_requests.html',
        {'help_requests': help_requests}
    )


# Cancel My Help Request
@login_required
@require_POST
def cancel_help_request(request, request_id):

    help_request = get_object_or_404(
        HelpRequest,
        id=request_id,
        user=request.user
    )

    if help_request.status == 'pending':
        help_request.status = 'cancelled'
        help_request.save()

        messages.success(request, "Your help request has been cancelled successfully!")
    else:
        messages.error(request, "Only pending requests can be cancelled.")

    return redirect('my_help_requests')


# Admin Help Request Management
@user_passes_test(lambda user: user.is_authenticated and user.is_superuser)
def admin_help_request_management(request):

    help_requests = HelpRequest.objects.select_related('user').order_by('-created_at')

    context = {
        'help_requests': help_requests,
    }

    return render(
        request,
        'admin_help_request_management.html',
        context
    )



# Admin Update Help Request Status
@user_passes_test(lambda user: user.is_authenticated and user.is_superuser)
@require_POST
def update_help_request(request, request_id, action):

    help_request = get_object_or_404(HelpRequest, id=request_id)

    if action == 'accept':

        if help_request.status != 'pending':
            messages.error(request, "Only pending requests can be accepted.")
            return redirect('admin_help_request_management')

        help_request.status = 'accepted'
        notification_title = "Help Request Accepted"
        notification_message = "Your help request has been accepted by the admin."
        messages.success(request, "Help request accepted successfully!")

    elif action == 'reject':

        if help_request.status != 'pending':
            messages.error(request, "Only pending requests can be rejected.")
            return redirect('admin_help_request_management')

        help_request.status = 'rejected'
        notification_title = "Help Request Rejected"
        notification_message = "Your help request has been rejected by the admin."
        messages.success(request, "Help request rejected.")

    elif action == 'complete':

        if help_request.status != 'accepted':
            messages.error(request, "Only accepted requests can be completed.")
            return redirect('admin_help_request_management')

        help_request.status = 'completed'
        notification_title = "Help Request Completed"
        notification_message = "Your help request has been marked as completed."
        messages.success(request, "Help request marked as completed!")

    else:
        messages.error(request, "Invalid action.")
        return redirect('admin_help_request_management')

    help_request.save()

    # Notify User
    Notification.objects.create(
        recipient=help_request.user,
        title=notification_title,
        message=notification_message,
        notification_type='help'
    )

    return redirect('admin_help_request_management')



# Admin Update Complaint
@user_passes_test(
    lambda user: user.is_authenticated and user.is_superuser
)
@require_POST
def update_complaint(request, complaint_id):

    complaint = get_object_or_404(
        Complaint,
        id=complaint_id
    )

    new_status = request.POST.get('status')
    admin_response = request.POST.get('admin_response', '').strip()

    valid_statuses = dict(Complaint.STATUS_CHOICES)

    if new_status not in valid_statuses:
        messages.error(request, "Invalid complaint status.")
        return redirect('admin_complaint_management')

    complaint.status = new_status
    complaint.admin_response = admin_response
    complaint.save()

    # Notify User
    Notification.objects.create(
        recipient=complaint.user,
        title="Complaint Updated",
        message=(
            f"Your complaint '{complaint.title}' has been updated. "
            f"Current status: {complaint.get_status_display()}. "
            f"Admin response: {admin_response if admin_response else 'No additional response.'}"
        ),
        notification_type='complaint'
    )

    messages.success(
        request,
        "Complaint updated successfully!"
    )

    return redirect('admin_complaint_management')


# Admin Complaint Management
@user_passes_test(lambda user: user.is_authenticated and user.is_superuser)
def admin_complaint_management(request):

    complaints = Complaint.objects.select_related('user').order_by('-created_at')

    context = {
        'complaints': complaints,
    }

    return render(
        request,
        'admin_complaint_management.html',
        context
    )



# User Complaint Submission
@login_required
def submit_complaint(request):

    if request.method == 'POST':

        title = request.POST.get('title', '').strip()
        category = request.POST.get('category', '')
        description = request.POST.get('description', '').strip()

        if not title or not category or not description:
            messages.error(request, "Please fill all required fields.")

        elif category not in dict(Complaint.CATEGORY_CHOICES):
            messages.error(request, "Invalid complaint category.")

        else:
            Complaint.objects.create(
                user=request.user,
                title=title,
                category=category,
                description=description
            )

            # Notify Admins
            admins = User.objects.filter(
                is_superuser=True,
                is_active=True
            )

            for admin in admins:
                Notification.objects.create(
                    recipient=admin,
                    title="New Complaint Submitted",
                    message=(
                        f"{request.user.username} has submitted "
                        f"a new complaint: {title}"
                    ),
                    notification_type='complaint'
                )

            messages.success(
                request,
                "Your complaint has been submitted successfully!"
            )

            return redirect('submit_complaint')

    context = {
        'category_choices': Complaint.CATEGORY_CHOICES,
    }

    return render(request, 'submit_complaint.html', context)


# My Complaints
@login_required
def my_complaints(request):

    complaints = Complaint.objects.filter(
        user=request.user
    ).order_by('-created_at')

    context = {
        'complaints': complaints,
    }

    return render(
        request,
        'my_complaints.html',
        context
    )

# My Notifications
@login_required
def my_notifications(request):

    notifications = Notification.objects.filter(
        recipient=request.user
    ).order_by('-created_at')

    unread_count = notifications.filter(is_read=False).count()

    context = {
        'notifications': notifications,
        'unread_count': unread_count,
    }

    return render(
        request,
        'my_notifications.html',
        context
    )

# Mark Notification as Read
@login_required
@require_POST
def mark_notification_read(request, notification_id):

    notification = get_object_or_404(
        Notification,
        id=notification_id,
        recipient=request.user
    )

    notification.is_read = True
    notification.save()

    return redirect('my_notifications')


# About Page
def about(request):
    return render(request, 'about.html')