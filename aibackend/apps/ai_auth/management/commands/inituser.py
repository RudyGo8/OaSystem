'''
@create_time: 2025/11/10 下午3:50
@Author: GeChao
@File: inituser.py
'''

from django.core.management.base import BaseCommand
from apps.ai_auth.models import AIUser, AIDepartment


class Command(BaseCommand):

    def handle(self, *args, **options):
        boarder = AIDepartment.objects.get(name="董事会")
        developer = AIDepartment.objects.get(name="研发部")
        product = AIDepartment.objects.get(name="产品部")
        operation = AIDepartment.objects.get(name="运营部")
        marketing = AIDepartment.objects.get(name="市场部")
        finance = AIDepartment.objects.get(name="财务部")
        human_res = AIDepartment.objects.get(name="人力部")

        test01 = AIUser.objects.create_superuser(realname="董事1号", email="boarder1@qq.com", password="123456",
                                                 department=boarder)
        test02 = AIUser.objects.create_superuser(realname="董事2号", email="boarder2@qq.com", password="123456",
                                                 department=boarder)
        test03 = AIUser.objects.create_user(realname="研发1号", email="developer1@qq.com", password="123456",
                                            department=developer)
        test04 = AIUser.objects.create_user(realname="产品1号", email="product1@qq.com", password="123456",
                                            department=product)
        test05 = AIUser.objects.create_user(realname="运营1号", email="operation1@qq.com", password="123456",
                                            department=operation)
        test06 = AIUser.objects.create_user(realname="市场1号", email="marketing1@qq.com", password="123456",
                                            department=marketing)
        test07 = AIUser.objects.create_user(realname="财务1号", email="finance1@qq.com", password="123456",
                                            department=finance)
        test08 = AIUser.objects.create_user(realname="人力1号", email="human_res1@qq.com", password="123456",
                                            department=human_res)

    # 部门指定人选
    # 1号分管研发部门，产品部门、运营部门、
    # 2号分管市场部门、财务部门、人力部门
        boarder.leader = test01
        boarder.manager = None
        developer.leader = test03
        developer.manager = test01
        product.leader = test04
        product.manager = test01
        operation.leader = test05
        operation.manager = test01
        marketing.leader = test06
        marketing.manager = test02
        finance.leader = test07
        finance.manager = test02
        human_res.leader = test08
        human_res.manager = test02
        boarder.save()
        developer.save()
        product.save()
        operation.save()
        marketing.save()
        finance.save()
        human_res.save()
        self.stdout.write('用户数据初始化完成')

