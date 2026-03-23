from django.db import models
from django.contrib.auth.models import User

ROLE_CHOICES = [
    ('user', 'Regular User'),
    ('volunteer', 'Volunteer'),
    ('responder', 'Emergency Responder'),
]

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, blank=True)
    location = models.CharField(max_length=200, blank=True)
    city = models.CharField(max_length=100, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='user')
    bio = models.TextField(blank=True)
    is_volunteer = models.BooleanField(default=False)
    volunteer_skills = models.TextField(blank=True, help_text='Skills or areas of help')
    created_at = models.DateTimeField(auto_now_add=True)
    dark_mode = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} Profile"

    class Meta:
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'
