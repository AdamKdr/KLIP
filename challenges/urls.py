from django.urls import path
from . import views

app_name = 'challenges'

urlpatterns = [
    path('upload/', views.upload_post, name='upload'),
    path('ai-challenge/', views.generate_ai_challenge, name='ai_challenge'),
    path('like/<int:post_id>/', views.like_post, name='like_post'),
    path('comment/<int:post_id>/', views.add_comment, name='add_comment'),
    path('vote/<int:challenge_id>/', views.vote_challenge, name='vote_challenge'),
    path('create/', views.create_custom_challenge, name='create_challenge'),
    path('repost/<int:post_id>/', views.repost_post, name='repost_post'),
]
