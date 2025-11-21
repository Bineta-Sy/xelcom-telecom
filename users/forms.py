from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm, AuthenticationForm
from .models import Utilisateur, Producteur, Acheteur, Transporteur

# Fonction pour ajouter automatiquement des classes aux widgets
def add_input_classes(fields):
    for field in fields.values():
        field.widget.attrs.update({
            'class': 'form-control bg-white text-black border rounded px-3 py-2'
        })

class UtilisateurCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = Utilisateur
        fields = ('first_name', 'last_name', 'email', 'role', 'username', 'adresse', 'langue')
        labels = {
            'first_name': 'Prénom',
            'last_name': 'Nom',
            'email': 'Adresse email',
            'role': 'Rôle',
            'username': 'Nom d\'utilisateur',
            'adresse': 'Adresse',
            'langue': 'Langue',
        }
        help_texts = {
            'username': '150 caractères ou moins. Lettres, chiffres et les caractères @/./+/-/_.',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        add_input_classes(self.fields)

class UtilisateurChangeForm(UserChangeForm):
    class Meta:
        model = Utilisateur
        fields = ('first_name', 'last_name', 'email', 'username', 'role', 'langue', 'adresse', 'photo_profil')
        labels = {
            'first_name': 'Prénom',
            'last_name': 'Nom',
            'email': 'Adresse email',
            'username': 'Nom d\'utilisateur',
            'role': 'Rôle',
            'langue': 'Langue',
            'adresse': 'Adresse',
            'photo_profil': 'Photo de profil',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        add_input_classes(self.fields)

# Formulaire de connexion personnalisé
class CustomAuthenticationForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        add_input_classes(self.fields)

class ProducteurProfileForm(forms.ModelForm):
    class Meta:
        model = Producteur
        fields = []

class AcheteurProfileForm(forms.ModelForm):
    class Meta:
        model = Acheteur
        fields = []

class TransporteurProfileForm(forms.ModelForm):
    class Meta:
        model = Transporteur
        fields = ('localisation', 'disponibilite')
        labels = {
            'localisation': 'Localisation',
            'disponibilite': 'Disponibilité',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        add_input_classes(self.fields)
