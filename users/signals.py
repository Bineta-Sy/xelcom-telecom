from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Utilisateur
from livraison.models import Transporteur
from produits.models import Producteur

from commandes.models import Acheteur

@receiver(post_save, sender=Utilisateur)
def creer_roles_specifiques(sender, instance, created, **kwargs):
    if created:
        if instance.role == 'transporteur':
            Transporteur.objects.get_or_create(utilisateur=instance)
        elif instance.role == 'producteur':
            Producteur.objects.get_or_create(utilisateur=instance)
        elif instance.role == 'acheteur':
            Acheteur.objects.get_or_create(utilisateur=instance)
