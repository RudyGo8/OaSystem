from django.shortcuts import render
from django.urls import reverse
from rest_framework import status
from utils import aeser

# Create your views here.
from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from AI_Demo1 import settings
from apps.ai_auth.models import AIDepartment
from apps.ai_auth.serializers import DepartmentSerializer
from .serializers import AddStaffSerializer
from apps.ai_auth.models import AIUser
from django.core.mail import send_mail

from AI_Demo1.celery import debug_task
from .tasks import send_mail_task

aes = aeser.AESCipher(settings.SECRET_KEY)


class DepartmentListView(ListAPIView):
    queryset = AIDepartment.objects.all()
    serializer_class = DepartmentSerializer


class StaffView(APIView):
    def post(self, request):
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
        active_path = reverse('staff:active_staff') + '?token=' + token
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




class TestCeleryView(APIView):
    def get(self, request):
        debug_task.delay()
        return Response({"detail": "发送成功！"})
