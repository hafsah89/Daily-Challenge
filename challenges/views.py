from datetime import date, timedelta

from django.contrib import messages
from django.contrib.auth import login, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import ChallengeForm, ProfileForm, RegisterForm
from .models import Challenge, DailyLog


def home(request):
    """Public landing page introducing Daily Challenge."""
    return render(request, "challenges/home.html")


def register_view(request):
    """Register a new user account and log them in."""
    if request.user.is_authenticated:
        return redirect("challenges:dashboard")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to Daily Challenge, {user.username}!")
            return redirect("challenges:dashboard")
    else:
        form = RegisterForm()

    return render(request, "challenges/auth/register.html", {"form": form})


@login_required
def profile_view(request):
    """Allow users to update their profile details and password."""
    profile_form = ProfileForm(instance=request.user)
    password_form = PasswordChangeForm(user=request.user)
    for field in password_form.fields.values():
        field.widget.attrs.setdefault("class", "form-control")

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "update_profile":
            profile_form = ProfileForm(request.POST, instance=request.user)
            if profile_form.is_valid():
                profile_form.save()
                messages.success(request, "Profile updated successfully.")
                return redirect("challenges:profile")
        elif action == "change_password":
            password_form = PasswordChangeForm(user=request.user, data=request.POST)
            for field in password_form.fields.values():
                field.widget.attrs.setdefault("class", "form-control")
            if password_form.is_valid():
                user = password_form.save()
                update_session_auth_hash(request, user)
                messages.success(request, "Password changed successfully.")
                return redirect("challenges:profile")

    return render(
        request,
        "challenges/auth/profile.html",
        {"profile_form": profile_form, "password_form": password_form},
    )


def _compute_stats(challenges):
    active = [c for c in challenges if c.status == "Active"]
    pending = [c for c in challenges if c.status == "Pending"]
    completed = [c for c in challenges if c.status == "Completed"]
    done_today = sum(1 for c in active if c.today_completed)
    total_completed_days = sum(c.completed_days for c in challenges)
    total_possible_days = sum(c.total_days for c in challenges)
    overall_percent = (
        round((total_completed_days / total_possible_days) * 100)
        if total_possible_days
        else 0
    )
    best_streak = max((c.current_streak for c in challenges), default=0)
    return {
        "active": active,
        "pending": pending,
        "completed": completed,
        "done_today": done_today,
        "total_completed_days": total_completed_days,
        "overall_percent": overall_percent,
        "best_streak": best_streak,
    }


@login_required
def dashboard(request):
    """Overview of stats, active challenges, and today's quick check-ins."""
    today = timezone.localdate()
    challenges = list(
        Challenge.objects.filter(user=request.user).prefetch_related("daily_logs")
    )
    stats = _compute_stats(challenges)
    return render(
        request,
        "challenges/dashboard.html",
        {
            "today": today,
            "today_iso": today.isoformat(),
            "stats": stats,
            "active_challenges": stats["active"],
            "total_challenges": len(challenges),
        },
    )


@login_required
def challenge_list(request):
    """List all personal challenges with status filter tabs."""
    selected_filter = request.GET.get("status", "All")
    valid_filters = ["All", "Active", "Pending", "Completed"]
    if selected_filter not in valid_filters:
        selected_filter = "All"

    challenges = list(
        Challenge.objects.filter(user=request.user).prefetch_related("daily_logs")
    )
    if selected_filter != "All":
        challenges = [c for c in challenges if c.status == selected_filter]

    return render(
        request,
        "challenges/challenge_list.html",
        {
            "challenges": challenges,
            "selected_filter": selected_filter,
            "filters": valid_filters,
        },
    )


@login_required
def challenge_create(request):
    """Create a new personal challenge."""
    if request.method == "POST":
        form = ChallengeForm(request.POST)
        if form.is_valid():
            challenge = form.save(commit=False)
            challenge.user = request.user
            challenge.save()
            messages.success(request, f'Challenge "{challenge.title}" created!')
            return redirect("challenges:challenge_detail", pk=challenge.pk)
    else:
        form = ChallengeForm()

    return render(
        request,
        "challenges/challenge_form.html",
        {"form": form, "mode": "Create"},
    )


@login_required
def challenge_edit(request, pk):
    """Edit an existing challenge owned by the current user."""
    challenge = get_object_or_404(Challenge, pk=pk, user=request.user)
    if request.method == "POST":
        form = ChallengeForm(request.POST, instance=challenge)
        if form.is_valid():
            form.save()
            messages.success(request, f'Challenge "{challenge.title}" updated.')
            return redirect("challenges:challenge_detail", pk=challenge.pk)
    else:
        form = ChallengeForm(instance=challenge)

    return render(
        request,
        "challenges/challenge_form.html",
        {"form": form, "mode": "Edit", "challenge": challenge},
    )


@login_required
def challenge_delete(request, pk):
    """Confirm and delete a challenge owned by the current user."""
    challenge = get_object_or_404(Challenge, pk=pk, user=request.user)
    if request.method == "POST":
        title = challenge.title
        challenge.delete()
        messages.success(request, f'Challenge "{title}" deleted.')
        return redirect("challenges:challenge_list")

    return render(
        request,
        "challenges/challenge_confirm_delete.html",
        {"challenge": challenge},
    )


@login_required
def challenge_detail(request, pk):
    """Show challenge details, interactive day-by-day grid, and daily note."""
    challenge = get_object_or_404(Challenge, pk=pk, user=request.user)
    today = timezone.localdate()

    logs_by_date = {log.date: log for log in challenge.daily_logs.all()}
    days = []
    for offset in range(challenge.total_days):
        day_date = challenge.start_date + timedelta(days=offset)
        log = logs_by_date.get(day_date)
        days.append(
            {
                "number": offset + 1,
                "date": day_date,
                "iso": day_date.isoformat(),
                "is_today": day_date == today,
                "is_completed": bool(log and log.is_completed),
                "note": log.note if log else "",
            }
        )

    today_in_range = challenge.ensure_date_in_range(today)
    today_note = logs_by_date[today].note if today in logs_by_date else ""

    return render(
        request,
        "challenges/challenge_detail.html",
        {
            "challenge": challenge,
            "days": days,
            "today": today,
            "today_iso": today.isoformat(),
            "today_in_range": today_in_range,
            "today_note": today_note,
        },
    )


@login_required
@require_POST
def toggle_daily_log(request, pk, log_date):
    """Toggle completion status for a specific date (supports AJAX & standard POST)."""
    challenge = get_object_or_404(Challenge, pk=pk, user=request.user)
    try:
        target_date = date.fromisoformat(log_date)
    except ValueError:
        return JsonResponse({"error": "Invalid date format."}, status=400)

    if not challenge.ensure_date_in_range(target_date):
        return JsonResponse({"error": "Date is outside this challenge range."}, status=400)

    log, _ = DailyLog.objects.get_or_create(challenge=challenge, date=target_date)
    log.is_completed = not log.is_completed
    log.save()

    is_ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest"
    if is_ajax:
        return JsonResponse(
            {
                "ok": True,
                "date": target_date.isoformat(),
                "is_completed": log.is_completed,
                "completed_days": challenge.completed_days,
                "total_days": challenge.total_days,
                "progress_percent": challenge.progress_percent,
                "current_streak": challenge.current_streak,
                "days_remaining": challenge.days_remaining,
                "status": challenge.status,
            }
        )

    next_url = request.POST.get("next")
    if next_url:
        return redirect(next_url)
    return redirect("challenges:challenge_detail", pk=challenge.pk)


@login_required
@require_POST
def save_daily_note(request, pk, log_date):
    """Save an optional daily reflection note for a specific date."""
    challenge = get_object_or_404(Challenge, pk=pk, user=request.user)
    try:
        target_date = date.fromisoformat(log_date)
    except ValueError:
        messages.error(request, "Invalid date.")
        return redirect("challenges:challenge_detail", pk=challenge.pk)

    if not challenge.ensure_date_in_range(target_date):
        messages.error(request, "Date is outside this challenge range.")
        return redirect("challenges:challenge_detail", pk=challenge.pk)

    note_text = request.POST.get("note", "").strip()
    log, _ = DailyLog.objects.get_or_create(challenge=challenge, date=target_date)
    log.note = note_text
    log.save()
    messages.success(request, "Daily reflection note saved.")
    return redirect("challenges:challenge_detail", pk=challenge.pk)


@login_required
def achievements(request):
    """Display unlocked badges, stats, and completed challenges."""
    challenges = list(
        Challenge.objects.filter(user=request.user).prefetch_related("daily_logs")
    )
    stats = _compute_stats(challenges)

    badges = [
        {
            "title": "First Step",
            "description": "Create your first personal challenge.",
            "unlocked": len(challenges) >= 1,
            "icon": "flag",
            "tone": "indigo",
        },
        {
            "title": "7-Day Streak",
            "description": "Keep any challenge going for 7 consecutive days.",
            "unlocked": stats["best_streak"] >= 7,
            "icon": "flame",
            "tone": "amber",
        },
        {
            "title": "Finisher",
            "description": "Complete at least one challenge.",
            "unlocked": len(stats["completed"]) >= 1,
            "icon": "trophy",
            "tone": "emerald",
        },
        {
            "title": "Consistency Pro",
            "description": "Log 25 or more total completed days.",
            "unlocked": stats["total_completed_days"] >= 25,
            "icon": "award",
            "tone": "purple",
        },
    ]

    return render(
        request,
        "challenges/achievements.html",
        {
            "stats": stats,
            "badges": badges,
            "completed_challenges": stats["completed"],
        },
    )
