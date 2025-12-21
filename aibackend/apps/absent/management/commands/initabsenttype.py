'''
@create_time: 2025/12/7 上午12:33
@Author: GeChao
@File: initabsenttype.py
'''

from django.core.management.base import BaseCommand
from apps.absent.models import AbsentType


class Command(BaseCommand):
    def handle(self, *args, **options):
        '''
        定义一个包含各种考勤类型名称的列表
        遍历考勤类型列表，为每个类型创建AbsentType模型实例，并添加到absents列表中
        使用bulk_create方法一次性将所有考勤类型批量插入数据库，比逐个创建更高效
        '''
        absent_types = ["事假", "病假", "年假", "婚假", "产假", "丧假", "探亲假", "公假", "年休假"]
        absents = []
        for absent_type in absent_types:
            absents.append(AbsentType(name=absent_type))
        AbsentType.objects.bulk_create(absents)
        self.stdout.write('考勤类型数据初始化完成')
