from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from challenges.models import Post
from users.models import User, DailyCommitment


@login_required
def home(request):
    request.user.decay_boost()

    following_ids = list(request.user.following.values_list('pk', flat=True))
    following_ids.append(request.user.pk)

    # Get regular posts
    posts = list(Post.objects.filter(
        user__id__in=following_ids
    ).select_related('user', 'challenge').prefetch_related('likes', 'comments', 'reposts').order_by(
        '-user__boost_score', '-created_at'
    ))

    # Get reposts from followed users
    from challenges.models import Repost
    reposts = Repost.objects.filter(
        user__id__in=following_ids
    ).select_related('user', 'post', 'post__user', 'post__challenge').prefetch_related(
        'post__likes', 'post__comments', 'post__reposts'
    ).order_by('-user__boost_score', '-created_at')

    # Merge and tag each item
    feed_items = []
    post_ids_seen = set()

    for repost in reposts:
        repost.post.reposted_by = repost.user.username
        repost.post.repost_time = repost.created_at
        feed_items.append(repost.post)
        post_ids_seen.add(repost.post.pk)

    for post in posts:
        post.reposted_by = None
        if post.pk not in post_ids_seen:
            feed_items.append(post)

    # Sort merged feed by boost score
    feed_items.sort(key=lambda p: (p.user.boost_score, p.created_at.timestamp()), reverse=True)

    today = timezone.now().date()
    commitment = DailyCommitment.objects.filter(user=request.user, date=today).first()
    unread_count = request.user.notifications.filter(is_read=False).count()

    return render(request, 'feed/home.html', {
        'posts': feed_items,
        'commitment': commitment,
        'unread_count': unread_count,
    })


@login_required
def explore(request):
    # All posts sorted by boost score of the poster
    category = request.GET.get('category', '')
    posts = Post.objects.select_related('user', 'challenge').prefetch_related('likes', 'comments')
    if category:
        posts = posts.filter(challenge__category=category)
    posts = posts.order_by('-user__boost_score', '-created_at')

    from challenges.models import Challenge
    categories = Challenge.CATEGORY_CHOICES

    return render(request, 'feed/explore.html', {
        'posts': posts,
        'categories': categories,
        'active_category': category,
    })


@login_required
def leaderboard(request):
    top_challengers = User.objects.filter(
        role='challenger'
    ).order_by('-boost_score')[:20]
    return render(request, 'feed/leaderboard.html', {'top_challengers': top_challengers})
