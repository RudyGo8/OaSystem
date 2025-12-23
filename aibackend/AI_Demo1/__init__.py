from .celery import app as celery_app

# 在Django项目运行后，就会自动创建celery对象：
__all__ = ('celery_app',)