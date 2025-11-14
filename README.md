# restaurant_order_system_submission

A simple restaurant ordering system built with **Python + Django + MySQL**.

## Features (Slide 5)
- メニュー一覧（Menu List）
- 注文作成（Create Order）
- 注文一覧（HTMXポーリングでほぼリアルタイム更新）
- 売上集計（Chart.js グラフ表示）

## Quickstart

1) Create & activate a virtualenv, then install requirements:
```bash
pip install -r requirements.txt
```

2) Create database in MySQL (example):
```sql
CREATE DATABASE restaurant_db CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
CREATE USER 'restaurant_user'@'%' IDENTIFIED BY 'your_password_here';
GRANT ALL PRIVILEGES ON restaurant_db.* TO 'restaurant_user'@'%';
FLUSH PRIVILEGES;
```

3) Set environment variables or edit `settings.py` directly:
- `DB_NAME=restaurant_db`
- `DB_USER=restaurant_user`
- `DB_PASSWORD=your_password_here`
- `DB_HOST=127.0.0.1`
- `DB_PORT=3306`

4) Migrate & load sample data:
```bash
python manage.py migrate
python manage.py loaddata menu_seed.json
```

5) Run:
```bash
python manage.py runserver
```

## Admin
```bash
python manage.py createsuperuser
# Admin at http://127.0.0.1:8000/admin/
```

## Notes
- 「リアルタイム」一覧は HTMX の `hx-get` + `hx-trigger="every 5s"` により5秒ごと自動更新です。
- Chart.js（CDN）で日別売上グラフ（最近30日）を表示します。
