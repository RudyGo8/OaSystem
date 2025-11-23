'''
@create_time: 2025/11/10 下午3:19
@Author: GeChao
@File: initdepartments.py
'''
from django.core.management.base import BaseCommand
from apps.ai_auth.models import AIDepartment


class Command(BaseCommand):
    def handle(self, *args, **options):
        boarder = AIDepartment.objects.create(name="董事会", intro="董事会")
        developer = AIDepartment.objects.create(name="研发部", intro="研发部")
        product = AIDepartment.objects.create(name="产品部", intro="产品部")
        operation = AIDepartment.objects.create(name="运营部", intro="运营部")
        marketing = AIDepartment.objects.create(name="市场部", intro="市场部")
        finance = AIDepartment.objects.create(name="财务部", intro="财务部")
        human_res = AIDepartment.objects.create(name="人力部", intro="人力部")
        self.stdout.write('部门数据初始化完成')
