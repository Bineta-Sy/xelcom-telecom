from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings


class Utilisateur(AbstractUser):
    ROLE_CHOICES = [
        ('acheteur', 'Acheteur'),
        ('producteur', 'Producteur'),
        ('transporteur', 'Transporteur'),
        ('admin', 'Admin'),
    ]
    LANGUE_CHOICES = [
        ('fr', 'Français'),
        ('wolof', 'Wolof'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='acheteur', null=True)
    langue = models.CharField(max_length=5, choices=LANGUE_CHOICES, default='fr')  # ✅
    adresse = models.CharField(max_length=255, blank=True)
    photo_profil = models.ImageField(upload_to='photos_profil/', blank=True, null=True)
    historique = models.TextField(blank=True)
    email = models.EmailField(unique=True)
    is_active = models.BooleanField(default=False)

    USERNAME_FIELD = 'email'   
    REQUIRED_FIELDS = ['username']

    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to. A user will get all permissions granted to each of their groups.',
        related_name="utilisateur_groups",
        related_query_name="utilisateur",
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name="utilisateur_permissions",
        related_query_name="utilisateur",
    )

    def __str__(self):
        return self.email
class Meta:
    ordering = ["first_name", "last_name"]
        

class Producteur(models.Model):
    utilisateur = models.OneToOneField(Utilisateur, on_delete=models.CASCADE, related_name='producteur')
    
    def __str__(self):
        return f"Producteur: {self.utilisateur.username}"

class Acheteur(models.Model):
    utilisateur = models.OneToOneField(Utilisateur, on_delete=models.CASCADE, related_name='acheteur')
    
    def __str__(self):
        return f"Acheteur: {self.utilisateur.username}"

class Transporteur(models.Model):
    utilisateur = models.OneToOneField(Utilisateur, on_delete=models.CASCADE, related_name='transporteur')
    localisation = models.CharField(max_length=255)
    disponibilite = models.BooleanField(default=True)
    
    def __str__(self):
        return f"Transporteur: {self.utilisateur.first_name} {self.utilisateur.last_name}"
class Abonnement(models.Model):
    acheteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='abonnements')
    producteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='abonnes')
    date_abonnement = models.DateTimeField(auto_now_add=True)
    bloque = models.BooleanField(default=False) 


    class Meta:
        unique_together = ('acheteur', 'producteur')

    def __str__(self):
        return f"{self.acheteur} est abonné à {self.producteur}" + (" (bloqué)" if self.bloque else "")