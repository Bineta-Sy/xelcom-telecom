from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from . import views


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.accueil, name='home'),

    # Apps web
    path('administration/', include(('administration.urls', 'administration'), namespace='administration')),
    path('commandes/', include(('commandes.urls', 'commandes'), namespace='commandes')),
    path('livraison/', include(('livraison.urls', 'livraison'), namespace='livraison')),
    path('messagerie/', include(('messagerie.urls', 'messagerie'), namespace='messagerie')),
    path('produits/', include(('produits.urls', 'produits'), namespace='produits')),
    path('users/', include(('users.urls', 'users'), namespace='users')),

  path('produits/', include('produits.urls')),  # routes web



]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
