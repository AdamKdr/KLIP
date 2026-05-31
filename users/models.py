from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    ROLE_VIEWER = 'viewer'
    ROLE_CHALLENGER = 'challenger'
    ROLE_CHOICES = [
        (ROLE_VIEWER, 'Viewer'),
        (ROLE_CHALLENGER, 'Challenger'),
    ]

    CATEGORY_CHOICES = [
        ('fitness', 'Fitness'),
        ('creativity', 'Creativity'),
        ('social', 'Social'),
        ('cooking', 'Cooking'),
        ('learning', 'Learning'),
        ('humor', 'Humor'),
        ('outdoors', 'Outdoors'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_VIEWER)
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    preferred_categories = models.JSONField(default=list, blank=True)

    # Privacy
    is_private = models.BooleanField(default=False)

    # Boost system
    boost_score = models.FloatField(default=0.0)
    last_post_date = models.DateTimeField(null=True, blank=True)
    current_streak = models.IntegerField(default=0)

    # Social
    followers = models.ManyToManyField(
        'self', symmetrical=False, related_name='following', blank=True
    )

    def get_follower_count(self):
        return self.followers.count()

    def get_following_count(self):
        return self.following.count()

    def can_let_community_vote(self):
        return self.get_follower_count() >= 10000

    def can_create_challenges(self):
        return self.get_follower_count() >= 20000

    def decay_boost(self):
        if not self.last_post_date:
            return
        hours_since = (timezone.now() - self.last_post_date).total_seconds() / 3600
        days_missed = int(hours_since / 24)
        if days_missed > 0:
            decay = days_missed * 5.0
            self.boost_score = max(0.0, self.boost_score - decay)
            self.save(update_fields=['boost_score'])

    def add_boost(self, challenges_done):
        streak_multiplier = 1 + (self.current_streak * 0.1)
        gain = challenges_done * 10.0 * streak_multiplier
        self.boost_score = min(100.0, self.boost_score + gain)
        self.last_post_date = timezone.now()
        self.save(update_fields=['boost_score', 'last_post_date'])

    def __str__(self):
        return self.username


class DailyCommitment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='commitments')
    date = models.DateField()
    count_goal = models.IntegerField(default=1)
    count_done = models.IntegerField(default=0)

    class Meta:
        unique_together = ('user', 'date')

    def is_complete(self):
        return self.count_done >= self.count_goal

    def __str__(self):
        return f"{self.user.username} - {self.date} ({self.count_done}/{self.count_goal})"


class FollowRequest(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_requests')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_requests')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('sender', 'receiver')

    def __str__(self):
        return f"{self.sender} → {self.receiver}"
