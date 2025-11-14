from django.contrib import admin
from .models import Category, Subcategory, MenuItem, Inventory

class InventoryInline(admin.StackedInline):
    model = Inventory
    extra = 0

@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    # 実フィールド Subcategory
    list_display = ("subcategory_display", "name", "price", "allergen_display","photo_display","is_active", "stock_display")
    list_filter = ("subcategory", "is_active")
    search_fields = ("name", "description","allergen")
    inlines = [InventoryInline]
    list_select_related = ("subcategory",)  
    autocomplete_fields = ("subcategory",) 
    save_on_top = True

    def subcategory_display(self, obj):
        return obj.subcategory.name if obj.subcategory else "—"
    subcategory_display.short_description = "サブカテゴリ"
    subcategory_display.admin_order_field = "subcategory__name"

    def stock_display(self, obj):
        return obj.inventory.quantity if hasattr(obj, "inventory") and obj.inventory else 0
    stock_display.short_description = "在庫"
    stock_display.admin_order_field = "inventory__quantity"
    
    def allergen_display(self, obj):
        return obj.allergen if obj.allergen else "—"
    allergen_display.short_description = "アレルゲン"
    
    def photo_display(self, obj):
        if obj.photo:
            return f'<img src="{obj.photo.url}" width="80" height="80" style="object-fit: cover; border-radius: 4px;" />'
        return "—"
    photo_display.short_description = "画像"
    photo_display.allow_tags = True

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)

@admin.register(Subcategory)
class SubcategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "category")
    list_filter = ("category",)
    search_fields = ("name",)

@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ("item", "quantity")
    search_fields = ("item__name",)
    

