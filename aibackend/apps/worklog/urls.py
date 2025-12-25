from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import WorkLogViewSet

router = DefaultRouter(trailing_slash=False)
router.register(r'logs', WorkLogViewSet, basename='worklog')

urlpatterns = [
    path('', include(router.urls)),
]
