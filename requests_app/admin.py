from django.contrib import admin
from .models import HelpRequest

@admin.register(HelpRequest)
class HelpRequestAdmin(admin.ModelAdmin):
    list_display = ['name', 'help_type', 'city', 'urgency_level', 'status', 'created_at']
    list_filter = ['urgency_level', 'status', 'help_type']
    search_fields = ['name', 'city', 'phone']
