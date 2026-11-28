import os
from channels.routing import ProtocolTypeRouter, URLRouter
from django.core.asgi import get_asgi_application
from django.urls import path
from orders.consumers import KitchenConsumer

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "kds.settings")

application = ProtocolTypeRouter(
    {
        "http": get_asgi_application(),
        "websocket": URLRouter(
            [path("ws/kds/<str:branch>/", KitchenConsumer.as_asgi())]
        ),
    }
)
