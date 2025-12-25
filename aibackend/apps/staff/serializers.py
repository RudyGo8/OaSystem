'''
@create_time: 2025/12/21 下午10:53
@Author: GeChao
@File: serializers.py
'''
from django.core.validators import FileExtensionValidator
from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model()


class AddStaffSerializer(serializers.Serializer):
    realname = serializers.CharField(max_length=20, error_messages={'required': '请输入用户名！'})
    email = serializers.EmailField(error_messages={'required': '请输入邮箱！', 'invalid': '请输入正确格式的邮箱！'})
    password = serializers.CharField(max_length=20, error_messages={'required': '请输入密码！'})

    def validate(self, attrs):
        request = self.context.get('request')
        email = attrs.get('email')
        # 1、验证邮箱是否存在
        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError('该邮箱已存在！')

        # 2、验证当前用户是否为部门的leader
        if request.user.department.leader.uid != request.user.uid:
            raise serializers.ValidationError("\u975e\u90e8\u95e8leader\u4e0d\u80fd\u6dfb\u52a0\u5458\u5de5\uff01")

        return attrs


class ActiveStaffSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(max_length=20, error_messages={'required': '请输入密码！'})

    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')
        user = User.objects.filter(email=email).first()

        if not user or not user.check_password(password):
            raise serializers.ValidationError('邮箱或密码错误！')
        attrs['user'] = user

        return attrs


class StaffUploadSerializer(serializers.Serializer):
    file = serializers.FileField(
        validators=[FileExtensionValidator(['xlsx', 'xls'])],
        error_messages={'required': '请上传文件！'}
    )
