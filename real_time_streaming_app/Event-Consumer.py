# consumers.py
import json
from channels.generic.websocket import AsyncWebsocketConsumer

class EventConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.accept()  # accepte la connexion WebSocket

    async def disconnect(self, close_code):
        pass  # ici tu peux nettoyer si nécessaire

    async def receive(self, text_data):
        # Si le frontend envoie des messages
        data = json.loads(text_data)
        await self.send(text_data=json.dumps({
            "message": f"Reçu: {data}"
        }))

    async def send_event(self, event):
        # Fonction pour envoyer un événement au frontend
        await self.send(text_data=json.dumps(event))
