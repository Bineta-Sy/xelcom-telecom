from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.decorators.http import require_POST
from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.contrib.auth.mixins import UserPassesTestMixin
from users.models import Utilisateur
from produits.models import Produits, Categorie
from produits.forms import CategorieForm
from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from produits.models import Categorie 
from django.contrib.auth import get_user_model
from produits.models import Zone


def is_admin(user):
    return user.is_authenticated and user.is_superuser

from django.db.models import Q

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    query = request.GET.get('query', '')  
    if query:
        all_users = Utilisateur.objects.filter(
            Q(username__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(email__icontains=query)
        ).order_by('last_name', 'first_name')
    else:
        all_users = Utilisateur.objects.all().order_by('last_name', 'first_name')

    # Comptage par role
    total_producteurs = Utilisateur.objects.filter(role="producteur").count()
    total_acheteurs = Utilisateur.objects.filter(role="acheteur").count()
    total_transporteurs = Utilisateur.objects.filter(role="transporteur").count()

    context = {
        'total_users': Utilisateur.objects.count(),
        'all_users': all_users,
        'total_produits': Produits.objects.count(),
        'total_categories': Categorie.objects.count(),
        'total_zones': Zone.objects.count(),   
        'all_categories': Categorie.objects.all().order_by('nom'),
        'query': query,

        # Pour la repartition des utilisateurs
        'total_producteurs': total_producteurs,
        'total_acheteurs': total_acheteurs,
        'total_transporteurs': total_transporteurs,
    }
    return render(request, 'administration/tableau_de_bord.html', context)
#Vu pour les supressions
@require_POST
@login_required
def supprimer_utilisateur(request, user_id):
    User = get_user_model()
    try:
        utilisateur = get_object_or_404(User, id=user_id)
        
        # Empêcher l'utilisateur de se supprimer lui-même (sécurité)
        if request.user.id == utilisateur.id:
            return JsonResponse({"success": False, "error": "Vous ne pouvez pas supprimer votre propre compte."}, status=403)
            
        utilisateur.delete()
        return JsonResponse({"success": True})
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=500)

@require_POST
@login_required
def supprimer_categorie(request, categorie_id):
    try:
        categorie = get_object_or_404(Categorie, id=categorie_id)
        categorie.delete()
        return JsonResponse({"success": True})
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=500)
    


@login_required
def details_utilisateur(request, user_id):
    user = get_object_or_404(Utilisateur, id=user_id)
    context = {
        'user_detail': user
    }
    return render(request, 'administration/details.html', context)


class AdminRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_superuser

class CategorieCreateView(AdminRequiredMixin, CreateView):
    model = Categorie
    form_class = CategorieForm
    template_name = 'administration/creer_categorie.html'
    success_url = reverse_lazy('administration:admin_dashboard')

def modifier_categorie(request, categorie_id):
    categorie = get_object_or_404(Categorie, id=categorie_id)
    if request.method == "POST":
        form = CategorieForm(request.POST, request.FILES, instance=categorie)
        if form.is_valid():
            form.save()
            return redirect('administration:admin_dashboard')
    else:
        form = CategorieForm(instance=categorie)
    return render(request, 'administration/modifier_categorie.html', {'form': form})
#Vue pour ajouter des zones d'activites
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import user_passes_test
from produits.forms import ZoneForm

#Vue pour ajouter zones
def ajouter_zone(request):
    if request.method == 'POST':
        form = ZoneForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('administration:ajouter_zone')  # rester sur la page pour voir la liste mise à jour
    else:
        form = ZoneForm()

    # Récupérer toutes les zones pour les afficher à droite
    zones = Zone.objects.all()

    return render(request, 'administration/ajouter_zone.html', {
        'form': form,
        'zones': zones
    })
#Vue pour modifier zones
def modifier_zone(request, zone_id):
    zone = get_object_or_404(Zone, id=zone_id)
    if request.method == "POST":
        form = ZoneForm(request.POST, instance=zone)
        if form.is_valid():
            form.save()
            return redirect('administration:ajouter_zone')
    else:
        form = ZoneForm(instance=zone)
    return render(request, 'administration/modifier_zones.html', {'form': form, 'zone': zone})

#Vue pour supprimer une zone
def supprimer_zone(request, zone_id):
    zone = get_object_or_404(Zone, id=zone_id)
    zone.delete()
    return redirect('administration:ajouter_zone')


#Vue pour valider les utilisateurs
from django.core.mail import send_mail
from django.conf import settings
from django.shortcuts import get_object_or_404, redirect
from users.models import Utilisateur
from django.http import HttpResponseForbidden


@login_required
def valider_utilisateur(request, user_id):
    user = get_object_or_404(Utilisateur, id=user_id)
    
    if not user.is_active:
        user.is_active = True
        user.save()

        # Envoyer un email à l'utilisateur pour l'informer
        send_mail(
            subject="Votre inscription a été validée",
            message=f"Bonjour {user.first_name},\n\nVotre compte sur notre plateforme a été validé. Vous pouvez maintenant vous connecter.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False
        )
    return redirect('administration:admin_dashboard')

