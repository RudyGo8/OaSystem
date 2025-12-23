'''
@create_time: 2025/12/22 上午8:12
@Author: GeChao
@File: serializers.py
'''
from rest_framework import serializers
from django.core.validators import FileExtensionValidator, get_available_image_extensions


class UploadImageSerializer(serializers.Serializer):
    # ImageField: 会校验上传的文件是否是图片
    image = serializers.ImageField(
        validators=[FileExtensionValidator(['png', 'jpg', 'jpeg', 'gif'])],
        error_messages={'required': '请上传图片！', 'invalid_image': '请上传正确格式的图片！'}
    )

    def validate_image(self, value):
        # 图片大小单位是字节，1024B：1KB，1024KB：1MB
        max_size = 0.5 * 1024 * 1024
        size = value.size
        if size > max_size:
            raise serializers.ValidationError('图片大小不能超过0.5MB！')
        return value


