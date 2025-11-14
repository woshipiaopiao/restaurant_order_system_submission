#!/usr/bin/env python
import os
import django

# Django設定を初期化
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'conf.settings')
django.setup()

from django.conf import settings
from menu.models import MenuItem

def check_media_settings():
    print("🔧 Django Media設定:")
    print(f"  MEDIA_URL: {settings.MEDIA_URL}")
    print(f"  MEDIA_ROOT: {settings.MEDIA_ROOT}")
    
    print("\n📁 メディアフォルダの存在確認:")
    media_root = settings.MEDIA_ROOT
    if os.path.exists(media_root):
        print(f"  ✅ MEDIA_ROOT exists: {media_root}")
        
        menu_photos_path = os.path.join(media_root, 'menu_photos')
        if os.path.exists(menu_photos_path):
            print(f"  ✅ menu_photos folder exists: {menu_photos_path}")
            
            hanbagu_path = os.path.join(menu_photos_path, 'hanbagu.png')
            if os.path.exists(hanbagu_path):
                print(f"  ✅ hanbagu.png exists: {hanbagu_path}")
            else:
                print(f"  ❌ hanbagu.png not found: {hanbagu_path}")
        else:
            print(f"  ❌ menu_photos folder not found: {menu_photos_path}")
    else:
        print(f"  ❌ MEDIA_ROOT not found: {media_root}")
    
    print("\n🍽️ ハンバーグメニュー情報:")
    hanbagu = MenuItem.objects.filter(name__icontains='ハンバーグ').first()
    if hanbagu:
        print(f"  Name: {hanbagu.name}")
        print(f"  Photo field: {hanbagu.photo}")
        print(f"  Photo URL: {hanbagu.photo.url if hanbagu.photo else 'No photo'}")
        
        if hanbagu.photo:
            full_path = os.path.join(settings.MEDIA_ROOT, str(hanbagu.photo))
            print(f"  Full path: {full_path}")
            print(f"  File exists: {os.path.exists(full_path)}")
    else:
        print("  ❌ ハンバーグメニューが見つかりません")

if __name__ == '__main__':
    check_media_settings()