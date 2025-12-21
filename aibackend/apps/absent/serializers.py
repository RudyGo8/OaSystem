'''
@create_time: 2025/12/6 下午10:40
@Author: GeChao
@File: serializers.py
'''
from rest_framework import serializers, exceptions
from .models import Absent, AbsentType, AbsentStatusChoices
from apps.ai_auth.serializers import UserSerializer
from .utils import get_response


class AbsentTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = AbsentType
        fields = '__all__'


class AbsentSerializer(serializers.ModelSerializer):
    # read_only 只会在ORM模型序列化可见，如创建时间、更新时间  python对象转json
    # write_only 反序列化可见，如密码 前端的json转python对象 只有data校验才能用到
    absent_type = AbsentTypeSerializer(read_only=True)
    absent_type_id = serializers.IntegerField(write_only=True)
    requester = UserSerializer(read_only=True)
    responder = UserSerializer(read_only=True)

    class Meta:
        model = Absent
        fields = '__all__'
        # fields = ['absent_type', 'absent_type_id', 'requester', 'responder']

    # 验证absent_type_id是否在数据库中存在
    def validate_absent_type_id(self, value):
        if not AbsentType.objects.filter(id=value).exists():
            raise exceptions.ValidationError('考勤类型不存在')
        return value

    def create(self, validated_data):
        request = self.context['request']
        user = request.user
        responder = get_response(request)
        if responder is None:
            validated_data['status'] = AbsentStatusChoices.PASSED
        else:
            validated_data['status'] = AbsentStatusChoices.AUDITING
        absent = Absent.objects.create(**validated_data, requester=user, responder=responder)
        return absent

    def update(self, instance, validated_data):
        '''
        如果状态不是审批中，报异常：不能修改已经确定的请假数据
        如果审批者不是使用者，报异常：您无权处理此考勤
        把状态和响应内容保存，返回
        '''
        if instance.status != AbsentStatusChoices.AUDITING:
            raise exceptions.APIException('不能修改已经确定的请假数据')
        request = self.context['request']
        user = request.user
        if user.id != instance.responder.id:
            raise exceptions.AuthenticationFailed('您无权处理此考勤')
        if 'status' in validated_data:
            instance.status = validated_data['status']
        if 'response_content' in validated_data:
            instance.response_content = validated_data['response_content']
        instance.save()
        return instance
