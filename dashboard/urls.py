from django.urls import path
from . import views

app_name = "dashboard"
urlpatterns = [
    path("sales/", views.sales_summary, name="sales"),
    path("sales/data/", views.sales_data, name="sales_data"),
    path("sales/ranking/", views.sales_ranking, name="sales_ranking"),
]
