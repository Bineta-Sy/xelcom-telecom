from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from .models import Panier, PanierItem, Commande, DetailsCommande, Facture
from produits.models import Produits, OffreProduit
from users.models import Acheteur
from .models import Facture
import uuid
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.utils.crypto import get_random_string

from .models import Panier, PanierItem, Commande, DetailsCommande
from produits.models import Produits, OffreProduit
from users.models import Acheteur
from .models import Produits
from decimal import Decimal
from uuid import uuid4

from django.shortcuts import get_object_or_404
from django.http import FileResponse
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

import io

from django.core.mail import send_mail
from django.conf import settings
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from commandes.models import Commande
from django.http import Http404


# -----------------------------
# Dashboard simple
# -----------------------------
@login_required
def dashboard(request):
    return HttpResponse("Bienvenue dans les commandes")

# -----------------------------
# Voir le panier
# -----------------------------
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from commandes.models import Panier

from django.contrib.auth.decorators import login_required
from django.db import transaction
from commandes.models import Panier

@login_required
def voir_panier(request):
    acheteur, _ = Acheteur.objects.get_or_create(utilisateur=request.user)
    panier, _ = Panier.objects.get_or_create(acheteur=acheteur)
    items = panier.items.all()
    
    total_items = sum(item.quantite for item in items)  # total des produits
    total_general = sum(item.prix_total for item in items)  # total en € ou FCFA

    return render(request, "commandes/panier.html", {
        "panier": panier,
        "items": items,
        "total_items": total_items,
        "total_general": total_general
    })

# -----------------------------
# Ajouter au panier (seulement si le produit est en offre)
# -----------------------------
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from produits.models import Produits, OffreProduit
from commandes.models import Panier, PanierItem
from users.models import Acheteur

from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from produits.models import Produits, OffreProduit
from users.models import Acheteur
from commandes.models import Panier, PanierItem
from django.utils import timezone


from django.shortcuts import get_object_or_404, redirect
from commandes.models import Panier, PanierItem
from produits.models import Produits
from django.contrib.auth.decorators import login_required

from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from commandes.models import Panier, PanierItem, Acheteur
from produits.models import OffreProduit

from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Panier, PanierItem
from produits.models import Produits


from django.shortcuts import redirect, get_object_or_404
from django.urls import reverse
from django.contrib import messages
from .models import Panier, PanierItem, OffreProduit, Acheteur

def ajouter_au_panier(request, offre_id):
    # Vérifier si l'utilisateur est connecté
    if not request.user.is_authenticated:
        # Sauvegarder la page d'où vient l'utilisateur pour le rediriger après inscription
        request.session['next'] = request.path
        
        # Afficher un message à l'utilisateur
        messages.info(request, "Veuillez créer un compte pour pouvoir ajouter des produits au panier.")
        
        # Rediriger vers la page d'inscription
        return redirect(reverse('users:register'))

    # Si l'utilisateur est connecté, continuer le processus
    acheteur, _ = Acheteur.objects.get_or_create(utilisateur=request.user)
    panier, _ = Panier.objects.get_or_create(acheteur=acheteur)

    # Récupérer l'offre correspondante
    offre = get_object_or_404(OffreProduit, pk=offre_id)

    # Ajouter ou incrémenter l'article dans le panier
    panier_item, created = PanierItem.objects.get_or_create(
        panier=panier,
        offre_produit=offre,
        defaults={'quantite': 1}
    )
    if not created:
        panier_item.quantite += 1
        panier_item.save()

    messages.success(request, "Produit ajouté au panier avec succès.")
    return redirect('produits:liste_categories_avec_produits')


# --------
# ---------------------
# Supprimer du panier
# -----------------------------
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import PanierItem

from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import PanierItem

@login_required
def supprimer_du_panier(request, item_id):
    # IMPORTANT : on filtre par l'utilisateur lié à l'acheteur
    item = get_object_or_404(
        PanierItem,
        id=item_id,
        panier__acheteur__utilisateur=request.user,
    )
    item.delete()
    messages.success(request, "Produit supprimé du panier.")
    return redirect("commandes:voir_panier")

# -----------------------------
# Vider le panier
# -----------------------------
@login_required
def vider_panier(request):
    acheteur, _ = Acheteur.objects.get_or_create(utilisateur=request.user)
    panier, _ = Panier.objects.get_or_create(acheteur=acheteur)
    panier.items.all().delete()
    return redirect('commandes:voir_panier')

# -----------------------------
# Passer une commande
# -----------------------------
def passer_commande(request):
    # Vérifier si l'utilisateur est connecté
    if not request.user.is_authenticated:
        request.session['next'] = request.path
        return redirect(reverse('users:register'))

    # Récupérer ou créer l'objet Acheteur et panier
    acheteur, _ = Acheteur.objects.get_or_create(utilisateur=request.user)
    panier, _ = Panier.objects.get_or_create(acheteur=acheteur)
    
    if not panier.items.exists():
        return redirect('commandes:voir_panier') 
    
    # Générer un numéro de commande unique
    num_com = str(uuid4())[:8]
    
    # Créer la commande
    commande = Commande.objects.create(
        acheteur=acheteur,
        num_com=num_com,
        status='En cours',
    )
    
    total_commande = Decimal('0.00')
    producteurs_notifies = set()

    for item in panier.items.all():
        if item.offre_produit:
            prix = Decimal(str(item.offre_produit.prix_reduit()))
            quantite = Decimal(str(item.quantite))
            
            DetailsCommande.objects.create(
                commande=commande,
                offre_produit=item.offre_produit,
                quantite=quantite,
                prix_total=prix * quantite
            )
            
            total_commande += prix * quantite
            
            # Envoi email aux producteurs
            producteur = item.offre_produit.produit.producteur
            utilisateur_producteur = producteur.utilisateur
            if utilisateur_producteur.email and producteur.id not in producteurs_notifies:
                send_mail(
                    subject="Nouvelle commande sur AgroTeranga",
                    message=f"""
Bonjour {utilisateur_producteur.username},

Une nouvelle commande a été passée par {acheteur.utilisateur.username}.

Détails :
- Commande N°: {commande.num_com}
- Produit : {item.offre_produit.produit.nom}
- Quantité : {item.quantite}
- Montant : {prix * quantite} FCFA

Connectez-vous à votre espace producteur pour valider ou annuler cette commande.

Cordialement,
Équipe AgroTeranga
                    """,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[utilisateur_producteur.email],
                    fail_silently=False,
                )
                producteurs_notifies.add(producteur.id)
    
    commande.total = total_commande
    commande.save()

    panier.items.all().delete()
    panier.delete()

    return redirect('commandes:details_commande', commande_id=commande.id)

# -----------------------------
# Détails d'une commande
# -----------------------------
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from commandes.models import Commande

@login_required
def details_commande(request, commande_id):
    user = request.user
    is_producteur = hasattr(user, "producteur")

    # Créer un queryset filtré selon le rôle
    commandes_qs = Commande.objects.filter(
        Q(id=commande_id) & (
            Q(acheteur__utilisateur=user) |
            Q(details__offre_produit__produit__producteur=user.producteur if is_producteur else None)
        )
    ).distinct()  # <-- important pour éviter les doublons

    # Récupérer la commande ou renvoyer 404 si non autorisé
    commande = get_object_or_404(commandes_qs)

    return render(
        request,
        "commandes/details_commande.html",
        {"commande": commande}
    )

from django.core.mail import send_mail
from django.conf import settings
from django.db import transaction
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from produits.models import Stock

from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.db import transaction
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.decorators import login_required

from commandes.models import Commande
from produits.models import Stock

from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.core.mail import send_mail
from django.conf import settings
from commandes.models import Commande
from produits.models import Stock

@login_required
def valider_commande(request, commande_id):
    user = request.user
    is_producteur = hasattr(user, "producteur")

    # Récupérer la commande selon le rôle
    commande = get_object_or_404(
        Commande,
        Q(id=commande_id) & (
            Q(acheteur__utilisateur=user) |
            Q(details__offre_produit__produit__producteur=user.producteur if is_producteur else None)
        )
    )

    if commande.status == "Validée":
        messages.info(request, f"La commande {commande.num_com} est déjà validée.")
        return redirect("commandes:details_commande", commande_id=commande.id)

    try:
        with transaction.atomic():
            for item in commande.details.all():
                stock = Stock.objects.filter(
                    producteur=item.offre_produit.produit.producteur,
                    produit=item.offre_produit.produit
                ).first()
                
                if not stock:
                    raise ValueError(f"Stock non trouvé pour {item.offre_produit.produit.nom}")

                if stock.quantite < item.quantite:
                    raise ValueError(f"Stock insuffisant pour {item.offre_produit.produit.nom}")

                stock.quantite -= item.quantite
                stock.save()
                messages.info(
                    request,
                    f"Stock mis à jour pour {item.offre_produit.produit.nom}: {stock.quantite} restant"
                )

            # Valider la commande
            commande.status = "Validée"
            commande.save()

            # Envoyer un e-mail à l’acheteur si possible
            if hasattr(commande.acheteur, "utilisateur") and commande.acheteur.utilisateur.email:
                send_mail(
                    subject=f"Confirmation de votre commande {commande.num_com}",
                    message=(
                        f"Bonjour {commande.acheteur.utilisateur.username},\n\n"
                        f"Votre commande numéro {commande.num_com} a été validée avec succès.\n"
                        f"Total : {commande.total} FCFA\n\n"
                        f"Merci pour votre confiance."
                    ),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[commande.acheteur.utilisateur.email],
                    fail_silently=True,
                )

    except Exception as e:
        messages.error(request, f"Erreur lors de la validation : {e}")
        return redirect("commandes:details_commande", commande_id=commande.id)

    messages.success(request, f"La commande {commande.num_com} a été validée ✅")
    return redirect("commandes:details_commande", commande_id=commande.id)

from decimal import Decimal

@login_required
def payer_facture(request, commande_id):
    commande = get_object_or_404(Commande, id=commande_id, acheteur__utilisateur=request.user)

    facture, created = Facture.objects.get_or_create(
        commande=commande,
        defaults={
            "num_facture": str(uuid.uuid4())[:8],
            "pdf_url": None
        }
    )

    # Conversion en FCFA en utilisant Decimal
    taux_change = Decimal('655.957')  # convertir le float en Decimal
    total_fcfa = commande.total * taux_change

    if request.method == "POST":
        moyen = request.POST.get("moyen")  # cinetpay ou paypal

        # 🚀 Simulation : paiement validé
        messages.success(request, f"Paiement simulé réussi avec {moyen.capitalize()} ✅")

        return redirect("commandes:verifier_paiement", commande_id=commande.id)

    return render(request, "commandes/payer_facture.html", {
        "commande": commande,
        "facture": facture,
        "total_fcfa": total_fcfa,  # montant converti en FCFA
    })



def verifier_paiement(request, commande_id):
    commande = get_object_or_404(Commande, id=commande_id, acheteur__utilisateur=request.user)
    facture = Facture.objects.get(commande=commande)

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []

    styles = getSampleStyleSheet()
    styleN = styles["Normal"]

    # Entête
    elements.append(Paragraph(f"<b>FACTURE #{facture.num_facture}</b>", styleN))
    elements.append(Paragraph(f"Client : {commande.acheteur.utilisateur.username}", styleN))
    elements.append(Paragraph(f"Commande : {commande.num_com}", styleN))
    elements.append(Paragraph(f"Date : {commande.date_cmd.strftime('%d/%m/%Y %H:%M')}", styleN))
    elements.append(Paragraph("<br/>", styleN))  # petit espace

    # Données du tableau
    data = [["Produit", "Quantité", "Prix Unitaire (€)", "Total (€)"]]
    total_general = 0
    for item in commande.details.all():
        produit_nom = item.offre_produit.produit.nom if item.offre_produit else "Produit inconnu"
        quantite = item.quantite
        prix_unitaire = item.offre_produit.prix_reduit() if item.offre_produit else 0
        total = item.prix_total
        total_general += total

        data.append([produit_nom, quantite, f"{prix_unitaire:.2f}", f"{total:.2f}"])

    # Ligne total
    data.append(["", "", "Total général", f"{total_general:.2f}"])

    # Création du tableau
    table = Table(data, colWidths=[200, 80, 100, 100])
    table.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 1, colors.black),
        ('BACKGROUND', (0,0), (-1,0), colors.grey),
        ('ALIGN', (1,1), (-1,-1), 'CENTER'),
        ('BACKGROUND', (-2,-1), (-1,-1), colors.lightgrey),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTNAME', (-2,-1), (-1,-1), 'Helvetica-Bold'),
    ]))

    elements.append(table)
    doc.build(elements)
    buffer.seek(0)

    return FileResponse(buffer, as_attachment=True, filename=f"facture_{facture.num_facture}.pdf")

def paypal_checkout(request, commande_id):
    commande = get_object_or_404(Commande, id=commande_id)
    notify_url = request.build_absolute_uri(reverse('paypal-ipn'))  # URL IPN
    return_url = request.build_absolute_uri('/')  # URL de retour après paiement

    return render(request, "commandes/paypal_checkout.html", {
        "commande": commande,
        "paypal_receiver_email": "binetsybnt6@gmail.com",
        "notify_url": notify_url,
        "return_url": return_url,
    })


def cinetpay_ipn(request, commande_id):
    commande = get_object_or_404(Commande, id=commande_id)
    notify_url = request.build_absolute_uri("/commandes/cinetpay_ipn/")  # URL de notification IPN
    return render(request, "commandes/cinetpay_checkout.html", {
        "commande": commande,
        "notify_url": notify_url,
        "CINETPAY_API_KEY": settings.CINETPAY_API_KEY,
        "CINETPAY_SITE_ID": settings.CINETPAY_SITE_ID,
    })
#Modifier le panier
@login_required
def modifier_quantite(request, item_id):
    item = get_object_or_404(PanierItem, id=item_id, panier__acheteur__utilisateur=request.user)

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "increase":
            item.quantite += 1
            item.save()
        elif action == "decrease":
            if item.quantite > 1:
                item.quantite -= 1
                item.save()
            else:
                # supprimer l'item si quantité = 1 et on décrémente
                item.delete()

    return redirect('commandes:voir_panier')


#Modifier la quantite du produits
def modifier_quantite_produit(request, produit_id):
    # On récupère le produit
    produit = get_object_or_404(Produits, id=produit_id)
    
    # Récupérer le panier depuis la session
    panier = request.session.get('panier', {})

    # Quantité actuelle
    quantite = panier.get(str(produit.id), 0)

    # Vérifier si l'utilisateur a cliqué sur + ou -
    action = request.POST.get('action')
    if action == 'increment':
        quantite += 1
    elif action == 'decrement' and quantite > 0:
        quantite -= 1

    # Mettre à jour le panier
    if quantite > 0:
        panier[str(produit.id)] = quantite
    else:
        panier.pop(str(produit.id), None)

    # Sauvegarder le panier en session
    request.session['panier'] = panier

    # Redirection vers la même page (ou vers le panier)
    return redirect(request.META.get('HTTP_REFERER', '/'))
#Liste des commandes par producteurs

@login_required
def mes_commandes_producteur(request):
    if request.user.role != 'producteur':
        return redirect('home')

    # On récupère les commandes contenant au moins un produit du producteur connecté
    commandes = Commande.objects.filter(
        details__offre_produit__produit__producteur__utilisateur=request.user
    ).distinct()

    return render(request, 'users/profil.html', {
        'commandes': commandes
    })


from django.shortcuts import get_object_or_404, redirect
from django.core.mail import send_mail
from django.conf import settings
from commandes.models import Commande

@login_required
def annuler_commande(request, commande_id):
    user = request.user

    # Vérifier si le producteur a le droit
    commande = Commande.objects.filter(
        id=commande_id,
        details__offre_produit__produit__producteur__utilisateur=user
    ).first()

    # Sinon vérifier si l'acheteur a le droit
    if not commande:
        commande = Commande.objects.filter(id=commande_id, acheteur__utilisateur=user).first()

    if not commande:
        # Aucun droit, rediriger
        return redirect('users:profile')

    # Annuler la commande
    commande.status = 'Annulée'
    commande.save()

    # Envoi des emails
    if hasattr(user, 'producteur'):
        # Producteur a annulé → prévenir l'acheteur
        send_mail(
            subject='Votre commande a été annulée',
            message=f"""
Bonjour {commande.acheteur.utilisateur.username},

Votre commande #{commande.num_com} a été annulée par le producteur.
Nous nous excusons pour ce désagrément.

Cordialement,
L'équipe AgroTeranga
""",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[commande.acheteur.utilisateur.email],
            fail_silently=False,
        )
    elif hasattr(user, 'acheteur'):
        # Acheteur a annulé → prévenir tous les producteurs concernés
        emails_producteurs = set(
            detail.offre_produit.produit.producteur.utilisateur.email 
            for detail in commande.details.all()
        )
        for email in emails_producteurs:
            send_mail(
                subject='Commande annulée',
                message=f"""
Bonjour,

La commande #{commande.num_com} a été annulée par l'acheteur {user.username}.
Veuillez prendre note de l'annulation.
""",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=False,
            )

    return redirect('users:profile')
#Vue pour la suppression d'une commande par un acheteur
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from .models import Commande
from django.contrib.auth.decorators import login_required

@login_required
def supprimer_ma_commande(request, commande_id):
    """
    Permet à l'acheteur ou au producteur de supprimer une commande 
    uniquement si la commande est Validée et Livrée.
    """
    try:
        commande = Commande.objects.get(
            id=commande_id,
            status='Validée',
            livraison__status_livraison='Livrée'
        )
        # Vérifier que l'utilisateur est soit l'acheteur, soit le producteur
        if request.user == commande.acheteur.utilisateur or \
           any(detail.offre_produit.produit.utilisateur == request.user for detail in commande.details.all()):
            if request.method == "POST":
                commande.delete()
                messages.success(request, "La commande a été supprimée avec succès.")
                return redirect('users:profile')
        else:
            messages.error(request, "Vous n'êtes pas autorisé à supprimer cette commande.")
            return redirect('users:profile')
    except Commande.DoesNotExist:
        messages.error(request, "La commande n'existe pas ou ne peut pas être supprimée.")
        return redirect('users:profile')

