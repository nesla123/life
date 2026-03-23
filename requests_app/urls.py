from django.urls import path
from . import views

urlpatterns = [
    path('', views.help_request_list, name='help_request_list'),
    path('submit/', views.submit_help_request, name='submit_help_request'),
]
