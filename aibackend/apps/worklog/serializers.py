from rest_framework import serializers
from .models import WorkLog


class WorkLogSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.realname', read_only=True)
    department_name = serializers.CharField(source='author.department.name', read_only=True, allow_null=True)
    log_type_display = serializers.CharField(source='get_log_type_display', read_only=True)
    
    class Meta:
        model = WorkLog
        fields = ['id', 'author', 'author_name', 'department_name', 'log_type', 'log_type_display', 
                  'title', 'content', 'summary', 'plan', 'log_date', 'created_at', 'updated_at']
        read_only_fields = ['id', 'author', 'created_at', 'updated_at']
