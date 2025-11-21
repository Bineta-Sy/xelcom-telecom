from django.db import models
from users.models import Acheteur
from produits.models import OffreProduit, Produits
from django.utils import timezone
from decimal import Decimal

class Panier(models.Model):
    acheteur = models.OneToOneField(Acheteur, on_delete=models.CASCADE)
    cree_le = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Panier de {self.acheteur.utilisateur.username}"

    def get_total(self):
        total = Decimal('0')
        for item in self.items.all():  # items est le related_name de PanierItem
            if item.offre_produit:
                quantite_decimal = Decimal(str(item.quantite))  # conversion float -> Decimal
                total += quantite_decimal * item.offre_produit.prix_reduit()       
        return total

class PanierItem(models.Model):
    panier = models.ForeignKey(Panier, on_delete=models.CASCADE, related_name='items')
    offre_produit = models.ForeignKey(
        OffreProduit,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    quantite = models.FloatField()

    def __str__(self):
        return f"{self.quantite} x {self.offre_produit.titre if self.offre_produit else 'Produit sans offre'}"

    @property
    def prix_total(self):
        if not self.offre_produit:
            return 0
        prix = self.offre_produit.prix_reduit()
        if callable(prix):
            prix = prix()
        if prix is None:
            prix = self.offre_produit.prix
        return Decimal(str(self.quantite)) * prix

class Commande(models.Model):
    acheteur = models.ForeignKey(Acheteur, on_delete=models.CASCADE)
    num_com = models.CharField(max_length=255, unique=True)
    status = models.CharField(max_length=50)
    date_cmd = models.DateTimeField(auto_now_add=True)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))

    def __str__(self):
        return f"Commande #{self.num_com} par {self.acheteur.utilisateur.username}"

class DetailsCommande(models.Model):
    commande = models.ForeignKey(
        Commande,
        on_delete=models.CASCADE,
        related_name="details"   # 👉 ajoute ceci
    )
    offre_produit = models.ForeignKey(
        OffreProduit,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    quantite = models.FloatField()
    prix_total = models.FloatField()

    def __str__(self):
        return f"Détail de commande pour {self.commande.num_com}"

class Facture(models.Model):
    commande = models.OneToOneField(Commande, on_delete=models.CASCADE)
    num_facture = models.CharField(max_length=255, unique=True)
    date_facture = models.DateTimeField(auto_now_add=True)
    pdf_url = models.FileField(upload_to='factures/pdfs/')

    def __str__(self):
        return f"Facture #{self.num_facture}"

class Notation(models.Model):
    note = models.PositiveSmallIntegerField(
        choices=[(i, str(i)) for i in range(1, 6)],  # note de 1 à 5
        default=5
    )
    commentaire = models.TextField(blank=True, null=True)
    date = models.DateTimeField(auto_now_add=True)
    auteur = models.ForeignKey(Acheteur, on_delete=models.CASCADE, related_name='notations')
    produit = models.ForeignKey(Produits, on_delete=models.CASCADE, related_name='notations')

    class Meta:
        unique_together = ('auteur', 'produit')  # un acheteur ne peut noter qu'une seule fois un produit
        ordering = ['-date']

    def __str__(self):
        return f"Notation de {self.note}/5 par {self.auteur.utilisateur.username} pour {self.produit.nom}"
