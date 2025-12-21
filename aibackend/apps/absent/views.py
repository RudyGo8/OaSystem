from django.shortcuts import render

from rest_framework import generics, mixins, views, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.absent import serializers
from apps.absent.models import Absent, AbsentType
from apps.absent.serializers import AbsentTypeSerializer
from .utils import get_response
from ..ai_auth.serializers import UserSerializer


# Create your views here.
# 1. 发起考勤
# 2. 处理考勤
# 3. 查看自己考勤列表(list?who=my)
# 4. 查看下属的考勤列表(list?who=sub)

class AbsentViewSet(mixins.CreateModelMixin,
                    mixins.UpdateModelMixin,
                    mixins.ListModelMixin,
                    viewsets.GenericViewSet):
    queryset = Absent.objects.all()
    serializer_class = serializers.AbsentSerializer

    def update(self, request, *args, **kwargs):
        '''
        默认情况下，修改需要上传所以参数
        如果只想修改一部分数据，可以在kwargs中设置partial=True
        '''

        kwargs['partial'] = True
        return super().update(request, *args, **kwargs)

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()

        who = request.query_params.get('who')
        if who and who == 'sub':
            result = queryset.filter(responder=request.user)
        else:
            result = queryset.filter(requester=request.user)
        # result 代表符合要求数据, paginate_queryset是分页的逻辑处理；get_paginated_response 除了返回序列化后的数据外，还会返回总数据多少，上一页url是什么
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(result, many=True)
        return Response(data=serializer.data)

    # 1.请假类型


class AbsentTypeView(APIView):
    def get(self, request, *args, **kwargs):
        types = AbsentType.objects.all()
        serializer = AbsentTypeSerializer(types, many=True)
        return Response(serializer.data)

    def post(self, request, *args, **kwargs):
        serializer = AbsentTypeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    # 2.显示审批者


class Responder(APIView):
    def get(self, request, *args, **kwargs):
        responder = get_response(request)
        serializer = UserSerializer(responder)
        return Response(data=serializer.data)
