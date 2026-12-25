from datetime import timedelta

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Challenge(models.Model):
    """Represents a timed personal habit or goal challenge."""

    CATEGORY_CHOICES = [
        ("Coding", "Coding"),
        ("Study", "Study"),
        ("Health", "Health"),
        ("Reading", "Reading"),
        ("Personal", "Personal"),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="challenges",
    )
    title = models.CharField(max_length=120)
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default="Personal",
    )
    description = models.TextField(blank=True)
    daily_goal = models.CharField(max_length=200)
    start_date = models.DateField()
    end_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} ({self.user.username})"

    def clean(self):
        super().clean()
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError("End date must be on or after the start date.")

    @property
    def total_days(self):
        return max(1, (self.end_date - self.start_date).days + 1)

    @property
    def completed_days(self):
        return self.daily_logs.filter(is_completed=True).count()

    @property
    def progress_percent(self):
        pct = round((self.completed_days / self.total_days) * 100)
        return min(100, pct)

    @property
    def status(self):
        today = timezone.localdate()
        if self.completed_days >= self.total_days or today > self.end_date:
            return "Completed"
        if today < self.start_date:
            return "Pending"
        return "Active"

    @property
    def days_remaining(self):
        today = timezone.localdate()
        if self.status == "Completed":
            return 0
        if today < self.start_date:
            return self.total_days
        return max(0, (self.end_date - today).days + 1)

    @property
    def today_completed(self):
        today = timezone.localdate()
        return self.daily_logs.filter(date=today, is_completed=True).exists()

    @property
    def current_streak(self):
        """Count consecutive completed days up to today (or yesterday if today is pending)."""
        today = timezone.localdate()
        completed_dates = set(
            self.daily_logs.filter(
                is_completed=True,
                date__lte=today,
            ).values_list("date", flat=True)
        )
        if not completed_dates:
            return 0

        cursor = today
        if cursor not in completed_dates:
            cursor = today - timedelta(days=1)

        streak = 0
        while cursor in completed_dates:
            streak += 1
            cursor -= timedelta(days=1)
        return streak

    def ensure_date_in_range(self, target_date):
        return self.start_date <= target_date <= self.end_date


class DailyLog(models.Model):
    """Stores completion state and optional reflection note for a single day."""

    challenge = models.ForeignKey(
        Challenge,
        on_delete=models.CASCADE,
        related_name="daily_logs",
    )
    date = models.DateField()
    is_completed = models.BooleanField(default=False)
    note = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["date"]
        constraints = [
            models.UniqueConstraint(
                fields=["challenge", "date"],
                name="unique_challenge_log_date",
            )
        ]

    def __str__(self):
        state = "Done" if self.is_completed else "Pending"
        return f"{self.challenge.title} - {self.date} ({state})"
