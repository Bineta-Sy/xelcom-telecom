from django.urls import path, include
from . import views


app_name = 'messagerie'

# URLs classiques
urlpatterns = [
    path('', views.messagerie_view, name='messagerie'),
    path('get_messages/<int:user_id>/', views.get_messages, name='get_messages'),
    path('send_message/', views.send_message, name='send_message'),
    path('get_unread_counts/', views.get_unread_counts, name='get_unread_counts'),
    path('mark_as_read/<int:sender_id>/', views.mark_as_read, name='mark_as_read'),
    path('supprimer_pour_moi/<int:message_id>/', views.supprimer_pour_moi, name='supprimer_pour_moi'),
    path('supprimer_pour_tout_le_monde/<int:message_id>/', views.supprimer_pour_tout_le_monde, name='supprimer_pour_tout_le_monde'),
    path('live_search/', views.live_search_contacts, name='live_search_contacts'),
]

