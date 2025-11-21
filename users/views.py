from django.shortcuts import render
from django.shortcuts import render, redirect
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView
from .forms import UtilisateurCreationForm, UtilisateurChangeForm, TransporteurProfileForm, ProducteurProfileForm, AcheteurProfileForm
from .models import Utilisateur
from django.shortcuts import get_object_or_404, redirect
from django.http import HttpResponseForbidden
from .models import Utilisateur, Abonnement
from .forms import CustomAuthenticationForm
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseForbidden
from django.views.decorators.http import require_POST
from livraison.models import Livraison



# Create your views here.
from django.http import HttpResponse

def dashboard(request):
    return HttpResponse("Bienvenue dans les utilisateurs")

# Vue pour l'inscription des utilisateurs
from django.core.mail import send_mail
from django.conf import settings

# class UtilisateurRegisterView(CreateView):
#     model = Utilisateur
#     form_class = UtilisateurCreationForm
#     template_name = 'users/creer_compte.html'
#     success_url = reverse_lazy('users:login')

#     def form_valid(self, form):
#         user = form.save(commit=False)
#         user.is_active = False  # Bloquer l'utilisateur jusqu'à validation admin
#         user.save()

#         # Envoyer un email à l'admin automatiqument
#         send_mail(
#             subject="Nouvel utilisateur à valider",
#             message=f"Bonjour!Un nouvel utilisateur s'est inscrit avec l'email {user.email}. Veuillez le verifier pour sa validation.",
#             from_email=settings.DEFAULT_FROM_EMAIL,
#             recipient_list=[settings.ADMIN_EMAIL],  # je l'ai défini dans settings.py
#             fail_silently=False,
#         )
#         return super().form_valid(form)

from django.core.mail import send_mail
from django.conf import settings
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic.edit import CreateView
from .models import Utilisateur
from .forms import UtilisateurCreationForm

class UtilisateurRegisterView(CreateView):
    model = Utilisateur
    form_class = UtilisateurCreationForm
    template_name = 'users/creer_compte.html'
    success_url = reverse_lazy('users:login')

    def form_valid(self, form):
        user = form.save(commit=False)
        user.is_active = False  # L'utilisateur reste inactif jusqu'à validation
        user.save()

        # ---- Envoi d'email à l'administrateur ----
        send_mail(
            subject="Nouvel utilisateur à valider",
            message=(
                f"Bonjour,\n\n"
                f"Un nouvel utilisateur s'est inscrit avec l'email : {user.email}.\n"
                f"Veuillez le vérifier et l'activer dans l'administration du site."
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.ADMIN_EMAIL],  # défini dans settings.py
            fail_silently=False,
        )

        # ---- Redirection si 'next' est présent ----
        next_url = self.request.session.pop('next', None)
        if next_url:
            return redirect(next_url)

        return super().form_valid(form)



# Vue pour la connexion
class UtilisateurLoginView(LoginView):
    template_name = 'users/login.html'
    authentication_form = CustomAuthenticationForm 

    def get_success_url(self):
        return reverse_lazy('users:profile')
# Vue pour la déconnexion
class UtilisateurLogoutView(LogoutView):
    next_page = '/'
    
from django.utils import translation


from .models import Utilisateur  # assure-toi d'importer ton modèle

# @login_required
# def profile_view(request):
#     user = request.user

#     # Activer la langue choisie par l'utilisateur
#     if user.langue:
#         LANGUAGE_SESSION_KEY = "_language"
#         request.session[LANGUAGE_SESSION_KEY] = user.langue
#         translation.activate(user.langue)

#     # Ici on utilise bien le modèle Utilisateur
#     all_users = Utilisateur.objects.exclude(id=user.id)

#     context = {
#         'user': user,
#         'all_users': all_users,
#     }
#     return render(request, 'users/profil.html', context)

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import translation
from users.models import Utilisateur
from commandes.models import Commande

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import translation
from datetime import datetime
from .models import Utilisateur, Abonnement
from livraison.models import Livraison

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import translation
from datetime import datetime



from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import translation
from datetime import datetime
from users.models import Utilisateur, Abonnement
from commandes.models import Commande
from livraison.models import Livraison

@login_required
def profile_view(request):
    user = request.user

    # Activer la langue choisie par l'utilisateur
    if user.langue:
        LANGUAGE_SESSION_KEY = "_language"
        request.session[LANGUAGE_SESSION_KEY] = user.langue
        translation.activate(user.langue)

    role = user.role
    admins = Utilisateur.objects.filter(role='admin', is_active=True)

    # Initialisation des graphiques par défaut
    labels_jour = ['Lun', 'Mar', 'Mer', 'Jeu', 'Ven', 'Sam', 'Dim']
    data_jour = [0]*7

    labels_mois = ['Jan', 'Fév', 'Mar', 'Avr', 'Mai', 'Juin', 'Juil', 'Aoû', 'Sep', 'Oct', 'Nov', 'Déc']
    data_mois = [0]*12

    labels_annee = [datetime.now().year - i for i in reversed(range(5))]
    data_annee = [0]*5

    labels_abonnes = labels_mois
    data_abonnes = [0]*12

    # Graphique multi
    labels_multi = labels_jour + labels_mois + [str(y) for y in labels_annee]
    data_jour_full = [0]*len(labels_multi)
    data_mois_full = [0]*len(labels_multi)
    data_annee_full = [0]*len(labels_multi)

    # Gestion des contacts pour la messagerie
    if role == 'admin':
        all_users = Utilisateur.objects.filter(is_active=True).exclude(id=user.id)
    elif role == 'producteur':
        abonnes_ids = Abonnement.objects.filter(
            producteur=user,
            bloque=False
        ).values_list('acheteur_id', flat=True)
        abonnes = Utilisateur.objects.filter(id__in=abonnes_ids, is_active=True)
        transporteurs = Utilisateur.objects.filter(role='transporteur', is_active=True)
        all_users = (abonnes | transporteurs | admins).distinct()
    elif role == 'acheteur':
        abonnements_ids = Abonnement.objects.filter(
            acheteur=user,
            bloque=False
        ).values_list('producteur_id', flat=True)
        producteurs = Utilisateur.objects.filter(id__in=abonnements_ids, is_active=True)
        all_users = (producteurs | admins).distinct()
    elif role == 'transporteur':
        all_users = Utilisateur.objects.filter(is_active=True).exclude(id=user.id)
        livraisons = (
            Livraison.objects.filter(transporteur=user.transporteur).order_by('-date_deb')
            if hasattr(user, 'transporteur') else Livraison.objects.none()
        )
    else:
        all_users = admins
        livraisons = None

    all_users = all_users.order_by('first_name')

    # Gestion des commandes selon le rôle
    commandes = None
    if role == 'producteur' and hasattr(user, 'producteur'):
        producteur = user.producteur
        commandes = Commande.objects.filter(
            details__offre_produit__produit__producteur=producteur
        ).distinct()
    elif role == 'acheteur' and hasattr(user, 'acheteur'):
        commandes = Commande.objects.filter(
            acheteur=user.acheteur
        ).order_by('-date_cmd')

    # Mise à jour des données graphiques si producteur
    if role == 'producteur' and commandes and commandes.exists():
        # Commandes par jour
        data_jour = [commandes.filter(date_cmd__week_day=i+2 if i<6 else 1).count() for i in range(7)]
        # Commandes par mois
        data_mois = [commandes.filter(date_cmd__month=i+1).count() for i in range(12)]
        # Commandes par année
        current_year = datetime.now().year
        data_annee = [commandes.filter(date_cmd__year=current_year - i).count() for i in reversed(range(5))]
        # Abonnés par mois
        abonnes_ids = Abonnement.objects.filter(producteur=user, bloque=False).values_list('acheteur_id', flat=True)
        data_abonnes = [Utilisateur.objects.filter(id__in=abonnes_ids, date_joined__month=i+1).count() for i in range(12)]

        # Graphique multi
        labels_multi = labels_jour + labels_mois + [str(y) for y in labels_annee]
        data_jour_full = data_jour + [0]*(len(labels_multi)-len(data_jour))
        data_mois_full = [0]*len(labels_jour) + data_mois + [0]*len(labels_annee)
        data_annee_full = [0]*(len(labels_jour)+len(labels_mois)) + data_annee

    context = {
        'user': user,
        'all_users': all_users,
        'commandes': commandes,
        'livraisons': livraisons if role == 'transporteur' else None,
        # Graphiques
        'labels_jour': labels_jour,
        'data_jour': data_jour,
        'labels_mois': labels_mois,
        'data_mois': data_mois,
        'labels_annee': labels_annee,
        'data_annee': data_annee,
        'labels_abonnes': labels_abonnes,
        'data_abonnes': data_abonnes,
        'labels_multi': labels_multi,
        'data_jour_full': data_jour_full,
        'data_mois_full': data_mois_full,
        'data_annee_full': data_annee_full,
    }

    return render(request, 'users/profil.html', context)

# Vue pour mettre à jour le profil de l'utilisateur
@login_required
def profile_update_view(request):
    user = request.user
    if request.method == 'POST':
        user_form = UtilisateurChangeForm(request.POST, request.FILES, instance=user)
        profile_form = None
        if user.role == 'transporteur' and hasattr(user, 'transporteur'):
            profile_form = TransporteurProfileForm(request.POST, instance=user.transporteur)
        elif user.role == 'producteur' and hasattr(user, 'producteur'):
            profile_form = ProducteurProfileForm(request.POST, instance=user.producteur)
        elif user.role == 'acheteur' and hasattr(user, 'acheteur'):
            profile_form = AcheteurProfileForm(request.POST, instance=user.acheteur)
            
        if user_form.is_valid() and (profile_form is None or profile_form.is_valid()):
            user_form.save()
            if profile_form:
                profile_form.save()
            return redirect('users:profile')
    else:
        user_form = UtilisateurChangeForm(instance=user)
        profile_form = None
        if user.role == 'transporteur' and hasattr(user, 'transporteur'):
            profile_form = TransporteurProfileForm(instance=user.transporteur)
        elif user.role == 'producteur' and hasattr(user, 'producteur'):
            profile_form = ProducteurProfileForm(instance=user.producteur)
        elif user.role == 'acheteur' and hasattr(user, 'acheteur'):
            profile_form = AcheteurProfileForm(instance=user.acheteur)
            
    context = {
        'user_form': user_form,
        'profile_form': profile_form
    }
    return render(request, 'users/modifier_profil.html', context)
#Vue pour les details des utilisateurs
from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from .models import Utilisateur 

def details_utilisateur(request, user_id):
    user = get_object_or_404(Utilisateur, id=user_id)
    data = {
        "username": user.username,
        "role": user.role,
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "date_joined": user.date_joined.strftime("%d/%m/%Y %H:%M"),
        "is_active": user.is_active,
    }
    return JsonResponse(data)
#Vue pour la gestion des abonnement entre achteur et producteurs

from django.http import JsonResponse, HttpResponseForbidden
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from users.models import Abonnement, Producteur

@require_POST
@login_required
def toggle_abonnement(request, producteur_id):
    if request.user.role != 'acheteur':
        return HttpResponseForbidden("Accès refusé.")

    try:
        producteur_obj = Producteur.objects.get(id=producteur_id)
        producteur_utilisateur = producteur_obj.utilisateur
    except Producteur.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Producteur introuvable'})

    acheteur = request.user

    abonnement, created = Abonnement.objects.get_or_create(
        acheteur=acheteur,
        producteur=producteur_utilisateur
    )
    if not created:
        abonnement.delete()
        return JsonResponse({'status': 'unsubscribed'})

    return JsonResponse({'status': 'subscribed'})

#Vue pour qu'un producteur gere ses abonnes
@login_required
def mes_abonnes(request):
    user = request.user
    if user.role != 'producteur':
        return redirect('home')  

    abonnements = Abonnement.objects.filter(producteur=user).select_related('acheteur')

    context = {
        'abonnements': abonnements,
    }
    return render(request, 'users/mes_abonnes.html', context)

@login_required
def toggle_blocage_abonne(request, abonnement_id):
    user = request.user
    if user.role != 'producteur':
        return redirect('home')

    abonnement = get_object_or_404(Abonnement, id=abonnement_id, producteur=user)

    abonnement.bloque = not abonnement.bloque
    abonnement.save()

    return redirect('users:mes_abonnes')
#Statistiques de producteurs
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from commandes.models import Commande
from users.models import Abonnement
from django.db.models import Count
from django.db.models.functions import TruncDate
from collections import defaultdict
from datetime import timedelta

@login_required
def statistiques(request):
    user = request.user
    if not hasattr(user, 'producteur'):
        return render(request, 'users/statistiques.html', {})

    producteur = user.producteur

    # --- Commandes (même logique que précédemment) ---
    commandes = Commande.objects.filter(details__offre_produit__produit__producteur=producteur).distinct()

    commandes_par_jour = commandes.extra({'jour': "date(date_cmd)"}).values('jour').annotate(count=Count('id')).order_by('jour')
    labels_jour = [c['jour'] for c in commandes_par_jour]
    data_jour = [c['count'] for c in commandes_par_jour]

    commandes_par_mois = commandes.extra({'mois': "strftime('%%Y-%%m', date_cmd)"}).values('mois').annotate(count=Count('id')).order_by('mois')
    labels_mois = [c['mois'] for c in commandes_par_mois]
    data_mois = [c['count'] for c in commandes_par_mois]

    commandes_par_annee = commandes.extra({'annee': "strftime('%%Y', date_cmd)"}).values('annee').annotate(count=Count('id')).order_by('annee')
    labels_annee = [c['annee'] for c in commandes_par_annee]
    data_annee = [c['count'] for c in commandes_par_annee]

    # --- Abonnés cumulés ---
    abonnements = Abonnement.objects.filter(producteur=user).annotate(jour=TruncDate('date_abonnement')).order_by('jour')

    cumul = []
    labels_abonnes = []
    total = 0
    current_day = None
    for abo in abonnements:
        if current_day != abo.jour:
            current_day = abo.jour
            labels_abonnes.append(str(current_day))
            total += 1
            cumul.append(total)
        else:
            total += 1
            cumul[-1] = total

    context = {
        'labels_jour': labels_jour,
        'data_jour': data_jour,
        'labels_mois': labels_mois,
        'data_mois': data_mois,
        'labels_annee': labels_annee,
        'data_annee': data_annee,
        'labels_abonnes': labels_abonnes,
        'data_abonnes': cumul,
    }

    return render(request, 'users/statistiques.html', context)
from django.shortcuts import render
#############Vue pour statistique de la plateforme
from django.shortcuts import render
from django.db.models import Count
from django.db.models.functions import TruncDay, TruncMonth
from django.utils import timezone
from commandes.models import Commande
from users.models import Utilisateur

def apropos(request):
    now = timezone.now()
    year = now.year
    month = now.month

    # --- Commandes par jour (mois courant) ---
    cmds_day_qs = (
        Commande.objects.filter(date_cmd__year=year, date_cmd__month=month)
        .annotate(day=TruncDay('date_cmd'))
        .values('day')
        .annotate(total=Count('id'))
        .order_by('day')
    )
    days = list(range(1, 32))
    cmds_day_dict = {row['day'].day: row['total'] for row in cmds_day_qs}
    cmds_day_data = [cmds_day_dict.get(d, 0) for d in days]
    day_labels = [str(d) for d in days]

    # --- Commandes par mois (année courante) ---
    cmds_month_qs = (
        Commande.objects.filter(date_cmd__year=year)
        .annotate(month=TruncMonth('date_cmd'))
        .values('month')
        .annotate(total=Count('id'))
        .order_by('month')
    )
    months = list(range(1, 13))
    cmds_month_dict = {row['month'].month: row['total'] for row in cmds_month_qs}
    cmds_month_data = [cmds_month_dict.get(m, 0) for m in months]
    month_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    # --- Abonnés par mois ---
    abonnes_qs = (
        Utilisateur.objects.filter(role='acheteur')
        .annotate(month=TruncMonth('date_joined'))
        .values('month')
        .annotate(total=Count('id'))
        .order_by('month')
    )
    abonnes_dict = {row['month'].month: row['total'] for row in abonnes_qs}
    abonnes_data = [abonnes_dict.get(m, 0) for m in months]

    return render(request, "users/A_propos.html", {
        "day_labels": day_labels,
        "cmds_day_data": cmds_day_data,
        "month_labels": month_labels,
        "cmds_month_data": cmds_month_data,
        "abonnes_data": abonnes_data,
    })
