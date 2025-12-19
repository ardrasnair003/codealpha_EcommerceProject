from django.urls import path
from . import views
from django.conf.urls.static import static
from django.conf import settings

urlpatterns = [
    path('', views.index, name='index'),
    path('login/', views.login_view, name='login'),
    path('user_home/', views.user_home, name='user_home'),
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('orders/', views.order_list_view, name='order_list'),


]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
