from django.urls import path
from . import views

app_name = "orders"
urlpatterns = [
    path("create/", views.order_create, name="create"),
    path("list/", views.order_list, name="list"),
    path("list/fragment/", views.order_list_fragment, name="list_fragment"),
    path("<int:order_id>/", views.order_detail, name="detail"),
    path("update-status/<int:order_id>/", views.update_status, name="update_status"),
    path("<int:order_id>/invoice.pdf", views.invoice_pdf, name="invoice_pdf"),
    path("<int:order_id>/delivery.pdf", views.delivery_pdf, name="delivery_pdf"),
]
