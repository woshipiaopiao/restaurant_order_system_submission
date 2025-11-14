from django import forms
from menu.models import MenuItem
from .models import Order, Table

class OrderCreateForm(forms.Form):
    table = forms.ModelChoiceField(
        label="テーブル", 
        queryset=Table.objects.all(), 
        required=False,
        widget=forms.Select(attrs={'class': 'form-input'})
    )
    table_number = forms.CharField(
        label="テーブルNo.(自由入力)", 
        max_length=20, 
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'テーブル番号を入力'})
    )
    customer_name = forms.CharField(
        label="お名前", 
        max_length=100, 
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'お客様のお名前'})
    )
    note = forms.CharField(
        label="メモ", 
        widget=forms.Textarea(attrs={'class': 'form-input', 'rows': 3, 'placeholder': 'ご要望やアレルギー情報など'}), 
        required=False
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for item in MenuItem.objects.filter(is_active=True).order_by("name"):
            stock_quantity = getattr(getattr(item, 'inventory', None), 'quantity', 0)
            self.fields[f"qty_{item.id}"] = forms.IntegerField(
                label=f"{item.name}（在庫:{stock_quantity}）",
                min_value=0, 
                max_value=stock_quantity if stock_quantity > 0 else 999,
                initial=0, 
                required=False,
                widget=forms.NumberInput(attrs={
                    "class": "quantity-input", 
                    "min": "0",
                    "max": str(stock_quantity) if stock_quantity > 0 else "999",
                    "placeholder": "0"
                })
            )

class OrderStatusForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["status", "note"]
        labels = {"status": "ステータス", "note": "メモ"}
