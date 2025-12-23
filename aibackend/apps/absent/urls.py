'''
@create_time: 2025/12/6 下午10:21
@Author: GeChao
@File: urls.py
'''


from django.urls import path, include
from . import views
from rest_framework.routers import DefaultRouter

router = DefaultRouter(trailing_slash=False)
# GET /absent
# POST /absent

router.register('absent', views.AbsentViewSet, basename='absent')

urlpatterns = [
        path('type', views.AbsentTypeView.as_view(), name='absenttypes'),
        path('responder', views.Responder.as_view(), name='responder'),
              ] + router.urls

# http:localhost:8000/absent/absent
# http:localhost:8000/absent/type