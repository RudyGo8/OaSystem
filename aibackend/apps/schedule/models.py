from django.db import models
from django.contrib.auth import get_user_model

AIUser = get_user_model()


class SchedulePriorityChoices(models.IntegerChoices):
    """优先级"""
    LOW = 1, '低'
    MEDIUM = 2, '中'
    HIGH = 3, '高'


class ScheduleStatusChoices(models.IntegerChoices):
    """状态"""
    PENDING = 1, '待办'
    COMPLETED = 2, '已完成'
    CANCELLED = 3, '已取消'


class Schedule(models.Model):
    """日程/待办事项"""
    user = models.ForeignKey(AIUser, on_delete=models.CASCADE, related_name='schedules', verbose_name='用户')
    title = models.CharField(max_length=200, verbose_name='标题')
    description = models.TextField(blank=True, verbose_name='描述')
    priority = models.IntegerField(choices=SchedulePriorityChoices.choices, default=SchedulePriorityChoices.MEDIUM, verbose_name='优先级')
    status = models.IntegerField(choices=ScheduleStatusChoices.choices, default=ScheduleStatusChoices.PENDING, verbose_name='状态')
    start_time = models.DateTimeField(verbose_name='开始时间')
    end_time = models.DateTimeField(null=True, blank=True, verbose_name='结束时间')
    is_reminder = models.BooleanField(default=False, verbose_name='是否提醒')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name='完成时间')
    
    class Meta:
        ordering = ['-start_time']
        verbose_name = '日程安排'
        verbose_name_plural = verbose_name
    
    def __str__(self):
        return f"{self.user.realname} - {self.title}"
