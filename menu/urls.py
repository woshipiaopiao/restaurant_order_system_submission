from django.urls import path
from . import views

app_name = "menu"
urlpatterns = [
    path("", views.menu_list, name="list"),
    path("manage/", views.manage_list, name="manage"),
    path("manage/create/", views.menu_create, name="create"),
    path("manage/<int:item_id>/edit/", views.menu_edit, name="edit"),
]
