from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .forms import StyledLoginForm

app_name = "challenges"

urlpatterns = [
    path("", views.home, name="home"),
    # Authentication & Account
    path("register/", views.register_view, name="register"),
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="challenges/auth/login.html",
            authentication_form=StyledLoginForm,
            redirect_authenticated_user=True,
        ),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("profile/", views.profile_view, name="profile"),
    # Main Website Views
    path("dashboard/", views.dashboard, name="dashboard"),
    path("challenges/", views.challenge_list, name="challenge_list"),
    path("challenges/new/", views.challenge_create, name="challenge_create"),
    path("challenges/<int:pk>/", views.challenge_detail, name="challenge_detail"),
    path("challenges/<int:pk>/edit/", views.challenge_edit, name="challenge_edit"),
    path("challenges/<int:pk>/delete/", views.challenge_delete, name="challenge_delete"),
    path(
        "challenges/<int:pk>/toggle/<str:log_date>/",
        views.toggle_daily_log,
        name="toggle_daily_log",
    ),
    path(
        "challenges/<int:pk>/note/<str:log_date>/",
        views.save_daily_note,
        name="save_daily_note",
    ),
    path("achievements/", views.achievements, name="achievements"),
]
