from django.contrib import admin
from .models import Schedule

@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'priority', 'status', 'start_time', 'created_at']
    list_filter = ['priority', 'status', 'start_time']
    search_fields = ['title', 'description', 'user__realname']
