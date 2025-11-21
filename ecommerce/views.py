from django.db.models import Count
from django.shortcuts import render
from users.models import Utilisateur
from produits.models import Produits, Categorie
from django.shortcuts import get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from users.models import Utilisateur
from users.models import Abonnement  
from livraison.models import Service




from django.db.models import Count

from django.db.models import Count, Q
from users.models import Utilisateur, Abonnement, Transporteur
from produits.models import Produits, Categorie

from produits.models import Categorie

from django.db.models import Count
from django.shortcuts import render
from users.models import Utilisateur, Abonnement, Transporteur, Producteur
from produits.models import Produits, Categorie, Zone
from livraison.models import Service

# def accueil(request):
#     # ----------------------
#     # Producteurs actifs
#     # ----------------------
#     producteurs_actifs = Producteur.objects.filter(
#         utilisateur__is_active=True
#     ).annotate(
#         nb_abonnes=Count('utilisateur__abonnes')  # Nombre d'abonnés
#     ).prefetch_related('produits')

#     # ----------------------
#     # Transporteurs actifs et leurs services
#     # ----------------------
#     transporteurs_actifs = Utilisateur.objects.filter(role='transporteur', is_active=True)
#     for transporteur_user in transporteurs_actifs:
#         try:
#             transporteur_obj = transporteur_user.transporteur
#             transporteur_user.services_list = Service.objects.filter(transporteur=transporteur_obj)
#         except Transporteur.DoesNotExist:
#             transporteur_user.services_list = []

#     # ----------------------
#     # Abonnements de l'utilisateur connecté
#     # ----------------------
#     abonnements_ids = set()
#     if request.user.is_authenticated and request.user.role == 'acheteur':
#         # Correction : récupérer les IDs des Producteur liés
#         abonnements_ids = set(
#             request.user.abonnements.values_list('producteur__producteur__id', flat=True)
#         )

#     # ----------------------
#     # Catégories et zones
#     # ----------------------
#     categories = Categorie.objects.all()
#     zones = Zone.objects.all()

#     # ----------------------
#     # Contexte pour le template
#     # ----------------------
#     context = {
#         'producteurs_actifs': producteurs_actifs,
#         'transporteurs_actifs': transporteurs_actifs,
#         'abonnements_ids': abonnements_ids,
#         'categories': categories,
#         'zones': zones,
#         'nb_producteurs': Producteur.objects.count(),
#         'nb_clients': Utilisateur.objects.filter(role='acheteur').count(),
#         'nb_transporteurs': transporteurs_actifs.count(),
#         'nb_produits': Produits.objects.count(),
#         'nb_categories': categories.count(),
#         'nb_abonnes_total': Abonnement.objects.count(),
#     }

#     return render(request, 'home.html', context)
from django.db.models import Count
from django.shortcuts import render
from produits.models import Produits
from users.models import Producteur, Utilisateur
from users.models import Abonnement
from users.models import  Transporteur
from livraison.models import Service
from produits.models import Zone
from produits.models import Categorie

from django.db.models import Count
from django.shortcuts import render
from produits.models import Produits, Categorie, Zone
from users.models import Producteur, Utilisateur, Abonnement, Transporteur
from livraison.models import Service

def accueil(request):
    # ----------------------
    # Total des produits sur la plateforme
    # ----------------------
    total_produits = Produits.objects.count()

    # ----------------------
    # Producteurs actifs avec nombre exact de leurs abonnés et pourcentage de produits
    # ----------------------
    producteurs_actifs = Producteur.objects.filter(
        utilisateur__is_active=True
    ).annotate(
        nb_abonnes=Count('utilisateur__abonnes', distinct=True),  # nombre exact d'abonnés
        nb_produits=Count('produits', distinct=True)
    ).prefetch_related('produits')

    for producteur in producteurs_actifs:
        producteur.pourcentage_produits = (
            (producteur.nb_produits / total_produits * 100) if total_produits > 0 else 0
        )

    # ----------------------
    # Transporteurs actifs et leurs services
    # ----------------------
    transporteurs_actifs = Utilisateur.objects.filter(role='transporteur', is_active=True)
    for transporteur_user in transporteurs_actifs:
        try:
            transporteur_obj = transporteur_user.transporteur
            transporteur_user.services_list = Service.objects.filter(transporteur=transporteur_obj)
        except Transporteur.DoesNotExist:
            transporteur_user.services_list = []

    # ----------------------
    # Abonnements de l'utilisateur connecté (si acheteur)
    # ----------------------
    abonnements_ids = set()
    if request.user.is_authenticated and request.user.role == 'acheteur':
        abonnements_ids = set(
            request.user.abonnements.values_list('producteur__id', flat=True)
        )

    # ----------------------
    # Catégories et zones
    # ----------------------
    categories = Categorie.objects.all()
    zones = Zone.objects.all()

    # ----------------------
    # Contexte pour le template
    # ----------------------
    context = {
        'producteurs_actifs': producteurs_actifs,
        'transporteurs_actifs': transporteurs_actifs,
        'abonnements_ids': abonnements_ids,
        'categories': categories,
        'zones': zones,
        'nb_producteurs': Producteur.objects.count(),
        'nb_clients': Utilisateur.objects.filter(role='acheteur').count(),
        'nb_transporteurs': transporteurs_actifs.count(),
        'nb_produits': total_produits,
        'nb_categories': categories.count(),
        'nb_abonnes_total': Abonnement.objects.count(),
    }

    return render(request, 'home.html', context)
