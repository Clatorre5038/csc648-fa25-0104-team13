from django.contrib import admin
from django.urls import path, include
from django.shortcuts import render
from django.conf.urls.static import static
from django.conf import settings

urlpatterns = [
    path("admin/", admin.site.urls),
    path('', include('core.urls')),  # Link the main app's URLs
    path('justin/', lambda request: render(request, 'core/justin.html'), name='justin'),
    path('shaheel/', lambda request: render(request, 'core/shaheel.html'), name='shaheel'),
    path('zinc/', lambda request: render(request, 'core/zinc.html'), name='zinc'),
    path('christian/', lambda request: render(request, 'core/christian.html'), name='christian'),
    path('meet/', lambda request: render(request, 'core/meet.html'), name='meet'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
