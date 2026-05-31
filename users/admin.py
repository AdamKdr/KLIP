from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, DailyCommitment

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    fieldsets = BaseUserAdmin.fieldsets + (
        ('DARE', {'fields': ('role', 'bio', 'avatar', 'preferred_categories', 'boost_score', 'last_post_date', 'current_streak', 'followers')}),
    )
    list_display = ['username', 'email', 'role', 'boost_score', 'current_streak']
    list_filter = ['role']

@admin.register(DailyCommitment)
class DailyCommitmentAdmin(admin.ModelAdmin):
    list_display = ['user', 'date', 'count_goal', 'count_done']
