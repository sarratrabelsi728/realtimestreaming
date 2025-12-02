#!/usr/bin/env python3
"""
Script pour envoyer des événements de test au dashboard
Usage: python send_event.py
"""
import requests
import time
import random
import json

API_URL = "http://127.0.0.1:8000/api/events/create/"

# Types d'événements
EVENT_TYPES = {
    'click': {
        'weight': 40,
        'properties': lambda: {
            'button': random.choice(['signup', 'login', 'buy', 'share', 'like']),
            'page': random.choice(['/home', '/product', '/about', '/contact'])
        }
    },
    'page_view': {
        'weight': 30,
        'properties': lambda: {
            'url': random.choice(['/home', '/products', '/blog', '/contact', '/about']),
            'duration': random.randint(5, 120),
            'referrer': random.choice(['google', 'direct', 'facebook', 'twitter'])
        }
    },
    'login': {
        'weight': 10,
        'properties': lambda: {
            'method': random.choice(['email', 'google', 'facebook']),
            'device': random.choice(['mobile', 'desktop', 'tablet']),
            'ip': f"192.168.1.{random.randint(1, 255)}"
        }
    },
    'logout': {
        'weight': 8,
        'properties': lambda: {
            'session_duration': random.randint(60, 3600),
            'device': random.choice(['mobile', 'desktop', 'tablet'])
        }
    },
    'purchase': {
        'weight': 12,
        'properties': lambda: {
            'product_id': random.randint(1000, 9999),
            'amount': round(random.uniform(10.0, 500.0), 2),
            'currency': 'EUR',
            'payment_method': random.choice(['card', 'paypal', 'crypto'])
        }
    }
}

def get_random_event_type():
    """Sélectionne un type d'événement aléatoire basé sur les poids"""
    types = list(EVENT_TYPES.keys())
    weights = [EVENT_TYPES[t]['weight'] for t in types]
    return random.choices(types, weights=weights)[0]

def send_event(event_type=None, user_id=None):
    """Envoie un événement au serveur Django"""
    if event_type is None:
        event_type = get_random_event_type()
    
    if user_id is None:
        user_id = random.randint(1, 50)
    
    # Générer les propriétés
    properties = EVENT_TYPES[event_type]['properties']()
    
    # Préparer les données
    data = {
        'event_type': event_type,
        'user_id': user_id,
        'properties': json.dumps(properties)
    }
    
    try:
        response = requests.post(API_URL, json=data, timeout=5)
        
        if response.status_code == 200:
            result = response.json()
            if result['status'] == 'success':
                icon = {
                    'click': '🖱️',
                    'login': '🔓',
                    'logout': '🔒',
                    'page_view': '👁️',
                    'purchase': '🛒'
                }.get(event_type, '⚡')
                
                print(f"{icon} {event_type:12} | User {user_id:3} | {json.dumps(properties)[:50]}")
                return True
        
        print(f"❌ Erreur: {response.status_code} - {response.text}")
        return False
        
    except requests.exceptions.ConnectionError:
        print("❌ Erreur: Impossible de se connecter au serveur Django")
        print("💡 Assurez-vous que le serveur tourne sur http://127.0.0.1:8000/")
        return False
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

def continuous_mode():
    """Mode continu - envoie des événements toutes les 0.5 secondes"""
    print("\n🔄 MODE CONTINU - Envoi d'événements...")
    print("   (Ctrl+C pour arrêter)\n")
    
    count = 0
    try:
        while True:
            if send_event():
                count += 1
            time.sleep(0.5)
    except KeyboardInterrupt:
        print(f"\n\n✅ {count} événements envoyés avec succès")

def burst_mode(num_events=20):
    """Mode rafale - envoie un nombre défini d'événements rapidement"""
    print(f"\n⚡ MODE RAFALE - Envoi de {num_events} événements...\n")
    
    success_count = 0
    for i in range(num_events):
        if send_event():
            success_count += 1
        time.sleep(0.1)
    
    print(f"\n✅ {success_count}/{num_events} événements envoyés")

def interactive_mode():
    """Mode interactif - choisir manuellement le type d'événement"""
    print("\n🎯 MODE INTERACTIF\n")
    
    while True:
        print("\nTypes disponibles:")
        for i, event_type in enumerate(EVENT_TYPES.keys(), 1):
            print(f"  {i}. {event_type}")
        print("  0. Retour au menu")
        
        choice = input("\nChoisissez un type (0-5): ")
        
        if choice == '0':
            break
        
        try:
            idx = int(choice) - 1
            event_type = list(EVENT_TYPES.keys())[idx]
            user_id = input("User ID (ou Entrée pour aléatoire): ")
            user_id = int(user_id) if user_id else None
            
            send_event(event_type, user_id)
            
        except (ValueError, IndexError):
            print("❌ Choix invalide")

def main():
    print("=" * 70)
    print("🚀 GÉNÉRATEUR D'ÉVÉNEMENTS - Dashboard Analytics")
    print("=" * 70)
    
    # Test de connexion
    try:
        response = requests.get("http://127.0.0.1:8000/api/test/", timeout=5)
        if response.status_code == 200:
            print("✅ Connexion au serveur Django réussie")
        else:
            print("⚠️  Serveur accessible mais erreur de réponse")
    except:
        print("❌ Impossible de se connecter au serveur Django")
        print("💡 Lancez d'abord: daphne -b 0.0.0.0 -p 8000 real_time_streaming.asgi:application")
        return
    
    while True:
        print("\n" + "=" * 70)
        print("📋 MENU PRINCIPAL")
        print("=" * 70)
        print("\n1. 🔄 Mode Continu (envoi automatique)")
        print("2. ⚡ Mode Rafale (20 événements)")
        print("3. 🎯 Mode Interactif (choisir le type)")
        print("4. 🎲 Envoyer 1 événement aléatoire")
        print("0. ❌ Quitter")
        
        choice = input("\n👉 Votre choix: ")
        
        if choice == '1':
            continuous_mode()
        elif choice == '2':
            burst_mode()
        elif choice == '3':
            interactive_mode()
        elif choice == '4':
            send_event()
        elif choice == '0':
            print("\n👋 Au revoir!\n")
            break
        else:
            print("❌ Choix invalide")

if __name__ == "__main__":
    main()