from django.contrib import admin
from .models import Panier, PanierItem, Commande, DetailsCommande, Facture

# Inline pour afficher les détails d'une commande dans l'admin
class DetailsCommandeInline(admin.TabularInline):
    model = DetailsCommande
    extra = 0

class CommandeAdmin(admin.ModelAdmin):
    inlines = [DetailsCommandeInline]

# Enregistrement final
admin.site.register(Panier)
admin.site.register(PanierItem)
admin.site.register(Commande, CommandeAdmin)
admin.site.register(DetailsCommande)
admin.site.register(Facture)
