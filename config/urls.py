from django.contrib import admin
from django.urls import path, include
from core import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('services/', views.services, name='services'),
    path('services/<slug:service_slug>/',views.service_detail,name='service_detail'),
    path('accounts/', include('accounts.urls')),
]