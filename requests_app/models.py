from django.db import models
from django.contrib.auth.models import User

HELP_TYPE_CHOICES = [
    ('blood', 'Blood'),
    ('food', 'Food'),
    ('shelter', 'Shelter'),
    ('medical', 'Medical Help'),
    ('volunteer', 'Volunteer'),
    ('other', 'Other'),
]

URGENCY_CHOICES = [
    ('low', 'Low'),
    ('medium', 'Medium'),
    ('high', 'High'),
    ('critical', 'Critical'),
]

STATUS_CHOICES = [
    ('open', 'Open'),
    ('in_progress', 'In Progress'),
    ('resolved', 'Resolved'),
]


class HelpRequest(models.Model):
    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    help_type = models.CharField(max_length=20, choices=HELP_TYPE_CHOICES)
    description = models.TextField()
    location = models.CharField(max_length=300)
    city = models.CharField(max_length=100)
    urgency_level = models.CharField(max_length=20, choices=URGENCY_CHOICES, default='medium')
    blood_group_needed = models.CharField(max_length=5, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    submitted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='help_requests')

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} — {self.get_help_type_display()} ({self.urgency_level})"

    @property
    def urgency_color(self):
        return {
            'low': 'success',
            'medium': 'warning',
            'high': 'orange',
            'critical': 'danger',
        }.get(self.urgency_level, 'secondary')
