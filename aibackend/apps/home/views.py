'''
@create_time: 2025/12/25 下午12:42
@Author: GeChao
@File: views.py
'''
from rest_framework import status
from rest_framework.views import APIView
from apps.inform.models import Inform, InformRead
from apps.inform.serializers import InformSerializer
from django.db.models import Q
from django.db.models import Prefetch
from rest_framework.response import Response
from apps.absent.models import Absent
from apps.absent.serializers import AbsentSerializer
from apps.ai_auth.models import AIDepartment
from django.db.models import Count
from django.views.decorators.cache import cache_page
from django.utils.decorators import method_decorator


# 函数视图，直接使用装饰器
@cache_page(60 * 15)
def cache_demo_view(request):
    pass


class LatestInformView(APIView):
    '''返回最新的10条通知，缓存15分钟'''

    @method_decorator(cache_page(60 * 15))
    def get(self, request):
        current_user = request.user
        # 返回公共的，或者是我所在的部门能看到的通知
        Informs = Inform.objects.prefetch_related(
            Prefetch('inform_reads', queryset=InformRead.objects.filter(user_id=current_user.uid)), "departments").filter(
            Q(public=True) | Q(departments=current_user.department))[:10]
        serializer = InformSerializer(Informs, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class LatestAbsentView(APIView):
    '''返回最新的请假信息'''

    @method_decorator(cache_page(60 * 15))
    def get(self, request):
        # 董事会的人，可以看到所有人的考勤。非董事会的人，只能看到自己部门的考勤信息
        current_user = request.user
        queryset = Absent.objects
        if current_user.department.name != '董事会':
            queryset = queryset.filter(request__department_id=current_user.department_id)
        queryset = queryset.all().order_by('-create_time')[:10]
        serializer = AbsentSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class DepartmentStaffCountView(APIView):
    '''部门人数'''

    @method_decorator(cache_page(60 * 15))
    def get(self, request):
        rows = AIDepartment.objects.annotate(staff_count=Count('staffs')).order_by('id').values("name", "staff_count")
        # print(rows)
        print('='*10)
        return Response(rows, status=status.HTTP_200_OK)
