from django.urls import path
from . import views
from .views import (
    UtilisateurLoginView, 
    UtilisateurRegisterView, UtilisateurLogoutView,
  
)
from rest_framework_simplejwt.views import TokenRefreshView



app_name = 'users'


# 🔹 URL patterns
urlpatterns = [
    # Pages classiques / web
    path('', views.dashboard, name='dashboard'),
     path('inscription/', UtilisateurRegisterView.as_view(), name='register'),
    path('connexion/', UtilisateurLoginView.as_view(), name='login'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('deconnexion/', UtilisateurLogoutView.as_view(), name='logout'),
    path('profil/', views.profile_view, name='profile'),
    path('profil/modifier/', views.profile_update_view, name='modifier_profil'),
    path('details/<int:user_id>/', views.details_utilisateur, name='details_utilisateur'),
    path('toggle_abonnement/<int:producteur_id>/', views.toggle_abonnement, name='toggle_abonnement'),
    path('mes-abonnes/', views.mes_abonnes, name='mes_abonnes'),
    path('toggle-blocage-abonne/<int:abonnement_id>/', views.toggle_blocage_abonne, name='toggle_blocage_abonne'),
    path('statistiques/', views.statistiques, name='statistiques'),
    path('a-propos/', views.apropos, name='a_propos'),

]
