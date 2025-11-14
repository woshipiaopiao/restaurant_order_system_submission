from django.db import models
#食べ物、飲み物、季節限定メニュー
class Category(models.Model):
    name = models.CharField(max_length=100, default="食べ物")

    class Meta:
        verbose_name = "カテゴリ"
        verbose_name_plural = "カテゴリ"

    def __str__(self):
        return self.name
#サブカテゴリ（前菜,サラダ,スープ,肉料理,魚料理,揚げ物,ご飯,グラタン,デザート,ノンアルコールカクテル,春,冬）
class Subcategory(models.Model):
    name = models.CharField(max_length=100)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        verbose_name = "サブカテゴリ"
        verbose_name_plural = "サブカテゴリ"

    def __str__(self):
        return self.name

class MenuItem(models.Model):
    name = models.CharField("商品名", max_length=200)
    allergen= models.CharField("アレルゲン", blank=True,max_length=255)
    description = models.TextField("説明", blank=True)
    photo = models.ImageField("メニュー画像", upload_to="menu_photos/", null=True, blank=True)
    price = models.DecimalField("価格(円)", max_digits=10, decimal_places=0)
    subcategory = models.ForeignKey(Subcategory, on_delete=models.SET_NULL, null=True, blank=True)
    is_active = models.BooleanField("販売中", default=True)

    class Meta:
        verbose_name = "メニュー"
        verbose_name_plural = "メニュー"

    def __str__(self):
        return f"{self.name} ({self.price}円)"

class Inventory(models.Model):
    item = models.OneToOneField(MenuItem, related_name="inventory", on_delete=models.CASCADE)
    quantity = models.IntegerField("在庫数", default=0)

    class Meta:
        verbose_name = "在庫"
        verbose_name_plural = "在庫"

    def __str__(self):
        return f"{self.item.name}: {self.quantity}"

