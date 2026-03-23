from django.contrib import admin
from .models import UserProfile

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'city', 'phone', 'is_volunteer', 'created_at']
    list_filter = ['role', 'is_volunteer']
    search_fields = ['user__username', 'user__email', 'city']
