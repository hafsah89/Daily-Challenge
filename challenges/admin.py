from django.contrib import admin

from .models import Challenge, DailyLog


class DailyLogInline(admin.TabularInline):
    model = DailyLog
    extra = 0
    fields = ("date", "is_completed", "note")


@admin.register(Challenge)
class ChallengeAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "category", "start_date", "end_date", "status")
    list_filter = ("category", "start_date", "end_date")
    search_fields = ("title", "description", "daily_goal", "user__username")
    inlines = [DailyLogInline]


@admin.register(DailyLog)
class DailyLogAdmin(admin.ModelAdmin):
    list_display = ("challenge", "date", "is_completed", "updated_at")
    list_filter = ("is_completed", "date")
    search_fields = ("challenge__title", "note")
