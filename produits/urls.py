from django.urls import path
from . import views

app_name = "produits"

# 🔹 Routes classiques pour le site web
web_urlpatterns = [
    path('', views.dashboard, name='dashboard'), 
    path('categorie/<int:category_id>/', views.produits_par_categorie, name='produits_par_categorie'),  
    path('ajouter/', views.ajouter_produit, name='ajouter_produit'),
    path('<int:produit_id>/', views.detail_produit, name='detail'),
    path('offre/ajouter/<int:produit_id>/', views.ajouter_offre, name='ajouter_offre'),
    path('offre/modifier/<int:offre_id>/', views.modifier_offre, name='modifier_offre'),
    path('offre/supprimer/<int:offre_id>/', views.supprimer_offre, name='supprimer_offre'),
    path('liste/', views.liste_produits, name='liste_produits'),  
    path('categories/', views.liste_categories_avec_produits, name='liste_categories_avec_produits'),
    path('modifier-quantite/<int:produit_id>/', views.modifier_quantite_produit, name='modifier_quantite_produit'),
    path('noter/<int:produit_id>/', views.noter_produit, name='noter_produit'),
    path('gestion-stock/', views.gestion_stock, name='gestion_stock'),
    path('recherche/', views.recherche_produits, name='recherche_produits'),
    path('mes-produits/', views.liste_produits_par_producteur, name='liste_produits_par_producteur'),
    path('a_valider/', views.produits_a_valider, name='produits_a_valider'),
    path('valider/<int:produit_id>/', views.valider_produit, name='valider_produit'),
]



# 🔹 Combiner les deux
urlpatterns = web_urlpatterns 
