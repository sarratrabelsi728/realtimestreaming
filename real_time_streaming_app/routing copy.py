# real_time_streaming_app/routing.py
from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    # WebSocket pour les stats en temps réel (utilisé par le dashboard)
    re_path(r'ws/stats/$', consumers.StatsConsumer.as_asgi()),
    
    # WebSocket pour les événements (votre ancien code)
    re_path(r'ws/events/$', consumers.EventConsumer.as_asgi()),
]