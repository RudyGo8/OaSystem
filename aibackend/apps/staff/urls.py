'''
@create_time: 2025/12/21 下午11:03
@Author: GeChao
@File: urls.py
'''
from django.urls import path
from . import views
from rest_framework.routers import DefaultRouter

router = DefaultRouter(trailing_slash=False)
router.register("staff", views.StaffViewSet, basename="staff")
app_name = 'staff'
urlpatterns = [
    path('departments', views.DepartmentListView.as_view(), name='departments'),
    # path('staff', views.StaffView.as_view(), name='staff_view'),
    path('active', views.ActiveStaffView.as_view(), name='staff_active'),
    path('test/celery', views.TestCeleryView.as_view(), name='test_celery'),
    path('download', views.StaffDownloadView.as_view(), name='download_staff'),
    path('upload', views.StaffUploadView.as_view(), name='upload_staff')
] + router.urls