import json
from channels.generic.websocket import AsyncWebsocketConsumer
from clickhouse_driver import Client
from kafka import KafkaConsumer
from datetime import datetime
import asyncio

def get_clickhouse_client():
    return Client(
        host='localhost',
        user='default',
        password='mysecretpassword',
        database='default'
    )

class EventConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.accept()
        print("✅ WebSocket connecté")
        
        # Envoyer les stats toutes les 2 secondes
        asyncio.create_task(self.send_stats_periodically())
    
    async def disconnect(self, close_code):
        print("❌ WebSocket déconnecté")
    
    async def send_stats_periodically(self):
        while True:
            try:
                # Récupérer les stats depuis ClickHouse
                client = get_clickhouse_client()
                result = client.execute("SELECT event_type, COUNT(*) FROM events GROUP BY event_type")
                data = {row[0]: row[1] for row in result}
                
                # Envoyer au client WebSocket
                await self.send(text_data=json.dumps(data))
                print(f"📤 Stats envoyées: {data}")
                
            except Exception as e:
                print(f"❌ Erreur: {e}")
            
            await asyncio.sleep(2)