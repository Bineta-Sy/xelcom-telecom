from django import forms
from .models import Message, Notification

def add_input_class(form):
    for _, field in form.fields.items():
        existing_classes = field.widget.attrs.get('class', '')
        classes = f'{existing_classes} form-control'.strip()
        field.widget.attrs['class'] = classes

class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['emetteur', 'recepteur', 'titre', 'contenu']
        widgets = {
            'titre': forms.TextInput(attrs={'placeholder': 'Titre du message'}),
            'contenu': forms.Textarea(attrs={'placeholder': 'Votre message ici...', 'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        add_input_class(self)

class NotificationForm(forms.ModelForm):
    class Meta:
        model = Notification
        fields = ['titre', 'contenu', 'commande']
        widgets = {
            'titre': forms.TextInput(attrs={'placeholder': 'Titre de la notification'}),
            'contenu': forms.Textarea(attrs={'placeholder': 'Contenu de la notification...', 'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        add_input_class(self)
