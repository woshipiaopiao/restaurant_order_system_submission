from django.db import models
from django.utils import timezone
from django.db.models.signals import post_save
from django.dispatch import receiver
from menu.models import MenuItem

class Table(models.Model):
    STATUS_CHOICES = [
        ("AVAILABLE", "空席"),
        ("OCCUPIED", "使用中"),
        ("RESERVED", "予約"),
    ]
    number = models.CharField("テーブル番号", max_length=20, unique=True)
    capacity = models.PositiveIntegerField("席数", default=2)
    status = models.CharField("状態", max_length=20, choices=STATUS_CHOICES, default="AVAILABLE")

    class Meta:
        verbose_name = "テーブル"
        verbose_name_plural = "テーブル"

    def __str__(self):
        return f"{self.number} ({self.get_status_display()})"

class Order(models.Model):
    STATUS_CHOICES = [
        ("PENDING", "受付"),
        ("IN_PROGRESS", "調理中"),
        ("SERVED", "提供済み"),
        ("PAID", "会計済み"),
    ]
    table = models.ForeignKey(Table, on_delete=models.SET_NULL, null=True, blank=True)
    table_number = models.CharField("テーブルNo.(自由入力)", max_length=20, blank=True)
    customer_name = models.CharField("お名前", max_length=100, blank=True)
    status = models.CharField("ステータス", max_length=20, choices=STATUS_CHOICES, default="PENDING")
    note = models.TextField("メモ", blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Order #{self.id} ({self.get_status_display()})"

    @property
    def total_amount(self):
        return sum([it.quantity * it.unit_price for it in self.items.all()])

class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    menu_item = models.ForeignKey(MenuItem, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    def save(self, *args, **kwargs):
        if not self.unit_price:
            self.unit_price = self.menu_item.price
        super().save(*args, **kwargs)

    def line_total(self):
        return self.quantity * self.unit_price

    def __str__(self):
        return f"{self.menu_item.name} x {self.quantity}"

# Table occupancy management
@receiver(post_save, sender=Order)
def handle_table_occupancy(sender, instance: Order, created, **kwargs):
    table = instance.table
    if not table:
        return
    if created:
        table.status = "OCCUPIED"
        table.save(update_fields=["status"])
    else:
        if instance.status == "PAID":
            table.status = "AVAILABLE"
            table.save(update_fields=["status"])
