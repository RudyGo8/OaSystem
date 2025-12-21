from django.db import models
from django.contrib.auth import get_user_model

# Create your models here.
OAUser = get_user_model()


class AbsentStatusChoices(models.IntegerChoices):
    # 审批中
    AUDITING = 1
    # 通过
    PASSED = 2
    # 拒绝
    FAILED = 3


class AbsentType(models.Model):
    name = models.CharField(max_length=100)
    create_time = models.DateTimeField(auto_now_add=True)


class Absent(models.Model):
    '''
    1.标题
    2.请求内容
    3.请假类型
    4.请假者
    5.审批者
    6.状态
    7.请假开始时间
    8.请假结束时间
    9.请假发起时间
    10.请假回复内容
    '''
    title = models.CharField(max_length=200)
    request_content = models.TextField()
    absent_type = models.ForeignKey(AbsentType, on_delete=models.CASCADE, related_name='absent_type')
    requester = models.ForeignKey(OAUser, on_delete=models.CASCADE, related_name='requester')
    responder = models.ForeignKey(OAUser, on_delete=models.CASCADE, related_name='responder', null=True)
    status = models.IntegerField(choices=AbsentStatusChoices.choices, default=AbsentStatusChoices.AUDITING)
    start_time = models.DateField()
    end_time = models.DateField()
    create_time = models.DateTimeField(auto_now_add=True)
    response_content = models.TextField(blank=True)

    class Meta:
        ordering = ['-create_time']
