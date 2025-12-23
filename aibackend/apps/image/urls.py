'''
@create_time: 2025/12/22 下午2:53
@Author: GeChao
@File: urls.py
'''
from django.urls import path
from . import views

urlpatterns = [
    path('upload', views.UpLoadImageView.as_view(), name='upload'),
]