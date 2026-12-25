from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Challenge, DailyLog


class DailyChallengeTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="amina",
            email="amina@example.com",
            password="StrongPassword123!",
        )
        self.today = timezone.localdate()
        self.challenge = Challenge.objects.create(
            user=self.user,
            title="10-Day Python Habit",
            category="Coding",
            daily_goal="Write Python code for 30 minutes",
            start_date=self.today - timedelta(days=2),
            end_date=self.today + timedelta(days=7),
        )

    def test_home_page_loads(self):
        response = self.client.get(reverse("challenges:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Daily Challenge")

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("challenges:dashboard"))
        self.assertEqual(response.status_code, 302)

    def test_challenge_validation_rejects_invalid_dates(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("challenges:challenge_create"),
            {
                "title": "Bad Dates",
                "category": "Study",
                "daily_goal": "Read notes",
                "description": "",
                "start_date": self.today.isoformat(),
                "end_date": (self.today - timedelta(days=1)).isoformat(),
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Challenge.objects.filter(title="Bad Dates").exists())

    def test_toggle_daily_log_ajax(self):
        self.client.force_login(self.user)
        url = reverse(
            "challenges:toggle_daily_log",
            kwargs={"pk": self.challenge.pk, "log_date": self.today.isoformat()},
        )
        response = self.client.post(url, HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data["ok"])
        self.assertTrue(data["is_completed"])
        self.assertEqual(data["completed_days"], 1)
        self.assertTrue(
            DailyLog.objects.filter(
                challenge=self.challenge, date=self.today, is_completed=True
            ).exists()
        )
