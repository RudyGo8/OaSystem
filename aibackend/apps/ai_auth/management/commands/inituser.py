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

        test01 = AIUser.objects.create_superuser(realname="测试1号", email="01xxx@qq.com", password="123456",
                                                 department=boarder)
        test02 = AIUser.objects.create_superuser(realname="测试2号", email="02xxx@qq.com", password="123456",
                                                 department=boarder)
        test03 = AIUser.objects.create_user(realname="测试3号", email="03xxx@qq.com", password="123456",
                                            department=developer)
        test04 = AIUser.objects.create_user(realname="测试4号", email="04xxx@qq.com", password="123456",
                                            department=product)
        test05 = AIUser.objects.create_user(realname="测试5号", email="05xxx@qq.com", password="123456",
                                            department=operation)
        test06 = AIUser.objects.create_user(realname="测试6号", email="06xxx@qq.com", password="123456",
                                            department=marketing)
        test07 = AIUser.objects.create_user(realname="测试7号", email="07xxx@qq.com", password="123456",
                                            department=finance)
        test08 = AIUser.objects.create_user(realname="测试8号", email="08xxx@qq.com", password="123456",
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

