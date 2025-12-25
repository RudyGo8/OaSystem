from rest_framework import serializers
from .models import Schedule


class ScheduleSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.realname', read_only=True)
    priority_display = serializers.CharField(source='get_priority_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Schedule
        fields = ['id', 'user', 'user_name', 'title', 'description', 'priority', 'priority_display',
                  'status', 'status_display', 'start_time', 'end_time', 'is_reminder', 
                  'created_at', 'updated_at', 'completed_at']
        read_only_fields = ['id', 'user', 'created_at', 'updated_at', 'completed_at']
