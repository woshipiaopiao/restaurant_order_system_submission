from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import MenuItem, Category, Subcategory
from .forms import MenuItemForm

def menu_list(request):
    items = MenuItem.objects.filter(is_active=True).select_related("subcategory__category").order_by("subcategory__category__name", "subcategory__name", "name")
    categories = Category.objects.all().order_by("name")
    subcategories = Subcategory.objects.select_related("category").order_by("category__name", "name")
    return render(request, "menu/menu_list.html", {
        "items": items,
        "categories": categories,
        "subcategories": subcategories
    })

@login_required
def manage_list(request):
    items = MenuItem.objects.select_related("subcategory").order_by("-is_active", "name")
    return render(request, "menu/manage_list.html", {"items": items})

@login_required
def menu_create(request):
    if request.method == "POST":
        form = MenuItemForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("menu:manage")
    else:
        form = MenuItemForm()
    return render(request, "menu/menu_form.html", {"form": form, "title": "メニュー追加"})

@login_required
def menu_edit(request, item_id):
    item = get_object_or_404(MenuItem, pk=item_id)
    if request.method == "POST":
        form = MenuItemForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            return redirect("menu:manage")
    else:
        form = MenuItemForm(instance=item)
    return render(request, "menu/menu_form.html", {"form": form, "title": "メニュー編集"})
