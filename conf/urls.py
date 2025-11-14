from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),  # login/logout/password 
    path("logout/", views.custom_logout, name="custom_logout"),  # カスタムログアウト
    #===========================================
    path("menu/", include("menu.urls", namespace="menu")),  # メニュー関連のURL
    #===========================================
    path("orders/", include("orders.urls", namespace="orders")),  # 注文関連のURL
    #===========================================
    path("dashboard/", include("dashboard.urls", namespace="dashboard")),  # ダッシュボード関連のURL
    path("", views.home, name="home"),
    #===========================================
]

# Media files serving in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
