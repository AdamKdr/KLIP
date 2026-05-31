from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_POST
from .models import Challenge, Post, Comment, Notification, Repost, Message
from users.models import DailyCommitment
import json
import os
import urllib.request


@login_required
def upload_post(request):
    if request.user.role != 'challenger':
        return redirect('feed:home')

    today = timezone.now().date()
    commitment = DailyCommitment.objects.filter(user=request.user, date=today).first()
    if not commitment:
        return redirect('users:commitment')

    challenges = Challenge.objects.filter(
        category__in=request.user.preferred_categories,
        is_active=True
    ).order_by('?')[:10]

    if request.method == 'POST':
        challenge_id = request.POST.get('challenge_id')
        caption = request.POST.get('caption', '')
        video = request.FILES.get('video')

        if not video:
            return render(request, 'challenges/upload.html', {
                'challenges': challenges, 'error': 'Please upload a video.'
            })

        challenge = Challenge.objects.filter(pk=challenge_id).first() if challenge_id else None
        Post.objects.create(
            user=request.user,
            challenge=challenge,
            video=video,
            caption=caption,
        )

        commitment.count_done += 1
        commitment.save()

        yesterday = today - timezone.timedelta(days=1)
        posted_yesterday = Post.objects.filter(
            user=request.user,
            created_at__date=yesterday
        ).exists()

        if posted_yesterday:
            request.user.current_streak += 1
        else:
            request.user.current_streak = 1
        request.user.save(update_fields=['current_streak'])
        request.user.add_boost(1)

        return redirect('feed:home')

    return render(request, 'challenges/upload.html', {'challenges': challenges, 'commitment': commitment})


@login_required
def generate_ai_challenge(request):
    categories = request.user.preferred_categories or ['fitness']
    category = categories[0] if categories else 'fitness'

    api_key = os.environ.get('ANTHROPIC_API_KEY', '')
    if not api_key:
        challenge = Challenge.objects.filter(
            category=category, source='preset', is_active=True
        ).order_by('?').first()
        if challenge:
            return JsonResponse({'title': challenge.title, 'description': challenge.description, 'category': category})
        return JsonResponse({'title': f'Do something creative in {category}!', 'description': '', 'category': category})

    try:
        payload = json.dumps({
            "model": "claude-sonnet-4-20250514",
            "max_tokens": 200,
            "messages": [{
                "role": "user",
                "content": "Generate a fun, short, specific challenge for the category '" + category + "'. It should be doable in under 2 minutes and filmable as a short video. Respond ONLY with JSON: {\"title\": \"...\", \"description\": \"...\"}"
            }]
        }).encode()

        req = urllib.request.Request(
            'https://api.anthropic.com/v1/messages',
            data=payload,
            headers={
                'Content-Type': 'application/json',
                'x-api-key': api_key,
                'anthropic-version': '2023-06-01',
            }
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read())
            text = data['content'][0]['text']
            text = text.replace('```json', '').replace('```', '').strip()
            result = json.loads(text)

        challenge = Challenge.objects.create(
            title=result.get('title', 'AI Challenge'),
            description=result.get('description', ''),
            category=category,
            source='ai',
            is_active=True,
        )
        return JsonResponse({'title': challenge.title, 'description': challenge.description, 'id': challenge.pk, 'category': category})
    except Exception as e:
        return JsonResponse({'error': str(e), 'title': f'Challenge yourself in {category}!', 'description': '', 'category': category})


@login_required
@require_POST
def like_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if request.user in post.likes.all():
        post.likes.remove(request.user)
        liked = False
    else:
        post.likes.add(request.user)
        liked = True
        if post.user != request.user:
            Notification.objects.create(
                recipient=post.user, sender=request.user,
                notif_type='like', post=post
            )
    return JsonResponse({'liked': liked, 'count': post.like_count()})


@login_required
@require_POST
def add_comment(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    text = request.POST.get('text', '').strip()
    if text:
        Comment.objects.create(post=post, user=request.user, text=text)
        if post.user != request.user:
            Notification.objects.create(
                recipient=post.user, sender=request.user,
                notif_type='comment', post=post
            )
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'ok', 'user': request.user.username, 'text': text})
    return redirect(request.META.get('HTTP_REFERER', '/'))


@login_required
def vote_challenge(request, challenge_id):
    challenge = get_object_or_404(Challenge, pk=challenge_id)
    if request.user in challenge.votes.all():
        challenge.votes.remove(request.user)
    else:
        challenge.votes.add(request.user)
    return JsonResponse({'votes': challenge.vote_count()})


@login_required
def create_custom_challenge(request):
    if not request.user.can_create_challenges():
        return redirect('feed:home')
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        category = request.POST.get('category', 'fitness')
        difficulty = request.POST.get('difficulty', 'medium')
        if title:
            Challenge.objects.create(
                title=title, description=description,
                category=category, difficulty=difficulty,
                source='custom', created_by=request.user, is_active=True
            )
            return redirect('feed:home')
    return render(request, 'challenges/create_challenge.html', {
        'categories': Challenge.CATEGORY_CHOICES,
        'difficulties': Challenge.DIFFICULTY_CHOICES,
    })


@login_required
@require_POST
def repost_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    repost, created = Repost.objects.get_or_create(user=request.user, post=post)
    if not created:
        repost.delete()
        reposted = False
    else:
        reposted = True
        if post.user != request.user:
            Notification.objects.create(
                recipient=post.user, sender=request.user,
                notif_type='like', post=post
            )
    return JsonResponse({'reposted': reposted, 'count': post.reposts.count()})
