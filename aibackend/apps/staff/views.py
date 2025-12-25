import json
from datetime import datetime
import pandas as pd
from django.http.response import HttpResponse

from django.contrib.auth import get_user_model
from django.shortcuts import render
from django.urls import reverse
from rest_framework import status, generics
from rest_framework.status import HTTP_400_BAD_REQUEST, HTTP_403_FORBIDDEN

from utils import aeser

# Create your views here.
from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from AI_Demo1 import settings
from apps.ai_auth.models import AIDepartment, UserStatusChoices
from apps.ai_auth.serializers import UserSerializer, DepartmentSerializer
from .serializers import AddStaffSerializer, ActiveStaffSerializer
from apps.ai_auth.models import AIUser
from django.core.mail import send_mail

from AI_Demo1.celery import debug_task
from .tasks import send_mail_task
from django.views import View
from django.http.response import JsonResponse
from urllib import parse
from rest_framework import exceptions
from .pagination import StaffListPagination
from rest_framework import viewsets
from rest_framework import mixins

AIUser = get_user_model()

aes = aeser.AESCipher(settings.SECRET_KEY)


class DepartmentListView(ListAPIView):
    queryset = AIDepartment.objects.all()
    serializer_class = DepartmentSerializer


# 激活用户
# 1.用户访问激活的链接，视图中可以获取到token，然后通过token去解密，获取邮箱，然后发送邮件给用户
# 2.用户点击链接，跳转到激活页面，页面中显示一个激活的按钮，点击按钮，发送一个请求给服务器，请求中包含token，服务器收到请求后，解密token，获取邮箱，然后给用户发送邮件，邮件中包含一个激活的链接，用户点击链接后，跳转到激活页面，页面中显示一个激活的按钮，点击按钮，发送一个请求给服务器，请求中包含邮箱，服务器
class ActiveStaffView(View):
    def get(self, request):
        # 获取token，并把token存储在cookie中，方便下次用户传过来
        # http://127.0.0.1:8000/staff/staff?token=kkORExakZiIlLuoOCWyz9nMNwT2RvJAIAc1SKRRChPu3UCpfOaTdazU966aVvCrH
        token = request.GET.get('token')
        response = render(request, 'active.html')
        response.set_cookie('token', token)
        return response

    def post(self, request):
        try:
            token = request.COOKIES.get('token')
            email = aes.decrypt(token)
            # 继承View时，使用data=request.POST获取
            serializer = ActiveStaffSerializer(data=request.POST)

            if serializer.is_valid():
                form_email = serializer.validated_data.get('email')
                user = serializer.validated_data.get('user')
                if email != form_email:
                    return JsonResponse({'code': 400, 'message': '邮箱不一致！'})
                user.status = UserStatusChoices.ACTIVED
                user.save()
                return JsonResponse({'code': 200, 'message': '激活成功！'})
            else:
                detail = list(serializer.errors.values())[0][0]
                return JsonResponse({'code': 400, 'message': detail})

        except Exception as e:
            print(e)
            return JsonResponse({'code': 400, 'message': 'token错误！'})


class StaffViewSet(
    viewsets.GenericViewSet,
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.UpdateModelMixin
):
    '''
    返回员工列表逻辑：
    1、如果是董事会的，那么返回所有员工
    2、如果不是董事会的，但是是部门的leader，那么就返回部门的员工
    3、如果不是董事会的，也不是部门leader，那么就抛出403错误
    '''
    queryset = AIUser.objects.all()
    pagination_class = StaffListPagination

    def update(self, request, *args, **kwargs):
        kwargs['partial'] = True
        return super().update(request, *args, **kwargs)

    def get_serializer_class(self):
        if self.request.method in ['GET', 'PUT']:
            return UserSerializer
        else:
            return AddStaffSerializer

    def get_queryset(self):
        # print(self.request.query_params)
        department_id = self.request.query_params.getlist('department_id[]')
        realname = self.request.query_params.get('realname')
        date_joined = self.request.query_params.getlist('date_joined[]')
        queryset = self.queryset
        user = self.request.user
        if user.department.name != '董事会':
            if user.uid != user.department.leader.uid:
                print(user.department.leader.uid)
                raise exceptions.PermissionDenied
            else:
                queryset = queryset.filter(department_id__in=department_id)
        if department_id:
            queryset = queryset.filter(department_id=user.department.id)
        if realname:
            queryset = queryset.filter(realname__icontains=realname)
        if date_joined:
            # ['2024-01-01','2024-02-01']
            try:
                # 转换日期格式
                start_date = datetime.strptime(date_joined[0], "%Y-%m-%d")
                end_date = datetime.strptime(date_joined[1], "%Y-%m-%d")
                # 包含结束日期的全天时间
                end_date = end_date.replace(hour=23, minute=59, second=59)
                queryset = queryset.filter(date_joined__range=(start_date, end_date))
            except ValueError:
                raise exceptions.ValidationError(detail={
                    "date_joined": "日期格式错误，请使用YYYY-MM-DD格式"
                })
        return queryset.all()

    def create(self, request, *args, **kwargs):
        serializer = AddStaffSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            realname = serializer.validated_data['realname']
            email = serializer.validated_data['email']
            password = serializer.validated_data['password']
            user = AIUser.objects.create_user(realname=realname, email=email, password=password)
            department = request.user.department
            user.department = department
            user.save()
            self.send_active_email(email)
            return Response()
        else:
            return Response(data={'detail': list(serializer.errors.values())[0][0]}, status=status.HTTP_400_BAD_REQUEST)

    def send_active_email(self, email):
        # 加密
        token = aes.encrypt(email)
        # 将视图反转成为链接 /staff/active?token=xxx
        active_path = reverse('staff:staff_active') + '?' + parse.urlencode({'token': token})
        # http://127.0.0.1:8000/staff/active?token=xxx
        active_url = self.request.build_absolute_uri(active_path)

        # 发送一个链接，让用户点击这个连接后，跳转到激活的页面，才能激活
        # 为了区分用户，在发送链接邮件中，该链接中应该要包含这个用户的邮箱
        # 针对邮箱要进行加密：AES算法
        # message = f"请点击以下链接激活账号：{active_url}"
        message = f"请点击以下链接激活账号：{active_url}"
        subject = '【智能OA助手】账户激活'
        '''同步执行'''
        # send_mail(f'【智能OA助手】账户激活', recipient_list=[email], message=message,
        #           from_email=settings.DEFAULT_FROM_EMAIL)

        send_mail_task.delay(email, subject, message)


class StaffDownloadView(APIView):
    def get(self, request):
        # /staff/download?pks=['id1','id2']
        # ['id1','id2'] -> json格式的字符串
        pks = request.query_params.get('pks')
        try:
            pks = json.loads(pks)
        except Exception:
            return Response({'detail': "员工参数错误"}, status=HTTP_400_BAD_REQUEST)

        try:
            current_user = request.user
            queryset = AIUser.objects

            if current_user.department.name != '董事会':
                if current_user.department.leader != current_user.uid:
                    return Response({'detail': "只有董事会或领导才拥有权限下载!"}, status=HTTP_403_FORBIDDEN)
                else:
                    # 如果是部门的leader，那么就先过滤本部门的员工
                    queryset = queryset.filter(department_id=current_user.department_id)

            queryset = queryset.filter(pk__in=pks)
            result = queryset.values("realname", "email", "department__name", "date_joined", "status")

            staff_df = pd.DataFrame(list(result))

            # 状态列转换（关键修改）
            status_mapping = {1: "正常", 2: "未激活", 3: "已锁定"}
            staff_df['status'] = staff_df['status'].map(status_mapping)

            staff_df = staff_df.rename(
                columns={"realname": "姓名", "email": "邮箱", "department__name": "部门", "date_joined": "入职日期",
                         "status": "状态"})
            response = HttpResponse(content_type='application/xlsx')
            response['Content-Disposition'] = 'attachment;filename="员工信息.xlsx'

            # 把staff_df写入到response中
            with pd.ExcelWriter(response, engine='openpyxl') as writer:
                staff_df.to_excel(writer, sheet_name='员工信息', index=False)
            return response
        except Exception as e:
            return Response({'detail': str(e)}, status=HTTP_400_BAD_REQUEST)

class TestCeleryView(APIView):
    def get(self, request):
        debug_task.delay()
        return Response({"detail": "发送成功！"})
