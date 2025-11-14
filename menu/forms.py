from django import forms
from .models import MenuItem, Subcategory

class MenuItemForm(forms.ModelForm):
    subcategory = forms.ModelChoiceField(
        queryset=Subcategory.objects.order_by("name"),
        label="サブカテゴリ",
        required=False,
        empty_label="（未選択）",
    )

    class Meta:
        model = MenuItem
        fields = ["name", "allergen","subcategory", "price", "description", "photo","is_active"]
        labels = {
            "name": "商品名",
            "allergen": "アレルゲン",
            "description": "説明",
            "price": "価格(円)",
            "photo":"メニュー画像",
            "is_active": "販売中",
        }
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "allergen": forms.Textarea(attrs={"rows": 2}),
        }
