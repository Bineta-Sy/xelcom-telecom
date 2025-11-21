from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views


app_name = 'administration'



# URL patterns classiques + router
urlpatterns = [
    # URLs classiques
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('categories/modifier/<int:categorie_id>/', views.modifier_categorie, name='modifier_categorie'),
    path('categories/creer/', views.CategorieCreateView.as_view(), name='creer_categorie'),
    path('categories/supprimer/<int:categorie_id>/', views.supprimer_categorie, name='supprimer_categorie'),
    path('utilisateurs/details/<int:user_id>/', views.details_utilisateur, name='details_utilisateur'),
    path('supprimer-utilisateur/<int:user_id>/', views.supprimer_utilisateur, name='supprimer_utilisateur'),
    path('valider-utilisateur/<int:user_id>/', views.valider_utilisateur, name='valider_utilisateur'),
    path('zone/ajouter/', views.ajouter_zone, name='ajouter_zone'),
    path('zone/modifier/<int:zone_id>/', views.modifier_zone, name='modifier_zone'),
    path('zone/supprimer/<int:zone_id>/', views.supprimer_zone, name='supprimer_zone'),

]
