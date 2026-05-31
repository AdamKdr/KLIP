from django.urls import path
from . import views

app_name = 'messages'

urlpatterns = [
    path('', views.inbox_view, name='inbox'),
    path('<str:username>/', views.conversation_view, name='conversation'),
    path('<str:username>/send/', views.send_message, name='send_message'),
    path('react/<int:message_id>/', views.react_message, name='react_message'),
    path('share/<int:post_id>/', views.share_post_to_dm, name='share_post'),
]
