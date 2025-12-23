'''
@create_time: 2025/12/16 下午4:21
@Author: GeChao
@File: serializers.py
'''
from rest_framework import serializers
from .models import Inform, InformRead
from apps.ai_auth.serializers import UserSerializer, DepartmentSerializer
from apps.ai_auth.models import AIDepartment


class InformReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = InformRead
        fields = "__all__"


class InformSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    departments = DepartmentSerializer(many=True, read_only=True)
    department_ids = serializers.ListField(write_only=True)
    inform_reads = InformReadSerializer(many=True, read_only=True)

    class Meta:
        model = Inform
        fields = '__all__'
        read_only_fields = ['public']

    def create(self, validated_data):
        """重写保存Inform对象的create方法"""
        request = self.context.get('request')
        department_ids = validated_data.pop('department_ids')
        # 对列表中的元素进行类型转换，用map函数   如map()函数会将lambda函数应用到departments_ids列表中的每个元素，并返回一个迭代器。
        department_ids = list(map(lambda value: int(value), department_ids))
        if 0 in department_ids:
            inform = Inform.objects.create(public=True, author=request.user, **validated_data)
        else:
            departments = AIDepartment.objects.filter(id__in=department_ids).all()
            inform = Inform.objects.create(public=False, author=request.user, **validated_data)
            inform.departments.set(departments)
            inform.save()
        return inform


class ReadInformSerializer(serializers.Serializer):
    inform_id = serializers.IntegerField(error_messages={'required': '请传入inform_id！'})
