from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.db import transaction
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from .models import Order, OrderItem, Table
from menu.models import MenuItem
from .forms import OrderCreateForm, OrderStatusForm

def broadcast_orders_updated():
    channel_layer = get_channel_layer()
    if channel_layer:
        async_to_sync(channel_layer.group_send)("orders_stream", {"type": "orders_updated"})

def order_create(request):
    preselect_id = request.GET.get("item")
    
    if request.method == "POST":
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    # 注文を作成
                    order = Order.objects.create(
                        table=form.cleaned_data.get("table"),
                        table_number=form.cleaned_data.get("table_number", ""),
                        customer_name=form.cleaned_data.get("customer_name", ""),
                        note=form.cleaned_data.get("note", ""),
                    )
                    
                    # アクティブなメニューアイテムを取得
                    items = MenuItem.objects.select_related("inventory").filter(is_active=True)
                    any_item = False
                    shortages = []
                    
                    # 在庫チェック
                    for item in items:
                        qty = form.cleaned_data.get(f"qty_{item.id}") or 0
                        if qty > 0:
                            stock = getattr(getattr(item, "inventory", None), "quantity", 0)
                            if qty > stock:
                                shortages.append(f"{item.name} の在庫不足（必要 {qty} / 在庫 {stock}）")
                    
                    # 在庫不足がある場合
                    if shortages:
                        order.delete()
                        for msg in shortages:
                            form.add_error(None, msg)
                        return render(request, "orders/order_create.html", {
                            "form": form, 
                            "preselect_id": preselect_id
                        })

                    # 注文アイテムを作成し、在庫を更新
                    for item in items:
                        qty = form.cleaned_data.get(f"qty_{item.id}") or 0
                        if qty > 0:
                            OrderItem.objects.create(
                                order=order, 
                                menu_item=item, 
                                quantity=qty, 
                                unit_price=item.price
                            )
                            # 在庫を減らす
                            if hasattr(item, "inventory") and item.inventory:
                                item.inventory.quantity -= qty
                                item.inventory.save(update_fields=["quantity"])
                            any_item = True
                    
                    # 何も注文されていない場合
                    if not any_item:
                        order.delete()
                        form.add_error(None, "1つ以上の商品数量を入力してください。")
                        return render(request, "orders/order_create.html", {
                            "form": form, 
                            "preselect_id": preselect_id
                        })
                
                # 注文更新を通知
                broadcast_orders_updated()
                return redirect("orders:list")
                
            except Exception as e:
                form.add_error(None, f"注文作成中にエラーが発生しました: {str(e)}")
                return render(request, "orders/order_create.html", {
                    "form": form, 
                    "preselect_id": preselect_id
                })
    else:
        # GET リクエストの場合
        form = OrderCreateForm()
        if preselect_id and preselect_id.isdigit():
            field = f"qty_{preselect_id}"
            if field in form.fields:
                form.initial[field] = 1
    
    return render(request, "orders/order_create.html", {
        "form": form, 
        "preselect_id": preselect_id
    })

def order_list(request):
    return render(request, "orders/order_list.html")

def order_list_fragment(request):
    orders = Order.objects.select_related("table").prefetch_related("items", "items__menu_item").order_by("-created_at")[:50]
    return render(request, "orders/_order_list_fragment.html", {"orders": orders})

def order_detail(request, order_id):
    order = get_object_or_404(Order.objects.select_related("table").prefetch_related("items", "items__menu_item"), pk=order_id)
    if request.method == "POST":
        form = OrderStatusForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            broadcast_orders_updated()
            return redirect("orders:detail", order_id=order.id)
    else:
        form = OrderStatusForm(instance=order)
    return render(request, "orders/order_detail.html", {"order": order, "form": form})

def update_status(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    next_map = {
        "PENDING": "IN_PROGRESS",
        "IN_PROGRESS": "SERVED",
        "SERVED": "PAID",
        "PAID": "PAID",
    }
    order.status = next_map.get(order.status, "PAID")
    order.save(update_fields=["status"])
    broadcast_orders_updated()
    return redirect("orders:list")

# ------ PDF helpers ------
def _draw_header(c, title):
    c.setFont("Helvetica-Bold", 14)
    c.drawString(20*mm, 285*mm, title)
    c.setFont("Helvetica", 9)
    c.drawString(20*mm, 279*mm, "restaurant_order_system_submission")

def _draw_order_info(c, order):
    c.setFont("Helvetica", 10)
    c.drawString(20*mm, 270*mm, f"注文番号: #{order.id}")
    c.drawString(20*mm, 265*mm, f"テーブル: {order.table.number if order.table else (order.table_number or '-')}")
    c.drawString(20*mm, 260*mm, f"お名前: {order.customer_name or '-'}")
    c.drawString(20*mm, 255*mm, f"作成日時: {order.created_at.strftime('%Y-%m-%d %H:%M')}")

def _draw_items_table(c, order):
    y = 245*mm
    c.setFont("Helvetica-Bold", 10)
    c.drawString(20*mm, y, "商品名")
    c.drawString(110*mm, y, "数量")
    c.drawString(135*mm, y, "単価(円)")
    c.drawString(165*mm, y, "小計(円)")
    c.setFont("Helvetica", 10)
    y -= 6*mm
    for it in order.items.all():
        c.drawString(20*mm, y, it.menu_item.name[:30])
        c.drawRightString(125*mm, y, str(it.quantity))
        c.drawRightString(155*mm, y, f"{it.unit_price:.0f}")
        c.drawRightString(190*mm, y, f"{(it.quantity*it.unit_price):.0f}")
        y -= 6*mm
        if y < 30*mm:
            c.showPage(); y = 280*mm
    c.setFont("Helvetica-Bold", 12)
    c.drawRightString(190*mm, y-2*mm, f"合計: ¥{order.total_amount:.0f}")
    return y-10*mm

def _simple_pdf_response(filename):
    resp = HttpResponse(content_type="application/pdf")
    resp["Content-Disposition"] = f'inline; filename="{filename}"'
    return resp

def invoice_pdf(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    resp = _simple_pdf_response(f"invoice_{order_id}.pdf")
    c = canvas.Canvas(resp, pagesize=A4)
    _draw_header(c, "請求書 / INVOICE")
    _draw_order_info(c, order)
    _draw_items_table(c, order)
    c.showPage(); c.save()
    return resp

def delivery_pdf(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    resp = _simple_pdf_response(f"delivery_{order_id}.pdf")
    c = canvas.Canvas(resp, pagesize=A4)
    _draw_header(c, "納品書 / DELIVERY NOTE")
    _draw_order_info(c, order)
    _draw_items_table(c, order)
    c.showPage(); c.save()
    return resp
