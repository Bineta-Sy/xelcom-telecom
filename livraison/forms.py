from django import forms
from .models import Service, Livraison
from users.models import Transporteur
from django.db import models


class BaseStyledForm(forms.ModelForm):
    """
    Formulaire de base qui applique automatiquement des classes CSS Bootstrap/Tailwind
    à tous les champs, sauf certains types spécifiques.
    """
    def add_input_classes(self):
        for field_name, field in self.fields.items():
            widget = field.widget
            if isinstance(widget, (forms.TextInput, forms.Textarea, forms.NumberInput, forms.DateTimeInput, forms.Select)):
                existing_classes = widget.attrs.get('class', '')
                widget.attrs['class'] = f"{existing_classes} form-control".strip()


# livraison/forms.py
from django import forms
from .models import Service

class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = ['titre', 'description', 'prix_provisoire', 'localite']  # ajout du champ prix
        widgets = {
            'titre': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'prix_provisoire': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'localite': forms.TextInput(attrs={'class': 'form-control'}),

        }
class LivraisonForm(BaseStyledForm):
    class Meta:
        model = Livraison
        fields = [
            'commande',
            'transporteur',
            'service',
            'date_deb',
            'date_fin',
            'position_gps',
            'status_livraison',
            'tarif_effectif'
        ]
        labels = {
            'commande': 'Commande associée',
            'transporteur': 'Transporteur',
            'service': 'Service de livraison',
            'date_deb': 'Date de début',
            'date_fin': 'Date de fin',
            'position_gps': 'Position GPS',
            'status_livraison': 'Statut',
            'tarif_effectif': 'Tarif effectif (FCFA)',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.add_input_classes()
