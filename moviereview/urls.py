"""
URL configuration for moviereview project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.staticfiles.urls import staticfiles_urlpatterns

# Customize Django Admin Header and Title
admin.site.site_header = "CineVerdict Admin Portal"
admin.site.site_title = "CineVerdict Admin"
admin.site.index_title = "Movie & Review Management Dashboard"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("movies.urls")),
]

if settings.DEBUG:
    urlpatterns += staticfiles_urlpatterns()
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
