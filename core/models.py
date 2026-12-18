
from django.db import models
from django.contrib.auth.models import User


# Provider Service Details
class ProviderService(models.Model):

    SERVICE_CHOICES = [
        ('plumbing', 'Plumbing'),
        ('electrical', 'Electrical'),
        ('cleaning', 'Cleaning'),
        ('tuition', 'Tuition'),
        ('gardening', 'Gardening'),
    ]

    provider = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='provider_services'
    )

    service_category = models.CharField(
        max_length=50,
        choices=SERVICE_CHOICES
    )

    phone_number = models.CharField(max_length=15)
    location = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.provider.username} - {self.get_service_category_display()}"


# Service Request
class ServiceRequest(models.Model):

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('completed', 'Completed'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='service_requests'
    )

    provider_service = models.ForeignKey(
        ProviderService,
        on_delete=models.CASCADE,
        related_name='requests'
    )

    request_message = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - {self.provider_service}"


# Community Posts
class CommunityPost(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='community_posts'
    )

    title = models.CharField(max_length=200)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


# Help & Assistance Request
class HelpRequest(models.Model):

    CATEGORY_CHOICES = [
        ('medical', 'Medical Assistance'),
        ('education', 'Education'),
        ('transport', 'Transportation'),
        ('household', 'Household Help'),
        ('elderly', 'Elderly Assistance'),
        ('other', 'Other'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='help_requests'
    )

    title = models.CharField(max_length=200)

    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES
    )

    description = models.TextField()
    location = models.CharField(max_length=200)
    contact_number = models.CharField(max_length=15)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


# Community Complaints
class Complaint(models.Model):

    CATEGORY_CHOICES = [
        ('user', 'User Complaint'),
        ('provider', 'Service Provider Complaint'),
        ('service', 'Service Related'),
        ('community', 'Community Post Complaint'),
        ('other', 'Other'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('reviewing', 'Under Review'),
        ('resolved', 'Resolved'),
        ('rejected', 'Rejected'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='complaints'
    )

    title = models.CharField(max_length=200)

    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES
    )

    description = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    admin_response = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


# Notification System
class Notification(models.Model):

    NOTIFICATION_TYPES = [
        ('service', 'Service Request'),
        ('help', 'Help Request'),
        ('complaint', 'Complaint'),
        ('community', 'Community'),
        ('general', 'General'),
    ]

    recipient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    title = models.CharField(max_length=200)

    message = models.TextField()

    notification_type = models.CharField(
        max_length=20,
        choices=NOTIFICATION_TYPES,
        default='general'
    )

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.recipient.username} - {self.title}"