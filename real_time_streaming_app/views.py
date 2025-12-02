# real_time_streaming_app/views.py
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from clickhouse_driver import Client
import json
from datetime import datetime

def get_clickhouse_client():
    """Connexion à ClickHouse"""
    return Client(
        host='localhost',
        port=9000,
        user='default',
        password='mysecretpassword',
        database='default'
    )

def dashboard(request):
    """Vue principale du dashboard"""
    return render(request, 'dashboard.html')

def stats(request):
    """API pour récupérer toutes les statistiques"""
    try:
        client = get_clickhouse_client()
        
        # 1. Total des événements
        total = client.execute("SELECT COUNT(*) FROM events")[0][0]
        
        # 2. Statistiques par type d'événement
        result = client.execute("SELECT event_type, COUNT(*) FROM events GROUP BY event_type")
        stats_by_type = {row[0]: row[1] for row in result}
        
        # 3. Événements récents (dernières 24h)
        recent = client.execute("""
            SELECT event_type, COUNT(*) 
            FROM events 
            WHERE event_time >= now() - INTERVAL 24 HOUR 
            GROUP BY event_type
        """)
        recent_stats = {row[0]: row[1] for row in recent}
        
        # 4. Événements par heure (dernières 24h)
        hourly = client.execute("""
            SELECT 
                toHour(event_time) as hour,
                COUNT(*) as count
            FROM events
            WHERE event_time >= now() - INTERVAL 24 HOUR
            GROUP BY hour
            ORDER BY hour
        """)
        hourly_stats = [{"hour": row[0], "count": row[1]} for row in hourly]
        
        # 5. Derniers événements
        last_events = client.execute("""
            SELECT event_id, event_type, user_id, event_time, properties 
            FROM events 
            ORDER BY event_time DESC 
            LIMIT 10
        """)
        
        events_list = []
        for row in last_events:
            events_list.append({
                "event_id": row[0],
                "event_type": row[1],
                "user_id": row[2],
                "event_time": row[3].strftime("%Y-%m-%d %H:%M:%S"),
                "properties": row[4]
            })
        
        # 6. Utilisateurs uniques
        unique_users = client.execute("SELECT COUNT(DISTINCT user_id) FROM events")[0][0]
        
        return JsonResponse({
            "status": "success",
            "stats": {
                "total": total,
                "by_type": stats_by_type,
                "recent": recent_stats,
                "hourly": hourly_stats,
                "last_events": events_list,
                "unique_users": unique_users
            }
        })
        
    except Exception as e:
        return JsonResponse({
            "status": "error",
            "message": str(e)
        }, status=500)

@csrf_exempt
def create_event(request):
    """API pour créer un nouvel événement"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            client = get_clickhouse_client()
            
            event_id = data.get('event_id', int(datetime.now().timestamp()))
            event_type = data.get('event_type', 'unknown')
            user_id = data.get('user_id', 0)
            properties = data.get('properties', '{}')
            
            client.execute(
                'INSERT INTO events (event_id, event_type, user_id, event_time, properties) VALUES',
                [(event_id, event_type, user_id, datetime.now(), properties)]
            )
            
            return JsonResponse({
                "status": "success",
                "message": "Event created successfully",
                "event": {
                    "event_id": event_id,
                    "event_type": event_type,
                    "user_id": user_id
                }
            })
            
        except Exception as e:
            return JsonResponse({
                "status": "error",
                "message": str(e)
            }, status=500)
    
    return JsonResponse({
        "status": "error",
        "message": "Only POST method allowed"
    }, status=405)

def test_connection(request):
    """Test la connexion à ClickHouse"""
    try:
        client = get_clickhouse_client()
        result = client.execute("SELECT version()")
        count = client.execute("SELECT COUNT(*) FROM events")[0][0]
        
        return JsonResponse({
            "status": "success",
            "clickhouse_version": result[0][0],
            "total_events": count,
            "message": "ClickHouse connection successful ✅"
        })
    except Exception as e:
        return JsonResponse({
            "status": "error",
            "message": str(e)
        }, status=500)