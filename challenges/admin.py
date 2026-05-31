from django.contrib import admin
from .models import Challenge, Post, Comment, Notification

@admin.register(Challenge)
class ChallengeAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'difficulty', 'source', 'is_active', 'created_at']
    list_filter = ['category', 'source', 'difficulty', 'is_active']
    search_fields = ['title']

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['user', 'challenge', 'created_at']
    list_filter = ['created_at']

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['user', 'post', 'created_at']

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['recipient', 'sender', 'notif_type', 'is_read', 'created_at']
    list_filter = ['notif_type', 'is_read']
