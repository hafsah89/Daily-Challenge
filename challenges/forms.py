from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from django.utils import timezone

from .models import Challenge


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=60, required=False)
    last_name = forms.CharField(max_length=60, required=False)

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class StyledLoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class ChallengeForm(forms.ModelForm):
    class Meta:
        model = Challenge
        fields = ("title", "category", "daily_goal", "description", "start_date", "end_date")
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g., 21-Day Coding Habit"}),
            "category": forms.Select(attrs={"class": "form-control"}),
            "daily_goal": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g., Practice Python for 45 minutes"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Why does this challenge matter to you?"}),
            "start_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "end_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk and not self.initial.get("start_date"):
            today = timezone.localdate()
            self.initial["start_date"] = today
            self.initial["end_date"] = today + timezone.timedelta(days=13)
