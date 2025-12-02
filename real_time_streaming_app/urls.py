# real_time_streaming_app/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # Dashboard principal
    path('', views.dashboard, name='dashboard'),       # accès via /
    path('dashboard/', views.dashboard, name='dashboard_page'),  # accès via /dashboard/
    
    # API Stats
    path('api/stats/', views.stats, name='get_stats'),
    
    # Créer un événement
    path('api/events/create/', views.create_event, name='create_event'),
    
    # Test connexion
    path('api/test/', views.test_connection, name='test_connection'),
]
