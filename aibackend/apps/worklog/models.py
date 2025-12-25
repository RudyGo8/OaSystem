from django.db import models
from django.contrib.auth import get_user_model

AIUser = get_user_model()


class WorkLogTypeChoices(models.IntegerChoices):
    """工作日志类型"""
    DAILY = 1, '日报'
    WEEKLY = 2, '周报'
    MONTHLY = 3, '月报'


class WorkLog(models.Model):
    """工作日志"""
    author = models.ForeignKey(AIUser, on_delete=models.CASCADE, related_name='worklogs', verbose_name='作者')
    log_type = models.IntegerField(choices=WorkLogTypeChoices.choices, default=WorkLogTypeChoices.DAILY, verbose_name='日志类型')
    title = models.CharField(max_length=200, verbose_name='标题')
    content = models.TextField(verbose_name='工作内容')
    summary = models.TextField(blank=True, verbose_name='工作总结')
    plan = models.TextField(blank=True, verbose_name='明日计划')
    log_date = models.DateField(verbose_name='日志日期')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        ordering = ['-log_date', '-created_at']
        verbose_name = '工作日志'
        verbose_name_plural = verbose_name
    
    def __str__(self):
        return f"{self.author.realname} - {self.title}"
