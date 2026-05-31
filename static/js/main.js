console.log('main.js loaded');

const csrf = () => document.cookie.match(/csrftoken=([^;]+)/)?.[1] || '';

// Like toggle
document.addEventListener('click', function(e) {
  const btn = e.target.closest('.like-btn');
  if (!btn) return;
  e.preventDefault();
  fetch('/challenges/like/' + btn.dataset.postId + '/', {
    method: 'POST', headers: { 'X-CSRFToken': csrf() }
  })
  .then(r => r.json())
  .then(data => {
    btn.classList.toggle('liked', data.liked);
    const count = btn.querySelector('.like-count');
    if (count) count.textContent = data.count;
    const path = btn.querySelector('path');
    if (path) path.setAttribute('fill', data.liked ? 'currentColor' : 'none');
  });
});

// Repost toggle
document.addEventListener('click', function(e) {
  const btn = e.target.closest('.repost-btn');
  if (!btn) return;
  e.preventDefault();
  e.stopPropagation();
  fetch('/challenges/repost/' + btn.dataset.postId + '/', {
    method: 'POST', headers: { 'X-CSRFToken': csrf() }
  })
  .then(r => r.json())
  .then(data => {
    btn.classList.toggle('reposted', data.reposted);
    const count = btn.querySelector('.repost-count');
    if (count) count.textContent = data.count;
    const icon = btn.querySelector('.tiktok-action-icon');
    if (icon) icon.style.background = data.reposted ? 'rgba(255,225,53,0.5)' : 'rgba(255,255,255,0.15)';
  });
});

// Comment toggle — works for both feed (display style) and cards (CSS class)
document.addEventListener('click', function(e) {
  const btn = e.target.closest('.comment-toggle-btn');
  if (!btn) return;
  const section = document.getElementById('comments-' + btn.dataset.postId);
  if (!section) return;
  if (section.classList.contains('comments-section')) {
    section.classList.toggle('open');
  } else {
    section.style.display = section.style.display === 'none' ? 'block' : 'none';
  }
});

// Auto-hide alerts
document.querySelectorAll('.alert').forEach(a => {
  setTimeout(() => {
    a.style.transition = 'opacity 0.4s';
    a.style.opacity = '0';
    setTimeout(() => a.remove(), 400);
  }, 3000);
});
