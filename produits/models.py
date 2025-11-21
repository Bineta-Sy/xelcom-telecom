from django.db import models
from users.models import Producteur
from django.utils import timezone


from django.db import models

class Categorie(models.Model):
    code_categorie = models.IntegerField(unique=True)
    nom = models.CharField(max_length=100)
    image = models.ImageField(upload_to='categories/', blank=True, null=True)  

    def __str__(self):
        return self.nom


class CategorieImage(models.Model):
    categorie = models.ForeignKey(
        Categorie,
        on_delete=models.CASCADE,
        related_name="images"
    )
    image = models.ImageField(upload_to='categories/images/')

    def __str__(self):
        return f"Image de {self.categorie.nom}"

class Image(models.Model):
    nom = models.CharField(max_length=255, blank=True)
    url = models.ImageField(upload_to='produits/images/')

    def __str__(self):
        return self.nom if self.nom else "Image sans nom"


class Zone(models.Model):
    nom = models.CharField(max_length=100)
    region = models.CharField(max_length=100)

    def __str__(self):
        return self.nom

class Produits(models.Model):
    nom = models.CharField(max_length=255)
    prix = models.FloatField()
    description = models.TextField()
    producteur = models.ForeignKey(Producteur, on_delete=models.CASCADE, related_name='produits')
    categorie = models.ForeignKey(Categorie, on_delete=models.SET_NULL, null=True, blank=True)
    zones = models.ManyToManyField(Zone, blank=True)    
    images = models.ManyToManyField(Image, blank=True)
    valide = models.BooleanField(default=False)  # <-- produit validé par l'admin
    date_creation = models.DateTimeField(default=timezone.now)


    def __str__(self):
        return self.nom

from decimal import Decimal

class OffreProduit(models.Model):
    produit = models.ForeignKey('produits.Produits', on_delete=models.CASCADE, related_name='offres')
    pourcentage_reduction = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        help_text="Réduction en %"
    )
    date_debut = models.DateField(default=timezone.now)
    date_fin = models.DateField(null=True)

    def __str__(self):
        return f"Offre sur {self.pourcentage_reduction}%"

    def prix_reduit(self):
        """Retourne le prix après réduction."""
        # Convertir le prix du produit en Decimal
        prix_decimal = Decimal(str(self.produit.prix))
        reduction = (prix_decimal * self.pourcentage_reduction) / Decimal('100')
        return round(prix_decimal - reduction, 2)

class Stock(models.Model):
    MOUVEMENTS = [
        ('ENTREE', 'Entrée'),
        ('SORTIE', 'Sortie'),
        ('AJUSTEMENT', 'Ajustement'),
    ]

    produit = models.ForeignKey(Produits, on_delete=models.CASCADE, related_name='stocks')
    producteur = models.ForeignKey(Producteur, on_delete=models.CASCADE, related_name='stocks')
    quantite = models.FloatField()
    mouvement = models.CharField(max_length=20, choices=MOUVEMENTS)
    date = models.DateTimeField(default=timezone.now)
    commentaire = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"{self.mouvement} - {self.produit.nom} ({self.quantite})"

    class Meta:
        ordering = ['-date']

    @property
    def stock_actuel(self):
        entrees = self.produit.stocks.filter(mouvement='ENTREE').aggregate(models.Sum('quantite'))['quantite__sum'] or 0
        sorties = self.produit.stocks.filter(mouvement='SORTIE').aggregate(models.Sum('quantite'))['quantite__sum'] or 0
        ajustements = self.produit.stocks.filter(mouvement='AJUSTEMENT').aggregate(models.Sum('quantite'))['quantite__sum'] or 0
        return entrees - sorties + ajustements