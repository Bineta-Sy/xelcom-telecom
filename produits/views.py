from django.shortcuts import render
from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import render, redirect
from .models import Produits, Categorie, Zone, Image
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import get_user_model
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Produits, Image
from .forms import ProduitForm

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import ProduitForm
from .models import Produits, Image
from produits.models import Produits
from produits.models import OffreProduit
# Create your views here.
from django.http import HttpResponse

def dashboard(request):
    return HttpResponse("Bienvenue dans les produits")

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model

from .forms import ProduitForm
from .models import Image

@login_required
def ajouter_produit(request):
    user = request.user

    # Vérification que l'utilisateur est producteur
    if not hasattr(user, 'producteur'):
        messages.error(request, "Vous n'êtes pas un producteur.")
        return render(request, 'produits/ajouter_produit.html')

    if request.method == 'POST':
        form = ProduitForm(request.POST, request.FILES)
        if form.is_valid():
            produit = form.save(commit=False)
            produit.producteur = user.producteur
            produit.save()

            # Ajouter les images téléversées
            for f in request.FILES.getlist('images_upload'):
                image_obj = Image.objects.create(url=f)
                produit.images.add(image_obj)

            # --- Envoi de mail aux admins ---
            User = get_user_model()
            admins = User.objects.filter(role='admin', is_active=True)
            admin_emails = [admin.email for admin in admins if admin.email]

            if admin_emails:
                try:
                    send_mail(
                        subject=f"Nouveau produit à valider : {produit.nom}",
                        message=f"Bonjour,\n\nLe producteur {user.first_name} {user.last_name} "
                                f"a ajouté un nouveau produit : '{produit.nom}'.\n"
                                "Merci de le valider dans le panneau d'administration.\n\n"
                                "Cordialement,\nAgroTeranga",
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=admin_emails,
                        fail_silently=False,
                    )
                    messages.success(request, "Le produit a été ajouté et les admins ont été notifiés.")
                except Exception as e:
                    # Fallback : afficher le mail dans la console si SMTP échoue
                    print("Erreur lors de l'envoi du mail :", e)
                    print("Contenu du mail destiné aux admins :", admin_emails)
                    messages.warning(request, "Le produit a été ajouté mais le mail n'a pas pu être envoyé.")
            else:
                messages.warning(request, "Le produit a été ajouté mais aucun admin actif n'a été trouvé.")

            return redirect('produits:liste_produits_par_producteur')
        else:
            messages.error(request, "Le formulaire contient des erreurs, veuillez vérifier vos saisies.")
    else:
        form = ProduitForm()

    return render(request, 'produits/ajouter_produit.html', {'form': form})

from django.shortcuts import render, get_object_or_404
from .models import Categorie, Produits

# Tous les produits
def liste_produits(request):
    produits = Produits.objects.filter(valide=True)  # uniquement les produits publiés
    return render(request, 'produits/liste_produits.html', {'produits': produits})
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from produits.models import Categorie, Produits
from users.models import Acheteur
from commandes.models import Panier

from users.models import Acheteur
from commandes.models import Panier
from django.db.models import Sum 
from django.db.models import Count, Q

#@login_required
def liste_categories_avec_produits(request):
    categories = Categorie.objects.all()
    
    # Précharger les produits pour éviter les requêtes multiples
    for cat in categories:
        cat.produits = Produits.objects.filter(categorie=cat, valide=True)
    
    # Calcul du total d'articles pour l'icône panier
    total_quantite = 0
    if request.user.is_authenticated:
        acheteur, _ = Acheteur.objects.get_or_create(utilisateur=request.user)
        panier, _ = Panier.objects.get_or_create(acheteur=acheteur)
        total_quantite = panier.items.aggregate(total=Sum('quantite'))['total'] or 0

    return render(request, 'produits/liste_categories_avec_produits.html', {
        'categories': categories,
        'total_quantite': total_quantite
    })

from django.shortcuts import render, redirect
from .models import Produits, Categorie, Zone, Image
from django.contrib.auth.decorators import login_required

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Produits, Image
from .forms import ProduitForm

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import ProduitForm
from .models import Produits, Image



# Vérifie si l'utilisateur est admin
def est_admin(user):
    return user.is_authenticated and user.role == "ADMIN"

#@user_passes_test(est_admin)
def produits_a_valider(request):
    produits = Produits.objects.filter(valide=False)  # uniquement ceux en attente
    return render(request, "produits/produits_a_valider.html", {"produits": produits})

from django.core.mail import send_mail
from django.conf import settings

from django.core.mail import send_mail
from django.conf import settings
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Produits

@login_required
def valider_produit(request, produit_id):
    produit = get_object_or_404(Produits, id=produit_id)
    produit.valide = True
    produit.save()

    # Récupérer l'utilisateur lié au producteur
    producteur_user = produit.producteur.utilisateur
    email_producteur = producteur_user.email
    first_name = producteur_user.first_name

    print("DEBUG - Email du producteur :", email_producteur)

    if email_producteur:
        try:
            send_mail(
                subject="Votre produit a été validé",
                message=(
                    f"Bonjour {first_name},\n\n"
                    f"Votre produit '{produit.nom}' a été validé par l'administrateur "
                    "et est maintenant visible sur la plateforme.\n\n"
                    "Merci pour votre contribution !"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email_producteur],
                fail_silently=False
            )
            print("DEBUG - Email envoyé avec succès")
        except Exception as e:
            print("DEBUG - Erreur lors de l'envoi :", e)
    else:
        print("DEBUG - Aucun email trouvé pour ce producteur")

    return redirect("produits:produits_a_valider")

# -----------------------
# Liste des produits par producteur
# -----------------------
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Produits, Producteur

@login_required
def liste_produits_par_producteur(request):
    # Vérifier le rôle
    if request.user.role != "producteur":
        return redirect("home")
    
    # Récupérer l'instance Producteur associée à l'utilisateur
    producteur = get_object_or_404(Producteur, utilisateur=request.user)

    # Récupérer les produits de ce producteur
    produits = Produits.objects.filter(producteur=producteur)

    return render(request, "produits/liste_par_producteur.html", {"produits": produits})

from django.shortcuts import render, get_object_or_404
from .models import Produits

def detail_produit(request, produit_id):
    produit = get_object_or_404(Produits, id=produit_id)
    return render(request, 'produits/detail_produit.html', {'produit': produit})

from django.shortcuts import render, get_object_or_404
from .models import Categorie, Produits

def produits_par_categorie(request, category_id):
    # Récupération de la catégorie ou 404
    categorie = get_object_or_404(Categorie, id=category_id)

    # Récupération des produits de cette catégorie
    produits = Produits.objects.filter(categorie=categorie)

    # Optionnel : ne montrer que les produits validés pour les visiteurs non-admin/producteur
    if not request.user.is_authenticated or request.user.role != "producteur":
        produits = produits.filter(valide=True)

    return render(request, 'produits/liste_produits.html', {
        'categorie': categorie,
        'produits': produits
    })
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Produits
from .forms import OffreProduitForm
from users.models import Abonnement

@login_required
def ajouter_offre(request, produit_id):
    # Récupérer le produit appartenant au producteur connecté
    produit = get_object_or_404(Produits, id=produit_id, producteur__utilisateur=request.user)

    if request.method == 'POST':
        form = OffreProduitForm(request.POST)
        if form.is_valid():
            offre = form.save(commit=False)
            offre.produit = produit
            offre.save()

            # 🔹 Récupérer tous les abonnements de ce producteur
            abonnements = Abonnement.objects.filter(producteur=request.user, bloque=False)

            # 🔹 Extraire les emails des abonnés
            emails = [abonnement.acheteur.email for abonnement in abonnements if abonnement.acheteur.email]

            if emails:
                try:
                    send_mail(
                        subject=f"Nouvelle offre sur {produit.nom} !",
                        message=(
                            f"Bonjour,\n\n"
                            f"Le producteur {request.user.username} vient de publier une nouvelle offre sur le produit '{produit.nom}'.\n"
                            f"Connectez-vous sur AgroTeranga pour consulter les détails et passer votre commande.\n\n"
                            f"L'équipe AgroTeranga."
                        ),
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=emails,
                        fail_silently=False,
                    )
                    messages.success(request, "Offre ajoutée et notifications envoyées avec succès !")
                except Exception as e:
                    messages.error(request, f"Offre ajoutée mais erreur lors de l'envoi des emails : {str(e)}")
            else:
                messages.warning(request, "Offre ajoutée mais aucun abonné trouvé pour ce producteur.")

            return redirect('produits:detail_produit', produit_id=produit.id)
    else:
        form = OffreProduitForm()

    return render(request, 'produits/ajouter_offre.html', {'form': form, 'produit': produit})


from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from commandes.models import PanierItem


from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from produits.models import Produits

@login_required
def modifier_quantite_produit(request, produit_id):
    produit = get_object_or_404(Produits, id=produit_id)
    panier = request.session.get('panier', {})

    if request.method == 'POST':
        action = request.POST.get('action')
        produit_id_str = str(produit_id)

        if action == 'increment':
            panier[produit_id_str] = panier.get(produit_id_str, 0) + 1
        elif action == 'decrement':
            if produit_id_str in panier:
                panier[produit_id_str] -= 1
                if panier[produit_id_str] <= 0:
                    del panier[produit_id_str]

        request.session['panier'] = panier

    return redirect(request.META.get('HTTP_REFERER', 'produits:liste_categories_avec_produits'))


#La vue qui permet de noter un produits
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from .models import  Produits
from .forms import NotationForm
from users.models import Acheteur
from django.contrib.auth.decorators import login_required
from commandes.models import Notation

@login_required
def noter_produit(request, produit_id):
    produit = get_object_or_404(Produits, id=produit_id)
    acheteur = request.user.acheteur  # Le user doit obligatoiement etre un acheteur

    # Verifion si l'acheteur a deja noter le produit ou pas
    notation_existante = Notation.objects.filter(auteur=acheteur, produit=produit).first()

    if request.method == 'POST':
        form = NotationForm(request.POST, instance=notation_existante)
        if form.is_valid():
            nouvelle_notation = form.save(commit=False)
            nouvelle_notation.auteur = acheteur
            nouvelle_notation.produit = produit
            nouvelle_notation.save()
            messages.success(request, "Votre notation a été enregistrée ✅")
        return redirect('produits:detail', produit_id=produit_id)  
    else:
        form = NotationForm(instance=notation_existante)

    return render(request, 'produits/noter_produit.html', {'form': form, 'produit': produit})
#Vues pour supprimer et modifier les offres des produits
from django.shortcuts import get_object_or_404, render, redirect
from produits.models import OffreProduit
from produits.forms import OffreForm

def modifier_offre(request, offre_id):
    offre = get_object_or_404(OffreProduit, id=offre_id)
    
    if request.method == "POST":
        form = OffreForm(request.POST, instance=offre)  # ✅ instance sur le formulaire, pas le modèle
        if form.is_valid():
            form.save()
            return redirect('produits:liste_produits_par_producteur')  # ou la vue qui liste les produits
    else:
        form = OffreForm(instance=offre)  # ✅ pour pré-remplir le formulaire
    
    return render(request, 'produits/modifier_offre.html', {'form': form})


def supprimer_offre(request, offre_id):
    offre = get_object_or_404(OffreProduit, id=offre_id)  # Retourne 404 si non trouvé
    if request.method == "POST":
        offre.delete()
        return redirect('produits:liste_produits_par_producteur')
#Vue pour la gestion des stock d'un producteur
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.conf import settings
from .models import Stock
from .forms import StockForm

@login_required
def gestion_stock(request):
    user = request.user

    if request.method == 'POST':
        form = StockForm(request.POST, producteur=user.producteur)
        if form.is_valid():
            stock = form.save(commit=False)
            stock.producteur = user.producteur
            stock.save()

            # Vérifier si stock < 10 et envoyer email d'avertissement
            if stock.quantite < 10:
                send_mail(
                    subject="⚠️ Alerte Stock Faible",
                    message=f"Bonjour {user.username},\n\n"
                            f"Le stock du produit **{stock.produit.nom}** est bas.\n"
                            f"Quantité restante : {stock.quantite}.\n\n"
                            "Veuillez réapprovisionner rapidement.",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    fail_silently=True,
                )

            return redirect('produits:gestion_stock')
    else:
        form = StockForm(producteur=user.producteur)

    stocks = Stock.objects.filter(producteur=user.producteur).order_by('-date')

    return render(request, 'produits/stock.html', {
        'form': form,
        'stocks': stocks,
    })
#Vue pour la recherche d'un produit
from django.shortcuts import render
from produits.models import Produits, Categorie, Zone

def recherche_produits(request):
    # Récupération de la recherche
    produit_query = request.GET.get('produit', '').strip()
    print("DEBUG - Requête GET :", request.GET)
    print("DEBUG - Produit recherché :", produit_query)

    # Filtrer uniquement les produits validés
    produits_qs = Produits.objects.filter(valide=True)
    if produit_query:
        produits_qs = produits_qs.filter(nom__icontains=produit_query)

    print("DEBUG - Produits trouvés :", list(produits_qs.values('id', 'nom')))

    # Préparer les catégories avec leurs produits filtrés
    categories = Categorie.objects.all()
    categories_produits = [
        {
            'categorie': cat,
            'produits': produits_qs.filter(categorie=cat)
        }
        for cat in categories
    ]

    # Calcul du total pour le panier (facultatif)
    total_quantite = 0
    if request.user.is_authenticated:
        try:
            from users.models import Acheteur
            from commandes.models import Panier
            acheteur, _ = Acheteur.objects.get_or_create(utilisateur=request.user)
            panier, _ = Panier.objects.get_or_create(acheteur=acheteur)
            total_quantite = panier.items.aggregate(total=Sum('quantite'))['total'] or 0
        except:
            total_quantite = 0

    context = {
        'produit_query': produit_query,
        'has_results': produits_qs.exists(),
        'produits_trouves': produits_qs,
        'categories': categories,
        'categories_produits': categories_produits,
        'zones': Zone.objects.all(),
        'total_quantite': total_quantite,
    }

    return render(request, 'produits/liste_categories_avec_produits.html', context)

