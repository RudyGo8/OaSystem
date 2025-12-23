from rest_framework.views import APIView
from .serializers import UploadImageSerializer
from rest_framework.response import Response
from shortuuid import uuid
import os
from django.conf import settings


class UpLoadImageView(APIView):
    def post(self, request):
        # 1. 图片是xx.png xx.py -> xx.png
        # 2. .png/ .jpg/ .jpeg. .txt/ .txt/.py
        serializer = UploadImageSerializer(data=request.data)
        if serializer.is_valid():
            file = serializer.validated_data.get('image')
            # abc.png => abcdefg + 'png'
            # os.path.splitext('abc.png') = ('abc', '.png')
            filename = uuid() + os.path.splitext(file.name)[-1]
            path = settings.MEDIA_ROOT / filename
            try:
                # 确保 media 目录存在
                os.makedirs(settings.MEDIA_ROOT, exist_ok=True)
                # 使用二进制写入模式保存图片
                with open(path, 'wb') as fp:
                    for chunk in file.chunks():
                        fp.write(chunk)
            except Exception as e:
                print(f"图片保存失败: {str(e)}")
                return Response({
                    "errno": 1,
                    "message": "图片保存失败！"
                })
            file_url = settings.MEDIA_URL + filename
            return Response({
                    "errno": 0,
                    "data": {
                        "url": file_url, #图片 src ，必须
                        "alt": "yyy", # 图片描述文字，非必须
                        "href": file_url # 图片的链接，非必须
                    }
            })

        else:
            print(serializer.errors)
            return Response({
                "errno": 1,
                "message": list(serializer.errors.values())[0][0]
            })
