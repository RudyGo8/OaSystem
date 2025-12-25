from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import Schedule
from .serializers import ScheduleSerializer


class ScheduleViewSet(viewsets.ModelViewSet):
    """日程管理视图集"""
    queryset = Schedule.objects.all()
    serializer_class = ScheduleSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """只返回当前用户的日程"""
        queryset = Schedule.objects.filter(user=self.request.user)
        
        # 查询参数：status=pending/completed
        status_param = self.request.query_params.get('status')
        if status_param == 'pending':
            queryset = queryset.filter(status=1)
        elif status_param == 'completed':
            queryset = queryset.filter(status=2)
        
        return queryset
    
    def perform_create(self, serializer):
        """创建日程时自动设置用户"""
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """标记为完成"""
        schedule = self.get_object()
        schedule.status = 2  # COMPLETED
        schedule.completed_at = timezone.now()
        schedule.save()
        serializer = self.get_serializer(schedule)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def today(self, request):
        """今日日程"""
        today = timezone.now().date()
        schedules = Schedule.objects.filter(
            user=request.user,
            start_time__date=today,
            status=1
        )
        serializer = self.get_serializer(schedules, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """日程统计"""
        user = request.user
        all_schedules = Schedule.objects.filter(user=user)
        
        stats = {
            'total': all_schedules.count(),
            'pending': all_schedules.filter(status=1).count(),
            'completed': all_schedules.filter(status=2).count(),
            'high_priority': all_schedules.filter(priority=3).count(),
        }
        
        return Response(stats)
