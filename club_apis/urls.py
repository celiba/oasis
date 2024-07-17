from django.contrib import admin
from django.urls import path, include
from apis.views import *
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('oasisAdmin/', include('customAdmin.urls')),
    path('admin/', admin.site.urls),
    path('api/',include('apis.urls')),
    path('',include('apis.siteurls'))
]+ static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
