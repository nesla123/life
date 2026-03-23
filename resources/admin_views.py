from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count, Q
from django.http import JsonResponse
from .models import Resource, Notification, CATEGORY_CHOICES
from .forms import RejectionForm
from requests_app.models import HelpRequest
from users.models import UserProfile
from django.contrib.auth.models import User


def is_admin(user):
    return user.is_authenticated and user.is_staff


@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    total_resources = Resource.objects.count()
    approved = Resource.objects.filter(verification_status='approved').count()
    pending = Resource.objects.filter(verification_status='pending').count()
    rejected = Resource.objects.filter(verification_status='rejected').count()
    total_users = User.objects.filter(is_staff=False).count()
    open_requests = HelpRequest.objects.filter(status='open').count()

    category_stats = []
    for cat, label in CATEGORY_CHOICES:
        count = Resource.objects.filter(category=cat, verification_status='approved').count()
        category_stats.append({'category': cat, 'label': label, 'count': count})

    recent_resources = Resource.objects.order_by('-created_at')[:5]
    recent_requests = HelpRequest.objects.order_by('-created_at')[:5]

    context = {
        'total_resources': total_resources,
        'approved': approved,
        'pending': pending,
        'rejected': rejected,
        'total_users': total_users,
        'open_requests': open_requests,
        'category_stats': category_stats,
        'recent_resources': recent_resources,
        'recent_requests': recent_requests,
        'pending_count': pending,
    }
    return render(request, 'admin_panel/dashboard.html', context)


@login_required
@user_passes_test(is_admin)
def pending_resources(request):
    resources = Resource.objects.filter(verification_status='pending').order_by('-created_at')
    return render(request, 'admin_panel/pending_resources.html', {
        'resources': resources,
        'pending_count': resources.count(),
    })


@login_required
@user_passes_test(is_admin)
def review_resource(request, pk):
    resource = get_object_or_404(Resource, pk=pk)
    rejection_form = RejectionForm()

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'approve':
            resource.verification_status = 'approved'
            resource.is_verified = True
            resource.verified_by = request.user
            resource.verified_at = timezone.now()
            resource.save()
            # Notify submitter
            if resource.submitted_by:
                Notification.objects.create(
                    user=resource.submitted_by,
                    title='Resource Approved!',
                    message=f'Your resource "{resource.resource_name}" has been approved and is now publicly visible.',
                    link=f'/resources/{resource.pk}/'
                )
            messages.success(request, f'"{resource.resource_name}" has been approved.')
            return redirect('admin_pending')

        elif action == 'reject':
            rejection_form = RejectionForm(request.POST)
            if rejection_form.is_valid():
                resource.verification_status = 'rejected'
                resource.is_verified = False
                resource.rejection_reason = rejection_form.cleaned_data['reason']
                resource.verified_by = request.user
                resource.verified_at = timezone.now()
                resource.save()
                if resource.submitted_by:
                    Notification.objects.create(
                        user=resource.submitted_by,
                        title='Resource Not Approved',
                        message=f'Your resource "{resource.resource_name}" was not approved. Reason: {resource.rejection_reason}',
                        link='/users/my-submissions/'
                    )
                messages.warning(request, f'"{resource.resource_name}" has been rejected.')
                return redirect('admin_pending')

    return render(request, 'admin_panel/review_resource.html', {
        'resource': resource,
        'rejection_form': rejection_form,
        'pending_count': Resource.objects.filter(verification_status='pending').count(),
    })


@login_required
@user_passes_test(is_admin)
def all_resources_admin(request):
    status_filter = request.GET.get('status', '')
    category_filter = request.GET.get('category', '')
    resources = Resource.objects.all().order_by('-created_at')
    if status_filter:
        resources = resources.filter(verification_status=status_filter)
    if category_filter:
        resources = resources.filter(category=category_filter)
    return render(request, 'admin_panel/all_resources.html', {
        'resources': resources,
        'status_filter': status_filter,
        'category_filter': category_filter,
        'categories': CATEGORY_CHOICES,
        'pending_count': Resource.objects.filter(verification_status='pending').count(),
    })


@login_required
@user_passes_test(is_admin)
def delete_resource(request, pk):
    resource = get_object_or_404(Resource, pk=pk)
    if request.method == 'POST':
        name = resource.resource_name
        resource.delete()
        messages.success(request, f'"{name}" deleted.')
    return redirect('admin_all_resources')


@login_required
@user_passes_test(is_admin)
def manage_users(request):
    users = User.objects.filter(is_staff=False).order_by('-date_joined')
    return render(request, 'admin_panel/manage_users.html', {
        'users': users,
        'pending_count': Resource.objects.filter(verification_status='pending').count(),
    })


@login_required
@user_passes_test(is_admin)
def manage_help_requests(request):
    requests_qs = HelpRequest.objects.all().order_by('-created_at')
    status_filter = request.GET.get('status', '')
    if status_filter:
        requests_qs = requests_qs.filter(status=status_filter)
    return render(request, 'admin_panel/help_requests.html', {
        'requests': requests_qs,
        'status_filter': status_filter,
        'pending_count': Resource.objects.filter(verification_status='pending').count(),
    })


@login_required
@user_passes_test(is_admin)
def resolve_help_request(request, pk):
    help_req = get_object_or_404(HelpRequest, pk=pk)
    help_req.status = 'resolved'
    help_req.save()
    messages.success(request, 'Help request marked as resolved.')
    return redirect('admin_help_requests')
