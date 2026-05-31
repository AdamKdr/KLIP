<<<<<<< HEAD
# DARE — Minimalist Challenge Platform

A Django-based short-video challenge platform where challengers earn visibility boosts by posting daily challenge videos.

## Setup

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_challenges
python manage.py createsuperuser
python manage.py runserver
```

Visit http://127.0.0.1:8000

## Environment Variables (optional)

```
ANTHROPIC_API_KEY=your_key_here   # Enables AI challenge generation
```

Set in your shell before running:
```bash
export ANTHROPIC_API_KEY=your_key_here
```

## Features

### Roles
- **Viewer** — browse, like, comment on challenge posts
- **Challenger** — set a daily goal, post challenge videos, earn boost score

### Boost System
- Each challenge posted = +10 boost (multiplied by streak bonus)
- Missing a day = -5 boost per 24h of inactivity
- Higher boost = more visibility in feeds

### Progression
- 10k followers → Community votes on your daily challenges
- 20k followers → Create your own custom challenges

### AI Challenges
- Set `ANTHROPIC_API_KEY` to enable AI-generated challenges per category
- Falls back to preset challenges if no key is set

## Project Structure

```
dare/           — Django project settings & URLs
users/          — Custom User model, profiles, follow system, notifications
challenges/     — Challenge & Post models, upload, likes, comments, AI generation
feed/           — Home feed, explore, leaderboard
templates/      — HTML templates
static/         — CSS & JS
```

## Admin
Access at /admin/ with your superuser credentials.
Default superuser: admin / (set password with `createsuperuser`)
=======
# KLIP
KLIP is a social media project that combines tiktok/reels/shorts and streaks on snapchat, it splits users into two categories (viewer and challenger), the challenger commits to a certain number of challenges(videos) per day, for each video he posts his streak gets higher, the higher the streak the more you pop up on people's home pages.
>>>>>>> e3786d005ec7d58a2d802ce571c9a19f32af751b
"# KLIP" 
