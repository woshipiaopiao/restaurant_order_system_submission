import json
from pathlib import Path
from django.core.management.base import BaseCommand
from django.db import transaction

from menu.models import Category, Subcategory, MenuItem, Inventory
from orders.models import Table


class Command(BaseCommand):
    help = "Seed database from menu.json and create demo tables if missing."

    def add_arguments(self, parser):
        parser.add_argument(
            "--path",
            default=str(Path(__file__).resolve().parents[3] / "menu.json"),
            help="Path to menu.json (defaults to project root menu.json)",
        )
        parser.add_argument(
            "--default-stock",
            type=int,
            default=20,
            help="Default inventory quantity to set for each created MenuItem",
        )
        parser.add_argument(
            "--create-tables",
            action="store_true",
            help="Also create demo restaurant tables if they do not exist",
        )

    def handle(self, *args, **options):
        json_path = Path(options["path"]).resolve()
        default_stock = int(options["default_stock"]) if options.get("default_stock") else 20
        create_tables = bool(options.get("create_tables"))

        if not json_path.exists():
            self.stderr.write(self.style.ERROR(f"menu.json が見つかりません: {json_path}"))
            return

        data = json.loads(json_path.read_text(encoding="utf-8"))

        created_items = 0
        created_subcats = 0
        created_cats = 0

        with transaction.atomic():
            # data のトップレベルキーを Category とみなす（例: 料理形式 / 飲み物 / 季節限定メニュー）
            for cat_name, subcats in data.items():
                category, cat_created = Category.objects.get_or_create(name=cat_name)
                if cat_created:
                    created_cats += 1

                # subcats はサブカテゴリ名 -> アイテム配列
                for subcat_name, items in subcats.items():
                    subcat, sub_created = Subcategory.objects.get_or_create(
                        name=subcat_name, defaults={"category": category}
                    )
                    # 既存サブカテゴリにカテゴリーが未設定なら補完
                    if not subcat.category:
                        subcat.category = category
                        subcat.save(update_fields=["category"]) 
                    if sub_created:
                        created_subcats += 1

                    for item in items:
                        name = item.get("名前") or item.get("name")
                        price = item.get("価格") or item.get("price") or 0
                        desc = item.get("説明") or item.get("description") or ""

                        mi, mi_created = MenuItem.objects.get_or_create(
                            name=name,
                            defaults={
                                "description": desc,
                                "price": int(price),  # MenuItem.price は decimal(10,0)
                                "subcategory": subcat,
                                "is_active": True,
                            },
                        )
                        if mi_created:
                            created_items += 1
                        # 既存でもサブカテゴリが未設定なら補完
                        elif mi.subcategory is None:
                            mi.subcategory = subcat
                            mi.save(update_fields=["subcategory"]) 

                        # 在庫作成（存在しない場合のみ）
                        if not hasattr(mi, "inventory") or mi.inventory is None:
                            Inventory.objects.create(item=mi, quantity=default_stock)

            # デモ用テーブル
            if create_tables:
                table_defs = [
                    ("T-1", 2, "AVAILABLE"),
                    ("T-2", 4, "AVAILABLE"),
                    ("T-3", 4, "RESERVED"),
                    ("T-4", 6, "AVAILABLE"),
                ]
                for number, capacity, status in table_defs:
                    Table.objects.get_or_create(
                        number=number,
                        defaults={"capacity": capacity, "status": status},
                    )

        self.stdout.write(
            self.style.SUCCESS(
                f"カテゴリ{created_cats}件, サブカテゴリ{created_subcats}件, メニュー{created_items}件を作成/補完しました。"
            )
        )
