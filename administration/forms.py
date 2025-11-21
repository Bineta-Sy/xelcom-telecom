from django import forms
from produits.models import Categorie

# Fonction pour ajouter automatiquement des classes aux widgets
def add_input_classes(fields):
    for field in fields.values():
        field.widget.attrs.update({
            'class': 'form-control bg-white text-black border rounded px-3 py-2'
        })

from produits.models import Categorie  

class MonFormulaire(forms.ModelForm):
    class Meta:
        model = Categorie
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        add_input_classes(self.fields)
