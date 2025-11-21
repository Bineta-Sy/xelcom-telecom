from django import template
register = template.Library()

@register.filter
def pluck(value, key):
    """Extrait une liste des valeurs correspondant à la clé dans un queryset ou liste de dicts"""
    return [v.get(key) for v in value]
