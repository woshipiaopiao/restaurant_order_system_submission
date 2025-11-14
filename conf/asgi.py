import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from django.urls import path
from orders.consumers import OrdersConsumer

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'conf.settings')

django_asgi_app = get_asgi_application()

application = ProtocolTypeRouter({
    "http": django_asgi_app,
    "websocket": AuthMiddlewareStack(
        URLRouter([
            path("ws/orders/", OrdersConsumer.as_asgi()),
        ])
    ),
})
