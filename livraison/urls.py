from django.urls import path
from . import views
from django.urls import path

app_name = 'livraison'



urlpatterns = [
    # Services
    path('services/creer/', views.creer_service, name='creer_service'),
    path('services/', views.liste_services, name='liste_services'),  
    path('services/modifier/<int:pk>/', views.modifier_service, name='modifier_service'),
     path('marquer-livre/<int:livraison_id>/', views.marquer_livre, name='marquer_livre'),
    path('localisation/<int:livraison_id>/', views.localisation_livreur, name='localisation_livreur'),
    path('localisation/activer/', views.activer_localisation, name='activer_localisation'),




    # Livraisons
    path('livraisons/organiser/', views.organiser_livraison, name='organiser_livraison'),
    path('livraisons/liste/', views.liste_livraisons, name='liste_livraisons'),
     path("maj-localisation/", views.maj_localisation, name="maj_localisation"),
    path("get-localisation/<int:transporteur_id>/", views.get_localisation, name="get_localisation"),
]



