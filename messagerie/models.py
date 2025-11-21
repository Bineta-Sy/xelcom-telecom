from django.db import models
from users.models import Utilisateur
from commandes.models import Commande
from django.conf import settings


from django.db import models
from django.conf import settings

class Message(models.Model):
    emetteur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='messages_envoyes'
    )
    recepteur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='messages_recus'
    )
    contenu = models.TextField()
    date_heure = models.DateTimeField(auto_now_add=True)
    lu = models.BooleanField(default=False)
    supprime_pour = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='messages_supprimes',
        blank=True
    )

    def est_visible_pour(self, user):
        return not self.supprime_pour.filter(id=user.id).exists()

    def __str__(self):
        return f"Message de {self.emetteur.username} à {self.recepteur.username} ({self.id})"

class Notification(models.Model):
    titre = models.CharField(max_length=255)
    contenu = models.TextField()
    date = models.DateTimeField(auto_now_add=True)
    commande = models.ForeignKey(Commande, on_delete=models.CASCADE, null=True, blank=True)

    def __str__(self):
        return f"Notification pour la commande {self.commande.num_com}"