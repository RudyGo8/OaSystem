'''
@create_time: 2025/12/16 下午7:56
@Author: GeChao
@File: urls.py
'''

from rest_framework.routers import DefaultRouter
from . import views

app_name = 'inform'
router = DefaultRouter(trailing_slash=False)
router.register('inform', views.InformViewSet, basename='inform')

urlpatterns = [] + router.urls