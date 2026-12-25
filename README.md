# Daily Challenge — Django Productivity & Habit-Tracking Website

Daily Challenge is a web-based productivity and habit-tracking website built with **Python, Django, HTML, CSS, JavaScript, and SQLite**. Users can create timed personal challenges, track daily progress, maintain streaks, write daily reflection notes, and unlock achievements.

## Features (Version 1)
1. **Home Page** — Introduces Daily Challenge and guides visitors to register or log in.
2. **User Authentication** — Register, log in, log out, edit profile details, and change password.
3. **Dashboard** — Overview of active challenges, today's quick check-ins, best streak, completion rate, and completed challenges.
4. **Create Challenge** — Add a title, category, description, daily goal, start date, and end date (with validation).
5. **My Challenges** — Browse all personal challenges with filters (**All**, **Active**, **Pending**, **Completed**).
6. **Challenge Details** — View daily goal, progress bar, remaining days, streak counter, interactive day-by-day grid, and daily reflection note.
7. **Daily Progress Tracking** — One-click check-in toggles (powered by JavaScript `fetch` with instant updates and form fallback).
8. **Edit & Delete Challenges** — Safely update or delete your own challenges with confirmation.
9. **Achievements** — Showcase completed challenges, total days logged, best streak, and automatically unlocked milestone badges.

## Project Structure
```text
daily_challenge_v1/
├── manage.py
├── requirements.txt
├── README.md
├── daily_challenge/            # Django project settings & root URLs
└── challenges/                 # Main feature app
    ├── models.py               # Challenge & DailyLog models
    ├── forms.py                # Auth, Profile & Challenge forms
    ├── views.py                # Page & AJAX progress views
    ├── urls.py                 # Website routes
    ├── admin.py                # Admin panel config
    ├── tests.py                # Automated tests
    ├── templates/challenges/   # HTML templates
    └── static/challenges/      # Custom CSS & JavaScript
```

## Setup & Run Instructions

1. **Open a terminal** inside the `daily_challenge_v1` folder.
2. **Create and activate a virtual environment** (recommended):
   - Windows (PowerShell):
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   - macOS / Linux:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Create database tables (SQLite):**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```
5. **(Optional) Create an admin account:**
   ```bash
   python manage.py createsuperuser
   ```
6. **Start the website:**
   ```bash
   python manage.py runserver
   ```
7. **Open in your browser:**
   - Website: `http://127.0.0.1:8000/`
   - Admin panel: `http://127.0.0.1:8000/admin/`

## Running Tests
```bash
python manage.py test
```
