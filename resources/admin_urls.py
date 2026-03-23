from django.urls import path
from . import admin_views

urlpatterns = [
    path('', admin_views.admin_dashboard, name='admin_dashboard'),
    path('pending/', admin_views.pending_resources, name='admin_pending'),
    path('pending/<int:pk>/review/', admin_views.review_resource, name='admin_review'),
    path('resources/', admin_views.all_resources_admin, name='admin_all_resources'),
    path('resources/<int:pk>/delete/', admin_views.delete_resource, name='admin_delete_resource'),
    path('users/', admin_views.manage_users, name='admin_users'),
    path('help-requests/', admin_views.manage_help_requests, name='admin_help_requests'),
    path('help-requests/<int:pk>/resolve/', admin_views.resolve_help_request, name='admin_resolve_request'),
]
