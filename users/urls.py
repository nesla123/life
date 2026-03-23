from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('my-submissions/', views.my_submissions_view, name='my_submissions'),
    path('toggle-dark-mode/', views.toggle_dark_mode, name='toggle_dark_mode'),
]
