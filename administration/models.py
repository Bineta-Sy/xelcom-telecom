from django.db import models
from users.models import Utilisateur



class Admin(models.Model):
    utilisateur = models.OneToOneField(Utilisateur, on_delete=models.CASCADE)

    def __str__(self):
        return f"Admin: {self.utilisateur.username}"

    class Meta:
        verbose_name = "Administrateur"
        verbose_name_plural = "Administrateurs"

# class Categorie(models.Model):
#     nom = models.CharField(max_length=100)
#     famille = models.CharField(max_length=100)
#     code_categorie = models.CharField(max_length=50)
#     image = models.ImageField(upload_to='categorie/', blank=True, null=True) 

#     def __str__(self):
#         return self.nom
