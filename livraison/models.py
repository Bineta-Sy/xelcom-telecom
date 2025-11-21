from django.db import models
from users.models import Transporteur
from commandes.models import Commande
from users.models import Utilisateur 

from django.db import models

class Service(models.Model):
    titre = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    transporteur = models.ForeignKey('users.Transporteur', on_delete=models.CASCADE, related_name='services')
    prix_provisoire = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    localite = models.CharField(max_length=255, blank=True)  

    def __str__(self):
        return self.titre

# Model pour la localisation du livreur
from django.db import models
from django.conf import settings

class LocalisationTransporteur(models.Model):
    transporteur = models.OneToOneField(
        Utilisateur,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'transporteur'}
    )
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.transporteur.username} - {self.latitude}, {self.longitude}"

class Livraison(models.Model):
    commande = models.OneToOneField(Commande, on_delete=models.CASCADE, related_name='livraison')
    transporteur = models.ForeignKey(Transporteur, on_delete=models.SET_NULL, null=True)
    service = models.ForeignKey(Service, on_delete=models.SET_NULL, null=True)
    date_deb = models.DateTimeField()
    date_fin = models.DateTimeField(null=True, blank=True)
    position_gps = models.CharField(max_length=255, blank=True)
    status_livraison = models.CharField(max_length=50)
    tarif_effectif = models.FloatField(null=True, blank=True)

    def __str__(self):
        return f"Livraison de la commande #{self.commande.num_com}"