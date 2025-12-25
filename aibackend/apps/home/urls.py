'''
@create_time: 2025/12/25 下午12:42
@Author: GeChao
@File: urls.py
'''
from django.urls import path
from . import views

app_name = 'home'

urlpatterns = [
    path('latest/inform', views.LatestInformView.as_view(), name='latest_inform'),
    path('latest/absent', views.LatestAbsentView.as_view(), name='latest_absent'),
    path('department/staff/count', views.DepartmentStaffCountView.as_view(), name='department_staff_count')
]