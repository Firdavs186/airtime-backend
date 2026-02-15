from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, re_path, include

import config.admin  # noqa: F401 — кастомизация админки (пользователи, группы)
from config.views import admin_logout, handler403 as custom_403, handler404 as custom_404
from django.views.i18n import set_language as set_language_view
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

handler403 = custom_403
handler404 = custom_404

urlpatterns = [
    path('admin/logout/', admin_logout),
    # path('admin/', admin.site.urls), # Disabled as per user request
    path('i18n/setlang/', set_language_view, name='set_language'),
    path('api/', include('catalog.urls')),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    re_path(r'^api/docs/?$', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
