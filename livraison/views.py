from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import ServiceForm, LivraisonForm
from .models import Service, Livraison
from commandes.models import Commande
from users.models import Transporteur
from django.shortcuts import render, get_object_or_404, redirect
from .models import Service
from .forms import ServiceForm
from django.contrib import messages
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .models import LocalisationTransporteur
from users.models import Utilisateur
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
import json
from .models import LocalisationTransporteur



# -----------------------------
#  SERVICES
# -----------------------------

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import ServiceForm
from .models import Service, Transporteur

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from .forms import ServiceForm
from .models import Service
from users.models import Transporteur

@login_required
def creer_service(request):
    try:
        transporteur = Transporteur.objects.get(utilisateur=request.user)
    except Transporteur.DoesNotExist:
        return redirect('users:profile')

    # Suppression
    if request.method == 'POST' and 'delete_service_id' in request.POST:
        service_id = request.POST.get('delete_service_id')
        service = get_object_or_404(Service, id=service_id, transporteur=transporteur)
        service.delete()
        messages.success(request, "Service supprimé avec succès.")
        return redirect('livraison:creer_service')

    # Création
    if request.method == 'POST' and 'delete_service_id' not in request.POST:
        form = ServiceForm(request.POST)
        if form.is_valid():
            service = form.save(commit=False)
            service.transporteur = transporteur
            service.save()
            messages.success(request, "Service ajouté avec succès.")
            return redirect('livraison:creer_service')
    else:
        form = ServiceForm()

    services = Service.objects.filter(transporteur=transporteur)

    return render(request, 'livraison/service.html', {
        'form': form,
        'services': services
    })

@login_required
def liste_services(request):
    try:
        transporteur = request.user.transporteur
    except AttributeError:
        messages.error(request, "Vous devez être transporteur pour voir vos services.")
        return redirect('users:profile')

    services = Service.objects.filter(transporteur=transporteur)

    if request.method == 'POST':
        form = ServiceForm(request.POST)
        if form.is_valid():
            service = form.save(commit=False)
            service.transporteur = transporteur
            service.save()
            messages.success(request, "Service ajouté avec succès.")
            return redirect('livraison:liste_services')
    else:
        form = ServiceForm()

    return render(request, 'livraison/service.html', {
        'form': form,
        'services': services
    })


def modifier_service(request, pk):
    service = get_object_or_404(Service, pk=pk)
    if request.method == 'POST':
        form = ServiceForm(request.POST, instance=service)
        if form.is_valid():
            form.save()
            messages.success(request, "Service modifié avec succès.")
            return redirect('livraison:liste_services')
    else:
        form = ServiceForm(instance=service)

    return render(request, 'livraison/modifier_service.html', {'form': form})

#Localisation du livreur'
from django.shortcuts import get_object_or_404, render
from .models import Livraison

# livraison/views.py
from django.shortcuts import get_object_or_404, render
from .models import Livraison

def localisation_livreur(request, livraison_id):
    # Récupère la livraison
    livraison = get_object_or_404(Livraison, id=livraison_id)

    # Récupère le transporteur associé à cette livraison
    transporteur = livraison.transporteur  # ⚡ Utiliser le bon champ

    # Récupère la position GPS du transporteur ou de la livraison
    localisation = transporteur.position_gps if hasattr(transporteur, 'position_gps') else livraison.position_gps

    return render(request, 'livraison/localisation.html', {
        'transporteur': transporteur,
        'localisation': localisation
    })


#marquer commande comme livrer
from django.shortcuts import get_object_or_404, redirect
from .models import Livraison

def marquer_livre(request, livraison_id):
    livraison = get_object_or_404(Livraison, id=livraison_id)
    
    # Vérifier que c'est bien une requête POST
    if request.method == 'POST':
        livraison.status_livraison = 'Livrée'
        livraison.save()
    
    # Retour à la page précédente (profil ou commandes)
    return redirect(request.META.get('HTTP_REFERER', '/'))


@csrf_exempt  
@login_required
def maj_localisation(request):
    if request.method == "POST":
        data = json.loads(request.body)
        lat = data.get("latitude")
        lng = data.get("longitude")

        localisation, created = LocalisationTransporteur.objects.get_or_create(
            transporteur=request.user
        )
        localisation.latitude = lat
        localisation.longitude = lng
        localisation.save()

        return JsonResponse({"status": "ok", "latitude": lat, "longitude": lng})

    return JsonResponse({"error": "Méthode non autorisée"}, status=400)

@login_required
def get_localisation(request, transporteur_id):
    try:
        loc = LocalisationTransporteur.objects.get(transporteur_id=transporteur_id)
        return JsonResponse({
            "latitude": loc.latitude,
            "longitude": loc.longitude,
            "updated_at": loc.updated_at.strftime("%Y-%m-%d %H:%M:%S")
        })
    except LocalisationTransporteur.DoesNotExist:
        return JsonResponse({"error": "Transporteur non trouvé"}, status=404)

@login_required
def activer_localisation(request):
    if request.method == 'POST' and request.user.role == 'transporteur':
        lat = request.POST.get('latitude')
        lng = request.POST.get('longitude')

        localisation, created = LocalisationTransporteur.objects.get_or_create(transporteur=request.user)
        localisation.latitude = lat
        localisation.longitude = lng
        localisation.is_active = True
        localisation.save()

        return JsonResponse({'status': 'ok'})
    return JsonResponse({'status': 'error'}, status=400)


# -----------------------------
#  LIVRAISONS
# -----------------------------


from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from commandes.models import Commande
from .models import Livraison
from .forms import LivraisonForm
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.shortcuts import render, redirect
from django.conf import settings
from .forms import LivraisonForm
from .models import Livraison
from commandes.models import Commande


from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.core.mail import send_mail
from django.conf import settings
from .models import Livraison
from commandes.models import Commande
from .forms import LivraisonForm

@login_required
def organiser_livraison(request):
    user = request.user
    commandes_disponibles = Commande.objects.none()

    # Création d'une nouvelle livraison
    if request.method == 'POST':
        form = LivraisonForm(request.POST)
        if form.is_valid():
            livraison = form.save(commit=False)
            if hasattr(user, 'transporteur'):
                livraison.transporteur = user.transporteur
            livraison.save()

            # Notification email au transporteur (si assigné)
            if livraison.transporteur and livraison.transporteur.utilisateur.email:
                send_mail(
                    subject="Nouvelle livraison planifiée",
                    message=f"Bonjour {livraison.transporteur.utilisateur.username},\n\n"
                            f"Une nouvelle livraison (ID: {livraison.id}) a été planifiée. "
                            f"Veuillez vous connecter pour plus de détails.",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[livraison.transporteur.utilisateur.email],
                    fail_silently=True,
                )

            return redirect('livraison:organiser_livraison')
    else:
        form = LivraisonForm()

    # **Filtrage des commandes disponibles selon le rôle**
    if hasattr(user, 'producteur'):
        commandes_disponibles = Commande.objects.filter(
            details__offre_produit__produit__producteur=user.producteur,
            status='Validée',
            livraison__isnull=True
        ).distinct()
    elif hasattr(user, 'acheteur'):
        commandes_disponibles = Commande.objects.filter(
            acheteur=user.acheteur,
            status='Validée',
            livraison__isnull=True
        )
    else:
        commandes_disponibles = Commande.objects.filter(
            status='Validée',
            livraison__isnull=True
        )

    # Mise à jour du queryset du champ commande dans le formulaire
    form.fields['commande'].queryset = commandes_disponibles

    # Pré-remplissage du transporteur si connecté
    if hasattr(user, 'transporteur'):
        form.fields['transporteur'].initial = user.transporteur

    # **Filtrage des livraisons affichées**
    if hasattr(user, 'producteur'):
        livraisons = Livraison.objects.filter(
            commande__details__offre_produit__produit__producteur=user.producteur
        ).select_related('commande', 'transporteur__utilisateur').distinct()
    elif hasattr(user, 'transporteur'):
        livraisons = Livraison.objects.filter(
            transporteur=user.transporteur
        ).select_related('commande', 'transporteur__utilisateur')
    elif hasattr(user, 'acheteur'):
        livraisons = Livraison.objects.filter(
            commande__acheteur=user.acheteur
        ).select_related('commande', 'transporteur__utilisateur')
    else:
        livraisons = Livraison.objects.select_related('commande', 'transporteur__utilisateur').all()

    return render(request, 'livraison/organiser_livraison.html', {
        'form': form,
        'livraisons': livraisons,
        'commandes_disponibles': commandes_disponibles
    })


@login_required
def liste_livraisons(request):
    user = request.user

    if user.role == 'producteur':
        # On récupère toutes les livraisons dont le producteur de l'offre est le user connecté
        livraisons = Livraison.objects.filter(
            commande__details__offre_produit__produit__producteur__utilisateur=user
        ).distinct()
    elif user.role == 'transporteur' and hasattr(user, 'transporteur'):
        # Transporteur : ses livraisons
        livraisons = Livraison.objects.filter(transporteur=user.transporteur)
    elif user.role == 'acheteur':
        # Acheteur : ses commandes
        livraisons = Livraison.objects.filter(commande__acheteur__utilisateur=user)
    else:
        # Admin ou autre : toutes les livraisons
        livraisons = Livraison.objects.all()

    return render(request, 'livraison/liste_livraisons.html', {'livraisons': livraisons})
