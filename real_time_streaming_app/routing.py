# routing.py
from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    # Ce endpoint doit correspondre à ce que ton frontend écoute
    re_path(r'ws/stats/$', consumers.EventConsumer.as_asgi()),
]
