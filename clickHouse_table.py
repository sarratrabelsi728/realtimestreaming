#!/usr/bin/env python3
# clickhouse_table.py - Script de configuration et test
from clickhouse_driver import Client
from datetime import datetime
import random

# Connexion à ClickHouse (Docker)
def get_client():
    return Client(
        host='localhost',
        port=9000,
        user='default',
        password='mysecretpassword',
        database='default'
    )

# Création de la table events si elle n'existe pas
def create_table():
    client = get_client()
    print("📦 Création de la table 'events'...")
    
    client.execute('''
    CREATE TABLE IF NOT EXISTS events
    (
        event_id UInt64,
        event_type String,
        user_id UInt64,
        event_time DateTime DEFAULT now(),
        properties String
    )
    ENGINE = MergeTree()
    ORDER BY event_time;
    ''')
    print("✅ Table créée avec succès")

# Fonction pour insérer un événement
def insert_event(event_id, event_type, user_id, properties):
    client = get_client()
    client.execute(
        'INSERT INTO events (event_id, event_type, user_id, event_time, properties) VALUES',
        [(event_id, event_type, user_id, datetime.now(), properties)]
    )
    print(f"✅ Événement {event_id} inséré: {event_type}")

# Fonction pour récupérer tous les événements
def get_events():
    client = get_client()
    return client.execute('SELECT * FROM events ORDER BY event_time DESC LIMIT 20')

# Insérer des données de test avec différents types d'actions
def insert_sample_data(count=50):
    print(f"\n🎲 Insertion de {count} événements de test...")
    
    event_types = ['click', 'login', 'logout', 'page_view', 'purchase']
    user_ids = list(range(1, 21))  # 20 utilisateurs
    
    for i in range(count):
        event_id = i + 1
        event_type = random.choice(event_types)
        user_id = random.choice(user_ids)
        
        # Propriétés différentes selon le type
        if event_type == 'click':
            properties = f'{{"button": "btn_{random.randint(1,5)}", "page": "/home"}}'
        elif event_type == 'page_view':
            properties = f'{{"url": "/page{random.randint(1,10)}", "duration": {random.randint(5,120)}}}'
        elif event_type == 'purchase':
            properties = f'{{"product_id": {random.randint(100,999)}, "amount": {random.randint(10,500)}}}'
        elif event_type in ['login', 'logout']:
            properties = f'{{"ip": "192.168.1.{random.randint(1,255)}", "device": "mobile"}}'
        else:
            properties = '{}'
        
        insert_event(event_id, event_type, user_id, properties)
    
    print(f"✅ {count} événements insérés")

# Afficher les statistiques
def display_stats():
    client = get_client()
    
    print("\n📊 STATISTIQUES ACTUELLES")
    print("=" * 60)
    
    # Total
    total = client.execute("SELECT COUNT(*) FROM events")[0][0]
    print(f"   Total événements: {total}")
    
    # Par type
    print("\n   📈 Par type d'événement:")
    by_type = client.execute("""
        SELECT event_type, COUNT(*) as count 
        FROM events 
        GROUP BY event_type 
        ORDER BY count DESC
    """)
    for row in by_type:
        print(f"      {row[0]:12} : {row[1]:4} événements")
    
    # Utilisateurs uniques
    unique_users = client.execute("SELECT COUNT(DISTINCT user_id) FROM events")[0][0]
    print(f"\n   👥 Utilisateurs uniques: {unique_users}")
    
    # Derniers événements
    print("\n   🕐 5 derniers événements:")
    last = client.execute("""
        SELECT event_type, user_id, event_time 
        FROM events 
        ORDER BY event_time DESC 
        LIMIT 5
    """)
    for row in last:
        print(f"      {row[0]:12} | User {row[1]:3} | {row[2]}")

# Menu principal
def main():
    print("=" * 60)
    print("🚀 CLICKHOUSE - GESTION DES ÉVÉNEMENTS")
    print("=" * 60)
    
    try:
        # Tester la connexion
        client = get_client()
        version = client.execute("SELECT version()")[0][0]
        print(f"✅ Connecté à ClickHouse v{version}")
        
        # Créer la table
        create_table()
        
        # Vérifier si des données existent
        count = client.execute("SELECT COUNT(*) FROM events")[0][0]
        
        if count == 0:
            print("\n⚠️  Aucune donnée trouvée dans la table")
            response = input("Voulez-vous insérer des données de test ? (o/n): ")
            if response.lower() in ['o', 'oui', 'y', 'yes']:
                num = input("Combien d'événements ? (défaut: 50): ")
                num = int(num) if num.isdigit() else 50
                insert_sample_data(num)
        
        # Afficher les stats
        display_stats()
        
        print("\n" + "=" * 60)
        print("✅ Configuration terminée !")
        print("=" * 60)
        print("\n💡 Prochaines étapes:")
        print("   1. Lancez Django: daphne -b 0.0.0.0 -p 8000 real_time_streaming.asgi:application")
        print("   2. Ouvrez: http://127.0.0.1:8000/")
        print("   3. Testez l'API: http://127.0.0.1:8000/api/stats/")
        print()
        
    except Exception as e:
        print(f"\n❌ ERREUR: {e}")
        print("\n💡 Vérifiez que:")
        print("   - Docker ClickHouse est lancé")
        print("   - Port 9000 est accessible")
        print("   - Les credentials sont corrects")

if __name__ == "__main__":
    main()