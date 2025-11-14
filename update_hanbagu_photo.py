#!/usr/bin/env python
import os
import django

# Django設定を初期化
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'conf.settings')
django.setup()

from menu.models import MenuItem

def update_hanbagu_photo():
    try:
        # ハンバーグメニューを検索（名前に「ハンバーグ」が含まれるもの）
        hanbagu_items = MenuItem.objects.filter(name__icontains='ハンバーグ')
        
        if hanbagu_items.exists():
            for item in hanbagu_items:
                # 既存の画像パスをチェック
                if not item.photo:
                    item.photo = 'menu_photos/hanbagu.png'
                    item.save()
                    print(f"✅ {item.name} に画像を設定しました: {item.photo}")
                else:
                    print(f"ℹ️  {item.name} には既に画像が設定されています: {item.photo}")
        else:
            print("❌ ハンバーグメニューが見つかりませんでした")
            
        # 全メニューアイテムを表示
        print("\n📋 現在のメニューアイテム:")
        all_items = MenuItem.objects.all()
        for item in all_items:
            print(f"  - ID: {item.id}, Name: {item.name}, Photo: {item.photo}")
            
    except Exception as e:
        print(f"❌ エラーが発生しました: {e}")

if __name__ == '__main__':
    update_hanbagu_photo()