from django.urls import path
from . import views

app_name = "commandes"

# URLs web
web_urls = [
    path("panier/ajouter/produit/<int:offre_id>/", views.ajouter_au_panier, name="ajouter_au_panier"),
    path('panier/', views.voir_panier, name='voir_panier'),
    path('panier/supprimer/<int:item_id>/', views.supprimer_du_panier, name='supprimer_du_panier'),
    path('panier/vider/', views.vider_panier, name='vider_panier'),
    path('passer_commande/', views.passer_commande, name='passer_commande'),
    path("commande/<int:commande_id>/", views.details_commande, name="details_commande"),
    path('commande/<int:commande_id>/valider/', views.valider_commande, name='valider_commande'),
    path('commande/<int:commande_id>/payer/', views.payer_facture, name='payer_facture'),
    path('commande/<int:commande_id>/verifier/', views.verifier_paiement, name='verifier_paiement'),
    path('panier/modifier/<int:item_id>/', views.modifier_quantite, name='modifier_quantite'),
    path('modifier-quantite/<int:produit_id>/', views.modifier_quantite_produit, name='modifier_quantite_produit'),
    path('mes-commandes/', views.mes_commandes_producteur, name='mes_commandes_producteur'),
    path('commande/<int:commande_id>/annuler/', views.annuler_commande, name='annuler_commande'),
    path('commande/<int:commande_id>/valider/', views.valider_commande, name='valider_commande'),
    path('supprimer/<int:commande_id>/', views.supprimer_ma_commande, name='supprimer_ma_commande'),
]

# ✅ Django attend cette variable
urlpatterns = web_urls
