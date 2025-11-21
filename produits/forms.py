from django import forms
from .models import Categorie, Image, Zone, Produits

# Champ et widget pour gérer plusieurs fichiers
class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True

class MultipleFileField(forms.FileField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput())
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        if isinstance(data, (list, tuple)):
            return [super().clean(d, initial) for d in data]
        return [super().clean(data, initial)]

# Formulaire Categorie
class CategorieForm(forms.ModelForm):
    class Meta:
        model = Categorie
        fields = '__all__'

# Formulaire Produit
class ProduitForm(forms.ModelForm):
    categorie = forms.ModelChoiceField(
        queryset=Categorie.objects.all(),
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    zones = forms.ModelMultipleChoiceField(
        queryset=Zone.objects.all(),
        widget=forms.CheckboxSelectMultiple,  
        required=True,
        label="Zones"
    )
    images_upload = MultipleFileField(
        required=False,
        label="Images du produit"
    )

    class Meta:
        model = Produits
        fields = ['nom', 'prix', 'description', 'categorie', 'zones']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'prix': forms.NumberInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

#Pour l'ajout de zones
class ZoneForm(forms.ModelForm):
    class Meta:
        model = Zone
        fields = ['nom', 'region']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'region': forms.TextInput(attrs={'class': 'form-control'}),
        }
from django import forms
from .models import OffreProduit

class OffreProduitForm(forms.ModelForm):
    class Meta:
        model = OffreProduit
        fields = ['pourcentage_reduction', 'date_debut', 'date_fin']
        widgets = {
            'date_debut': forms.DateInput(attrs={'type': 'date'}),
            'date_fin': forms.DateInput(attrs={'type': 'date'}),
        }
#Formulaire pour noter un produit
from commandes.models import Notation

class NotationForm(forms.ModelForm):
    class Meta:
        model = Notation
        fields = ['note', 'commentaire']
        widgets = {
            'note': forms.Select(attrs={'class': 'form-select'}),
            'commentaire': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

#Form pour modifier une offre
from django import forms
from produits.models import OffreProduit

class OffreForm(forms.ModelForm):
    prix_reduit_display = forms.DecimalField(label="Prix réduit", required=False, disabled=True)

    class Meta:
        model = OffreProduit
        fields = ['produit', 'pourcentage_reduction', 'date_debut', 'date_fin']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance:
            self.fields['prix_reduit_display'].initial = self.instance.prix_reduit()

from django import forms
from .models import Stock

class StockForm(forms.ModelForm):
    class Meta:
        model = Stock
        fields = ['produit', 'quantite', 'mouvement', 'commentaire']

    def __init__(self, *args, **kwargs):
        producteur = kwargs.pop('producteur', None)
        super().__init__(*args, **kwargs)
        if producteur:
            self.fields['produit'].queryset = Produits.objects.filter(producteur=producteur)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})
