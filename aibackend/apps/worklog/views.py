from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from .models import WorkLog
from .serializers import WorkLogSerializer


class WorkLogViewSet(viewsets.ModelViewSet):
    """工作日志视图集"""
    queryset = WorkLog.objects.all()
    serializer_class = WorkLogSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """根据权限返回不同的日志"""
        user = self.request.user
        queryset = WorkLog.objects.select_related('author', 'author__department')
        
        # 查询参数：who=my 查看自己的，who=sub 查看下属的
        who = self.request.query_params.get('who', 'my')
        
        if who == 'sub':
            # 查看下属日志（领导权限）
            if user.department and (user.department.leader == user or user.department.manager == user):
                # 查询同部门的下属
                return queryset.filter(author__department=user.department).exclude(author=user)
            else:
                return queryset.none()
        else:
            # 查看自己的日志
            return queryset.filter(author=user)
    
    def perform_create(self, serializer):
        """创建日志时自动设置作者"""
        serializer.save(author=self.request.user)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """日志统计"""
        user = request.user
        my_logs = WorkLog.objects.filter(author=user)
        
        stats = {
            'total': my_logs.count(),
            'daily': my_logs.filter(log_type=1).count(),
            'weekly': my_logs.filter(log_type=2).count(),
            'monthly': my_logs.filter(log_type=3).count(),
        }
        
        return Response(stats)
