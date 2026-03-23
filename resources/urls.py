from django.urls import path
from . import views

urlpatterns = [
    path('', views.resource_list, name='resource_list'),
    path('<int:pk>/', views.resource_detail, name='resource_detail'),
    path('add/', views.add_resource, name='add_resource'),
    path('<int:pk>/bookmark/', views.toggle_bookmark, name='toggle_bookmark'),
    path('bookmarks/', views.my_bookmarks, name='my_bookmarks'),
    path('category/<str:category>/', views.resources_by_category, name='resources_by_category'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('notifications/', views.notifications_view, name='notifications'),
    path('api/resources/', views.api_resources, name='api_resources'),
]
