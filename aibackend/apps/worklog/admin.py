from django.contrib import admin
from .models import WorkLog

@admin.register(WorkLog)
class WorkLogAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'log_type', 'log_date', 'created_at']
    list_filter = ['log_type', 'log_date']
    search_fields = ['title', 'content', 'author__realname']
