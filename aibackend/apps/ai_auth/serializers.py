'''
@create_time: 2025/11/10 下午5:11
@Author: GeChao
@File: serializers.py
'''
from rest_framework import serializers
from apps.ai_auth.models import AIUser, AIDepartment


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(max_length=20, min_length=6)

    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')

        if email and password:
            user = AIUser.objects.filter(email=email).first()
            if not user:
                raise serializers.ValidationError('请输入正确的邮箱！')
            if not user.check_password(password):
                raise serializers.ValidationError('请输入正确的密码！')
            if not user.is_active:
                raise serializers.ValidationError('用户被禁用')
            attrs['user'] = user
        else:
            raise serializers.ValidationError('用户名或密码不能为空')
        return attrs


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIDepartment
        fields = '__all__'


class UserSerializer(serializers.ModelSerializer):
    department = DepartmentSerializer()

    class Meta:
        model = AIUser
        # fields = '__all__'
        exclude = ('password', 'groups', 'user_permissions')


class ResetPwdSerializer(serializers.Serializer):
    oldpwd = serializers.CharField(max_length=20, min_length=6)
    pwd1 = serializers.CharField(max_length=20, min_length=6)
    pwd2 = serializers.CharField(max_length=20, min_length=6)

    def validate(self, attrs):
        oldpwd = attrs.get('oldpwd')
        pwd1 = attrs.get('pwd1')
        pwd2 = attrs.get('pwd2')

        user = self.context['request'].user
        if not user.check_password(oldpwd):
            raise serializers.ValidationError('旧密码错误！')

        if pwd1 != pwd2:
            raise serializers.ValidationError('两次密码不一致！')

        return attrs


