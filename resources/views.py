from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Avg
from django.core.paginator import Paginator
from .models import Resource, ResourceRating, ResourceBookmark, Notification, CATEGORY_CHOICES
from .forms import ResourceSubmitForm, ResourceSearchForm, RatingForm
from requests_app.models import HelpRequest


def home(request):
    verified_resources = Resource.objects.filter(verification_status='approved').order_by('-created_at')
    featured = verified_resources[:6]
    category_counts = {}
    for cat, label in CATEGORY_CHOICES:
        category_counts[cat] = {
            'label': label,
            'count': verified_resources.filter(category=cat).count()
        }
    stats = {
        'total': verified_resources.count(),
        'blood': verified_resources.filter(category='blood').count(),
        'shelters': verified_resources.filter(category='shelter').count(),
        'food': verified_resources.filter(category='food').count(),
        'help_requests': HelpRequest.objects.filter(status='open').count(),
    }
    map_resources = list(verified_resources.exclude(latitude=None).exclude(longitude=None).values(
        'id', 'resource_name', 'category', 'city', 'latitude', 'longitude', 'availability_status'
    ))
    context = {
        'featured': featured,
        'category_counts': category_counts,
        'stats': stats,
        'map_resources': map_resources,
        'categories': CATEGORY_CHOICES,
    }
    return render(request, 'resources/home.html', context)


def resource_list(request):
    form = ResourceSearchForm(request.GET)
    resources = Resource.objects.filter(verification_status='approved')

    if form.is_valid():
        q = form.cleaned_data.get('query')
        category = form.cleaned_data.get('category')
        city = form.cleaned_data.get('city')
        availability = form.cleaned_data.get('availability')
        verified_only = form.cleaned_data.get('verified_only')
        blood_group = form.cleaned_data.get('blood_group')

        if q:
            resources = resources.filter(
                Q(resource_name__icontains=q) |
                Q(description__icontains=q) |
                Q(city__icontains=q) |
                Q(contact_person__icontains=q)
            )
        if category:
            resources = resources.filter(category=category)
        if city:
            resources = resources.filter(city__icontains=city)
        if availability:
            resources = resources.filter(availability_status=availability)
        if verified_only:
            resources = resources.filter(is_verified=True)
        if blood_group:
            resources = resources.filter(blood_group=blood_group)

    paginator = Paginator(resources, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    map_resources = list(resources.exclude(latitude=None).exclude(longitude=None).values(
        'id', 'resource_name', 'category', 'city', 'latitude', 'longitude', 'availability_status'
    ))

    context = {
        'form': form,
        'page_obj': page_obj,
        'resources': page_obj,
        'total_count': resources.count(),
        'map_resources': map_resources,
        'categories': CATEGORY_CHOICES,
    }
    return render(request, 'resources/resource_list.html', context)


def resource_detail(request, pk):
    resource = get_object_or_404(Resource, pk=pk, verification_status='approved')
    user_rating = None
    is_bookmarked = False
    rating_form = RatingForm()

    if request.user.is_authenticated:
        user_rating = ResourceRating.objects.filter(resource=resource, user=request.user).first()
        is_bookmarked = ResourceBookmark.objects.filter(resource=resource, user=request.user).exists()
        if user_rating:
            rating_form = RatingForm(instance=user_rating)

    if request.method == 'POST' and request.user.is_authenticated:
        if 'submit_rating' in request.POST:
            if user_rating:
                rating_form = RatingForm(request.POST, instance=user_rating)
            else:
                rating_form = RatingForm(request.POST)
            if rating_form.is_valid():
                rating = rating_form.save(commit=False)
                rating.resource = resource
                rating.user = request.user
                rating.save()
                messages.success(request, 'Rating submitted!')
                return redirect('resource_detail', pk=pk)

    ratings = resource.ratings.all()
    similar = Resource.objects.filter(
        category=resource.category, verification_status='approved'
    ).exclude(pk=pk)[:3]

    context = {
        'resource': resource,
        'ratings': ratings,
        'rating_form': rating_form,
        'user_rating': user_rating,
        'is_bookmarked': is_bookmarked,
        'similar': similar,
        'avg_rating': resource.average_rating(),
        'rating_count': resource.rating_count(),
    }
    return render(request, 'resources/resource_detail.html', context)


@login_required
def add_resource(request):
    if request.method == 'POST':
        form = ResourceSubmitForm(request.POST, request.FILES)
        if form.is_valid():
            resource = form.save(commit=False)
            resource.submitted_by = request.user
            resource.verification_status = 'pending'
            resource.is_verified = False
            resource.save()
            # Notify admins
            from django.contrib.auth.models import User
            admins = User.objects.filter(is_staff=True)
            for admin in admins:
                Notification.objects.create(
                    user=admin,
                    title='New Resource Pending Review',
                    message=f'{request.user.username} submitted "{resource.resource_name}" for verification.',
                    link=f'/admin-panel/pending/{resource.pk}/review/'
                )
            messages.success(request, 'Resource submitted! It will be visible after admin verification.')
            return redirect('my_submissions')
    else:
        form = ResourceSubmitForm()
    return render(request, 'resources/add_resource.html', {'form': form})


@login_required
def toggle_bookmark(request, pk):
    resource = get_object_or_404(Resource, pk=pk, verification_status='approved')
    bookmark, created = ResourceBookmark.objects.get_or_create(resource=resource, user=request.user)
    if not created:
        bookmark.delete()
        bookmarked = False
    else:
        bookmarked = True
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'bookmarked': bookmarked})
    return redirect('resource_detail', pk=pk)


@login_required
def my_bookmarks(request):
    bookmarks = ResourceBookmark.objects.filter(user=request.user).select_related('resource').order_by('-created_at')
    return render(request, 'resources/my_bookmarks.html', {'bookmarks': bookmarks})


def resources_by_category(request, category):
    resources = Resource.objects.filter(category=category, verification_status='approved')
    cat_label = dict(CATEGORY_CHOICES).get(category, category)
    paginator = Paginator(resources, 9)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'resources/resource_list.html', {
        'page_obj': page_obj,
        'resources': page_obj,
        'active_category': category,
        'cat_label': cat_label,
        'total_count': resources.count(),
        'form': ResourceSearchForm(),
        'categories': CATEGORY_CHOICES,
    })


def about(request):
    return render(request, 'resources/about.html')


def contact(request):
    if request.method == 'POST':
        messages.success(request, 'Your message has been received. We will get back to you soon.')
        return redirect('contact')
    return render(request, 'resources/contact.html')


@login_required
def notifications_view(request):
    notifs = Notification.objects.filter(user=request.user)
    notifs.filter(is_read=False).update(is_read=True)
    return render(request, 'resources/notifications.html', {'notifications': notifs})


def api_resources(request):
    resources = Resource.objects.filter(verification_status='approved').values(
        'id', 'resource_name', 'category', 'city', 'phone',
        'availability_status', 'latitude', 'longitude', 'is_verified'
    )
    return JsonResponse({'resources': list(resources)})
