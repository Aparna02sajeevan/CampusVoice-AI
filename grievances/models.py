from django.db import models

# Create your models here.

from django.db import models
from django.contrib.auth.models import User


class Grievance(models.Model):

    CATEGORY_CHOICES = [
    ('academics', 'Academics'),
    ('mess_food', 'Mess / Food'),
    ('cleanliness', 'Cleanliness'),
    ('infrastructure', 'Infrastructure'),
    ('technical_issues', 'Technical Issues'),
    ('ragging', 'Ragging'),
    ('other', 'Other'),
]
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]

    STATUS_CHOICES = [
        ('submitted', 'Submitted'),
        ('under_review', 'Under Review'),
        ('assigned', 'Assigned'),
        ('resolved', 'Resolved'),
        ('rejected', 'Rejected'),
    ]

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='grievances'
    )

    title = models.CharField(max_length=200)
    description = models.TextField()
    summary = models.TextField(blank=True, default="")

    category = models.CharField(
        max_length=30,
        choices=CATEGORY_CHOICES,
        default='other'
    )

    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default='medium'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='submitted'
    )


    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
    assigned_to = models.ForeignKey(
    'StaffProfile',
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name='assigned_grievances'
)
    recommended_department = models.CharField(
    max_length=100,
    default="General Administration"
)





class StaffProfile(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='staff_profile'
    )

    department = models.CharField(max_length=100)

    designation = models.CharField(
        max_length=100,
        default='Staff'
    )

    def __str__(self):
        return f"{self.user.username} - {self.department}"


class Feedback(models.Model):
    grievance = models.OneToOneField(
        Grievance,
        on_delete=models.CASCADE,
        related_name='feedback'
    )
    rating = models.IntegerField(
        choices=[
            (1, 'Very Poor'),
            (2, 'Poor'),
            (3, 'Average'),
            (4, 'Good'),
            (5, 'Excellent')
        ]
    )
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback for Grievance {self.grievance.id}"

class Notification(models.Model):

    NOTIFICATION_TYPES = [
        ('submitted', 'Complaint Submitted'),
        ('assigned', 'Complaint Assigned'),
        ('status_update', 'Status Updated'),
        ('reminder', 'Reminder'),
        ('escalation', 'Escalation'),
        ('resolved', 'Complaint Resolved'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    grievance = models.ForeignKey(
        Grievance,
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    notification_type = models.CharField(
        max_length=30,
        choices=NOTIFICATION_TYPES
    )

    message = models.TextField()

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.notification_type}"



class GrievanceImage(models.Model):

    grievance = models.ForeignKey(
        Grievance,
        on_delete=models.CASCADE,
        related_name='images'
    )

    image = models.ImageField(
        upload_to='grievance_images/'
    )

    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for Grievance {self.grievance.id}"
