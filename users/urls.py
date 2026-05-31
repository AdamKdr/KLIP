from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/<str:username>/', views.profile_view, name='profile'),
    path('profile/<str:username>/follow/', views.follow_toggle, name='follow_toggle'),
    path('edit/', views.edit_profile_view, name='edit_profile'),
    path('commitment/', views.set_daily_commitment, name='commitment'),
    path('notifications/', views.notifications_view, name='notifications'),
    path('search/', views.search_view, name='search'),
    path('profile/<str:username>/followers/', views.follow_list_view, {'list_type': 'followers'}, name='followers'),
    path('profile/<str:username>/following/', views.follow_list_view, {'list_type': 'following'}, name='following'),
    path('profile/<str:username>/request/', views.request_follow, name='request_follow'),
    path('follow-request/<int:request_id>/<str:action>/', views.handle_follow_request, name='handle_follow_request'),
    path('follow-requests/', views.follow_requests_view, name='follow_requests'),
    path('following-api/', views.following_api, name='following_api'),
]
