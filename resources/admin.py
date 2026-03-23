from django.contrib import admin
from .models import Resource, ResourceRating, ResourceBookmark, Notification


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ['resource_name', 'category', 'city', 'verification_status', 'is_verified', 'submitted_by', 'created_at']
    list_filter = ['category', 'verification_status', 'is_verified', 'availability_status']
    search_fields = ['resource_name', 'city', 'contact_person', 'phone']
    readonly_fields = ['created_at', 'updated_at', 'verified_at']
    actions = ['approve_resources', 'reject_resources']

    def approve_resources(self, request, queryset):
        from django.utils import timezone
        queryset.update(verification_status='approved', is_verified=True, verified_by=request.user, verified_at=timezone.now())
        self.message_user(request, f'{queryset.count()} resource(s) approved.')
    approve_resources.short_description = 'Approve selected resources'

    def reject_resources(self, request, queryset):
        queryset.update(verification_status='rejected', is_verified=False)
        self.message_user(request, f'{queryset.count()} resource(s) rejected.')
    reject_resources.short_description = 'Reject selected resources'


@admin.register(ResourceRating)
class ResourceRatingAdmin(admin.ModelAdmin):
    list_display = ['resource', 'user', 'rating', 'created_at']
    list_filter = ['rating']


@admin.register(ResourceBookmark)
class ResourceBookmarkAdmin(admin.ModelAdmin):
    list_display = ['resource', 'user', 'created_at']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'title', 'is_read', 'created_at']
    list_filter = ['is_read']
