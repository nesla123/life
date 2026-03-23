from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from resources import views as resource_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', resource_views.home, name='home'),
    path('users/', include('users.urls')),
    path('resources/', include('resources.urls')),
    path('requests/', include('requests_app.urls')),
    path('admin-panel/', include('resources.admin_urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
