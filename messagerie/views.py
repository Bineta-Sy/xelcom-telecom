import json
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.db.models import Q, Count

from .models import Message
from users.models import Utilisateur, Abonnement  


@login_required
def messagerie_view(request):
    user = request.user
    role = user.role

    # Toujours récupérer les admins
    admins = Utilisateur.objects.filter(role='admin', is_active=True)

    if role == 'producteur':
        # Producteur : voir ses abonnés + tous les transporteurs + admin
        abonnes_ids = Abonnement.objects.filter(
            producteur=user,
            bloque=False
        ).values_list('acheteur_id', flat=True)
        abonnés = Utilisateur.objects.filter(id__in=abonnes_ids, is_active=True)
        transporteurs = Utilisateur.objects.filter(role='transporteur', is_active=True)
        all_users = (abonnés | transporteurs | admins).distinct()

    elif role == 'acheteur':
        # Acheteur : voir uniquement les producteurs auxquels il est abonné + admin
        abonnements_ids = Abonnement.objects.filter(
            acheteur=user,
            bloque=False
        ).values_list('producteur_id', flat=True)
        producteurs = Utilisateur.objects.filter(id__in=abonnements_ids, is_active=True)
        all_users = (producteurs | admins).distinct()

    elif role == 'transporteur':
        # Transporteur : voir tout le monde sauf lui-même
        all_users = Utilisateur.objects.filter(is_active=True).exclude(id=user.id)

    else:
        #  autres rôles ne voient que l'admin
        all_users = admins

    all_users = all_users.order_by('first_name')

    return render(request, 'messagerie.html', {
        'user': user,
        'all_users': all_users,
    })

@login_required
def get_messages(request, user_id):
    try:
        other_user = Utilisateur.objects.get(id=user_id)
    except Utilisateur.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Utilisateur non trouvé'}, status=404)

    messages = Message.objects.filter(
        Q(emetteur=request.user, recepteur=other_user) |
        Q(emetteur=other_user, recepteur=request.user)
    ).exclude(supprime_pour=request.user).order_by('date_heure')

    data = [{
        'id': m.id,
        'emetteur': m.emetteur.username,
        'contenu': m.contenu,
        'date': m.date_heure.strftime('%Y-%m-%d %H:%M:%S'),
        'lu': m.lu
    } for m in messages]

    return JsonResponse({'messages': data})


@require_POST
@login_required
def send_message(request):
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'status': 'error', 'message': 'Format JSON invalide'}, status=400)

    recepteur_id = data.get('recepteur_id')
    contenu = data.get('contenu', '').strip()

    if not contenu:
        return JsonResponse({'status': 'error', 'message': 'Le contenu du message est vide'}, status=400)

    try:
        recepteur = Utilisateur.objects.get(id=recepteur_id)
    except Utilisateur.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Utilisateur non trouvé'}, status=404)

    Message.objects.create(
        emetteur=request.user,
        recepteur=recepteur,
        contenu=contenu
    )
    return JsonResponse({'status': 'success'})


@login_required
def get_unread_counts(request):
    unread_counts = Message.objects.filter(
        recepteur=request.user,
        lu=False
    ).values('emetteur').annotate(count=Count('emetteur'))

    data = {item['emetteur']: item['count'] for item in unread_counts}
    return JsonResponse(data)


@login_required
def mark_as_read(request, sender_id):
    Message.objects.filter(
        emetteur_id=sender_id,
        recepteur=request.user,
        lu=False
    ).update(lu=True)
    return JsonResponse({'status': 'success'})


@require_POST
@login_required
def supprimer_pour_moi(request, message_id):
    message = get_object_or_404(Message, id=message_id)
    message.supprime_pour.add(request.user)
    return JsonResponse({'status': 'success'})


@require_POST
@login_required
def supprimer_pour_tout_le_monde(request, message_id):
    message = get_object_or_404(Message, id=message_id)
    if message.emetteur == request.user:
        message.delete()
        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error', 'message': 'Non autorisé'}, status=403)

#Recherche dans les contacts
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from users.models import Utilisateur, Abonnement

@login_required
def live_search_contacts(request):
    user = request.user
    role = user.role
    query = request.GET.get('query', '').strip()

    admins = Utilisateur.objects.filter(role='admin', is_active=True)

    if role == 'producteur':
        abonnes_ids = Abonnement.objects.filter(producteur=user, bloque=False).values_list('acheteur_id', flat=True)
        abonnes = Utilisateur.objects.filter(id__in=abonnes_ids, is_active=True)
        transporteurs = Utilisateur.objects.filter(role='transporteur', is_active=True)
        all_users = (abonnes | transporteurs | admins).distinct()
    elif role == 'acheteur':
        abonnements_ids = Abonnement.objects.filter(acheteur=user, bloque=False).values_list('producteur_id', flat=True)
        producteurs = Utilisateur.objects.filter(id__in=abonnements_ids, is_active=True)
        all_users = (producteurs | admins).distinct()
    elif role == 'transporteur':
        all_users = Utilisateur.objects.filter(is_active=True).exclude(id=user.id)
    else:
        all_users = admins

    # Filtrer selon la recherche
    if query:
        all_users = all_users.filter(
            Q(first_name__icontains=query) | 
            Q(last_name__icontains=query) | 
            Q(username__icontains=query)
        )

    data = [{
        'id': u.id,
        'username': u.username,
        'first_name': u.first_name,
        'last_name': u.last_name,
        'role': u.role,
        'photo_url': u.photo_profil.url if u.photo_profil else 'https://via.placeholder.com/24'
    } for u in all_users.order_by('first_name')]

    return JsonResponse({'users': data})

