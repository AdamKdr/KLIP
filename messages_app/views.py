from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Q
from django.views.decorators.http import require_POST
from users.models import User
from challenges.models import Message, Repost, Post, Notification


@login_required
def inbox_view(request):
    all_msgs = Message.objects.filter(
        Q(sender=request.user) | Q(receiver=request.user)
    ).order_by('-created_at').select_related('sender', 'receiver')

    seen = set()
    conversations = []
    for msg in all_msgs:
        other = msg.receiver if msg.sender == request.user else msg.sender
        if other.pk not in seen:
            seen.add(other.pk)
            unread = Message.objects.filter(sender=other, receiver=request.user, is_read=False).count()
            conversations.append({'user': other, 'last_msg': msg, 'unread': unread})

    return render(request, 'messages/inbox.html', {'conversations': conversations})


@login_required
def conversation_view(request, username):
    other = get_object_or_404(User, username=username)
    Message.objects.filter(sender=other, receiver=request.user, is_read=False).update(is_read=True)

    msgs = Message.objects.filter(
        Q(sender=request.user, receiver=other) | Q(sender=other, receiver=request.user)
    ).order_by('created_at').select_related('sender', 'receiver', 'shared_post', 'shared_post__user', 'shared_post__challenge')

    all_msgs = Message.objects.filter(
        Q(sender=request.user) | Q(receiver=request.user)
    ).order_by('-created_at').select_related('sender', 'receiver')
    seen = set()
    conversations = []
    for msg in all_msgs:
        u = msg.receiver if msg.sender == request.user else msg.sender
        if u.pk not in seen:
            seen.add(u.pk)
            unread = Message.objects.filter(sender=u, receiver=request.user, is_read=False).count()
            conversations.append({'user': u, 'last_msg': msg, 'unread': unread})

    return render(request, 'messages/conversation.html', {
        'other': other,
        'messages': msgs,
        'conversations': conversations,
    })


@login_required
def send_message(request, username):
    other = get_object_or_404(User, username=username)
    if request.method == 'POST':
        text = request.POST.get('text', '').strip()
        post_id = request.POST.get('shared_post_id')
        shared_post = None
        if post_id:
            shared_post = Post.objects.filter(pk=post_id).first()
        if text or shared_post:
            Message.objects.create(
                sender=request.user,
                receiver=other,
                text=text,
                shared_post=shared_post,
            )
    return redirect('messages:conversation', username=username)


@login_required
@require_POST
def react_message(request, message_id):
    msg = get_object_or_404(Message, pk=message_id)
    if request.user not in [msg.sender, msg.receiver]:
        return JsonResponse({'error': 'forbidden'}, status=403)
    emoji = request.POST.get('emoji', '')
    if emoji:
        reactions = msg.reactions or {}
        if emoji in reactions:
            reactions[emoji] = max(0, reactions[emoji] - 1)
            if reactions[emoji] == 0:
                del reactions[emoji]
        else:
            reactions[emoji] = reactions.get(emoji, 0) + 1
        msg.reactions = reactions
        msg.save(update_fields=['reactions'])
    return JsonResponse({'reactions': msg.reactions})


@login_required
def share_post_to_dm(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if request.method == 'POST':
        username = request.POST.get('username')
        other = get_object_or_404(User, username=username)
        Message.objects.create(
            sender=request.user,
            receiver=other,
            text=request.POST.get('text', ''),
            shared_post=post,
        )
        return redirect('messages:conversation', username=username)
    users = request.user.following.all()
    return render(request, 'messages/share_post.html', {'post': post, 'users': users})
