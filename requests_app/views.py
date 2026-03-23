from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.paginator import Paginator
from .models import HelpRequest
from .forms import HelpRequestForm


def submit_help_request(request):
    if request.method == 'POST':
        form = HelpRequestForm(request.POST)
        if form.is_valid():
            req = form.save(commit=False)
            if request.user.is_authenticated:
                req.submitted_by = request.user
            req.save()
            messages.success(request, 'Your help request has been submitted. We will connect you with resources.')
            return redirect('help_request_list')
    else:
        form = HelpRequestForm()
        if request.user.is_authenticated:
            try:
                form.fields['name'].initial = request.user.get_full_name() or request.user.username
                form.fields['email'].initial = request.user.email
                form.fields['phone'].initial = request.user.profile.phone
            except Exception:
                pass
    return render(request, 'requests_app/submit_request.html', {'form': form})


def help_request_list(request):
    requests_qs = HelpRequest.objects.filter(status='open').order_by('-created_at')
    urgency_filter = request.GET.get('urgency', '')
    type_filter = request.GET.get('type', '')
    if urgency_filter:
        requests_qs = requests_qs.filter(urgency_level=urgency_filter)
    if type_filter:
        requests_qs = requests_qs.filter(help_type=type_filter)
    paginator = Paginator(requests_qs, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    context = {
        'page_obj': page_obj,
        'requests': page_obj,
        'urgency_filter': urgency_filter,
        'type_filter': type_filter,
    }
    return render(request, 'requests_app/request_list.html', context)
