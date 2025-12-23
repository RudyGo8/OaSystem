'''
@create_time: 2025/12/23 下午7:33
@Author: GeChao
@File: tasks.py
'''
from AI_Demo1 import celery_app
from django.core.mail import send_mail
from django.conf import settings


@celery_app.task(name='send_mail_task')
def send_mail_task(email, subject, message):
    send_mail(subject, recipient_list=[email], message=message,
              from_email=settings.DEFAULT_FROM_EMAIL)