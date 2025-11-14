from django.shortcuts import render
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Sum, F, ExpressionWrapper, DecimalField
from datetime import timedelta
from orders.models import Order, OrderItem

def sales_summary(request):
    return render(request, "dashboard/sales_summary.html")

def sales_data(request):
    now = timezone.localtime()
    start = (now - timedelta(days=29)).date()
    
    # 日別売上データを取得
    qs = (Order.objects
                .filter(created_at__date__gte=start)
                .values("created_at__date")
                .annotate(
                    total=Sum(
                        ExpressionWrapper(
                            F("items__quantity") * F("items__unit_price"),
                            output_field=DecimalField(max_digits=12, decimal_places=2)
                        )
                    )
                )
                .order_by("created_at__date"))
    
    # 30日分のデータを作成（データがない日は0）
    labels = []
    data = []
    day = start
    
    # クエリ結果を辞書に変換して高速検索
    sales_dict = {row["created_at__date"]: float(row["total"] or 0) for row in qs}
    
    while day <= now.date():
        labels.append(day.strftime("%m/%d"))
        data.append(sales_dict.get(day, 0.0))
        day += timedelta(days=1)
    
    return JsonResponse({
        "labels": labels, 
        "data": data,
        "debug": {
            "start_date": start.isoformat(),
            "end_date": now.date().isoformat(),
            "total_days": len(data),
            "non_zero_days": len([d for d in data if d > 0])
        }
    })

def sales_ranking(request):
    now = timezone.localtime()
    start = (now - timedelta(days=29))
    
    # メニューアイテム別の集計
    items = (OrderItem.objects
             .filter(order__created_at__gte=start)
             .values(name=F("menu_item__name"))
             .annotate(
                 qty=Sum("quantity"),
                 revenue=Sum(
                     ExpressionWrapper(
                         F("quantity") * F("unit_price"),
                         output_field=DecimalField(max_digits=12, decimal_places=2)
                     )
                 )
             ))
    
    # Sort in Python to avoid database-specific order of two keys
    items = list(items)
    by_qty = sorted(items, key=lambda x: (x["qty"] or 0), reverse=True)[:10]
    by_rev = sorted(items, key=lambda x: float(x["revenue"] or 0), reverse=True)[:10]
    
    # Convert Decimals for JSON
    for item in by_qty:
        item["revenue"] = float(item["revenue"] or 0)
    for r in by_rev:
        r["revenue"] = float(r["revenue"] or 0)
    
    # 統計情報を計算
    total_orders = Order.objects.filter(created_at__gte=start).count()
    total_items = OrderItem.objects.filter(order__created_at__gte=start).aggregate(
        total=Sum("quantity")
    )["total"] or 0
    
    total_revenue = OrderItem.objects.filter(order__created_at__gte=start).aggregate(
        total=Sum(F("quantity") * F("unit_price"))
    )["total"] or 0
    
    avg_order = float(total_revenue) / total_orders if total_orders > 0 else 0
    
    return JsonResponse({
        "top_qty": by_qty, 
        "top_revenue": by_rev,
        "stats": {
            "total_orders": total_orders,
            "total_items": total_items,
            "total_revenue": float(total_revenue),
            "avg_order": avg_order
        }
    })
