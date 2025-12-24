'''
@create_time: 2025/11/22 下午5:22
@Author: GeChao
@File: middlewares.py
'''

from django.utils.deprecation import MiddlewareMixin
from jwt import ExpiredSignatureError
from rest_framework.authentication import get_authorization_header
from rest_framework import exceptions
import jwt
from apps.ai_auth.models import AIUser as User
from django.conf import settings
from django.contrib.auth import get_user_model
from django.http.response import JsonResponse
from rest_framework.status import HTTP_403_FORBIDDEN, HTTP_401_UNAUTHORIZED, HTTP_400_BAD_REQUEST
from django.contrib.auth.models import AnonymousUser


class LoginCheckMiddleware(MiddlewareMixin):
    keyword = 'JWT'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.white_list = ['/auth/login', '/staff/active']

    def process_view(self, request, view_func, view_args, view_kwargs):
        # 1.如果返回None，则继续执行视图函数
        # 2.如果返回一个HttpResponse对象，那么将不会执行视图以及后面的中间件代码
        print(f'\n=== LoginCheckMiddleware ===' )
        print(f'Request path: {request.path}')
        print(f'White list: {self.white_list}')
        print(f'Is in whitelist: {request.path in self.white_list}')
        
        if request.path in self.white_list or request.path.startswith(settings.MEDIA_URL):
            print('✓ Path is in whitelist, skipping authentication')
            request.user = AnonymousUser()
            request.auth = None
            return None
        try:
            auth = get_authorization_header(request).split()
            if not auth or auth[0].lower() != self.keyword.lower().encode():
                # return exceptions.ValidationError("请传入JWT!")
                return JsonResponse(data={"detail": "请先登录！"}, status=HTTP_401_UNAUTHORIZED)

            if len(auth) == 1:
                msg = "不可用的JWT请求头!"
                # raise exceptions.AuthenticationFailed(msg)
                return JsonResponse(data={"detail": msg}, status=HTTP_401_UNAUTHORIZED)
            elif len(auth) > 2:
                msg = "不可用的JWT请求头! JWT Token中间不应该有空格！"
                # raise exceptions.AuthenticationFailed(msg)
                return JsonResponse(data={"detail": msg}, status=HTTP_400_BAD_REQUEST)
            try:
                jwt_token = auth[1]
                jwt_info = jwt.decode(jwt_token, settings.SECRET_KEY, algorithms=['HS256'])
                userid = jwt_info.get('userid')
                try:
                    # 绑定当前user到request对象上
                    user = User.objects.get(pk=userid)
                    # HttpRequest对象，是Django内置的
                    request.user = user
                    request.auth = jwt_token
                except:
                    msg = "用户不存在！"
                    # raise exceptions.AuthenticationFailed(msg)
                    return JsonResponse(data={"detail": msg}, status=HTTP_401_UNAUTHORIZED)
            except ExpiredSignatureError:
                msg = "JWT Token已过期！"
                # raise exceptions.AuthenticationFailed(msg)
                return JsonResponse(data={"detail": msg}, status=HTTP_401_UNAUTHORIZED)
        except Exception as e:
            print(e)
            return JsonResponse(data={"detail": "请先登录！"}, status=HTTP_401_UNAUTHORIZED)
