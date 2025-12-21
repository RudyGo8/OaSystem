'''
@create_time: 2025/11/10 下午6:39
@Author: GeChao
@File: urls.py
'''

from django.urls import path
from . import views

app_name = 'apps.ai_auth'

urlpatterns = [
    path('login/', views.LoginView.as_view(), name='login'),
    path('resetpwd/', views.ResetPwdView.as_view(), name='resetpwd')
]
