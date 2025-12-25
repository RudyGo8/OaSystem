from rest_framework import serializers
from .models import MCPServer


class MCPServerSerializer(serializers.ModelSerializer):
    class Meta:
        model = MCPServer
        fields = ['id', 'name', 'url', 'description', 'api_key', 'status', 'created_at', 'updated_at']
        extra_kwargs = {
            'api_key': {'write_only': True}
        }
