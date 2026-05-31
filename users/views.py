from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from .forms import RegisterForm, ProfileEditForm, DailyCommitmentForm
from .models import User, DailyCommitment, FollowRequest
from challenges.models import Post, Notification


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            cats = form.cleaned_data.get('preferred_categories', [])
            user.preferred_categories = list(cats)
            user.save()
            login(request, user)
            return redirect('feed:home')
    else:
        form = RegisterForm()
    return render(request, 'users/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('feed:home')
        messages.error(request, 'Invalid credentials.')
    return render(request, 'users/login.html')


@login_required
def logout_view(request):
    logout(request)
    return redirect('users:login')


@login_required
def profile_view(request, username):
    profile_user = get_object_or_404(User, username=username)
    profile_user.decay_boost()
    tab = request.GET.get('tab', 'posts')
    posts = profile_user.posts.order_by('-created_at')
    reposts = profile_user.reposts.select_related('post', 'post__user', 'post__challenge').order_by('-created_at')
    is_following = request.user.following.filter(pk=profile_user.pk).exists()
    has_requested = FollowRequest.objects.filter(sender=request.user, receiver=profile_user).exists()
    pending_requests = profile_user.received_requests.count() if request.user == profile_user else 0
    today = timezone.now().date()
    commitment = DailyCommitment.objects.filter(user=profile_user, date=today).first()
    return render(request, 'users/profile.html', {
        'profile_user': profile_user,
        'posts': posts,
        'reposts': reposts,
        'is_following': is_following,
        'has_requested': has_requested,
        'pending_requests': pending_requests,
        'commitment': commitment,
        'tab': tab,
        'posts_count': posts.count(),
    })


@login_required
def edit_profile_view(request):
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            user = form.save(commit=False)
            user.preferred_categories = list(form.cleaned_data.get('preferred_categories', []))
            user.is_private = 'is_private' in request.POST
            user.save()
            messages.success(request, 'Profile updated!')
            return redirect('users:profile', username=user.username)
    else:
        form = ProfileEditForm(instance=request.user,
                               initial={'preferred_categories': request.user.preferred_categories})
    return render(request, 'users/edit_profile.html', {'form': form})


@login_required
def follow_toggle(request, username):
    target = get_object_or_404(User, username=username)
    if target == request.user:
        return redirect('users:profile', username=username)
    if request.user.following.filter(pk=target.pk).exists():
        request.user.following.remove(target)
    else:
        if target.is_private:
            return redirect('users:request_follow', username=username)
        request.user.following.add(target)
        Notification.objects.create(
            recipient=target, sender=request.user, notif_type='follow'
        )
    return redirect('users:profile', username=username)


@login_required
def set_daily_commitment(request):
    if request.user.role != 'challenger':
        return redirect('feed:home')
    today = timezone.now().date()
    commitment, _ = DailyCommitment.objects.get_or_create(user=request.user, date=today)
    if request.method == 'POST':
        form = DailyCommitmentForm(request.POST)
        if form.is_valid():
            commitment.count_goal = form.cleaned_data['count_goal']
            commitment.save()
            return redirect('feed:home')
    else:
        form = DailyCommitmentForm(initial={'count_goal': commitment.count_goal})
    return render(request, 'users/commitment.html', {'form': form, 'commitment': commitment})


@login_required
def notifications_view(request):
    request.user.notifications.filter(is_read=False).update(is_read=True)
    notifs = request.user.notifications.order_by('-created_at')[:50]
    return render(request, 'users/notifications.html', {'notifs': notifs})


@login_required
def search_view(request):
    query = request.GET.get('q', '').strip()
    results = []
    if query:
        results = User.objects.filter(
            username__icontains=query
        ).exclude(pk=request.user.pk)[:20]
    return render(request, 'users/search.html', {'results': results, 'query': query})


@login_required
def follow_list_view(request, username, list_type):
    profile_user = get_object_or_404(User, username=username)
    if list_type == 'followers':
        users = profile_user.followers.all()
        title = 'Followers'
    else:
        users = profile_user.following.all()
        title = 'Following'
    return render(request, 'users/follow_list.html', {
        'profile_user': profile_user,
        'users': users,
        'title': title,
        'list_type': list_type,
    })


@login_required
def request_follow(request, username):
    target = get_object_or_404(User, username=username)
    if target == request.user:
        return redirect('users:profile', username=username)
    if not target.is_private:
        return redirect('users:follow_toggle', username=username)
    FollowRequest.objects.get_or_create(sender=request.user, receiver=target)
    Notification.objects.get_or_create(
        recipient=target, sender=request.user, notif_type='follow'
    )
    return redirect('users:profile', username=username)


@login_required
def handle_follow_request(request, request_id, action):
    freq = get_object_or_404(FollowRequest, pk=request_id, receiver=request.user)
    if action == 'accept':
        request.user.followers.add(freq.sender)
    freq.delete()
    return redirect('users:notifications')


@login_required
def follow_requests_view(request):
    reqs = request.user.received_requests.select_related('sender').order_by('-created_at')
    return render(request, 'users/follow_requests.html', {'requests': reqs})


@login_required
def following_api(request):
    users = list(request.user.following.all().values('username'))
    return JsonResponse({'users': users})
