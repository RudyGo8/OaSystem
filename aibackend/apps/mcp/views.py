from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
import requests

from .models import MCPServer
from .serializers import MCPServerSerializer


class MCPServerListView(APIView):
    """MCP 服务器列表"""
    
    def get(self, request):
        """获取用户的 MCP 服务器列表"""
        servers = MCPServer.objects.filter(user=request.user)
        serializer = MCPServerSerializer(servers, many=True)
        return Response(serializer.data)
    
    def post(self, request):
        """添加 MCP 服务器"""
        serializer = MCPServerSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class MCPServerDetailView(APIView):
    """MCP 服务器详情"""
    
    def get_object(self, request, server_id):
        try:
            return MCPServer.objects.get(id=server_id, user=request.user)
        except MCPServer.DoesNotExist:
            return None
    
    def put(self, request, server_id):
        """更新服务器信息"""
        server = self.get_object(request, server_id)
        if not server:
            return Response({'error': '服务器不存在'}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = MCPServerSerializer(server, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request, server_id):
        """删除服务器"""
        server = self.get_object(request, server_id)
        if not server:
            return Response({'error': '服务器不存在'}, status=status.HTTP_404_NOT_FOUND)
        
        server.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class MCPServerStatusView(APIView):
    """切换服务器状态"""
    
    def put(self, request, server_id):
        try:
            server = MCPServer.objects.get(id=server_id, user=request.user)
        except MCPServer.DoesNotExist:
            return Response({'error': '服务器不存在'}, status=status.HTTP_404_NOT_FOUND)
        
        new_status = request.data.get('status')
        if new_status not in ['active', 'inactive']:
            return Response({'error': '无效的状态'}, status=status.HTTP_400_BAD_REQUEST)
        
        server.status = new_status
        server.save()
        
        return Response(MCPServerSerializer(server).data)


class MCPServerTestView(APIView):
    """测试 MCP 服务器连接"""
    
    def post(self, request, server_id):
        try:
            server = MCPServer.objects.get(id=server_id, user=request.user)
        except MCPServer.DoesNotExist:
            return Response({'error': '服务器不存在'}, status=status.HTTP_404_NOT_FOUND)
        
        try:
            # 测试连接
            headers = {}
            if server.api_key:
                headers['Authorization'] = f'Bearer {server.api_key}'
            
            response = requests.get(
                f"{server.url}/health",
                headers=headers,
                timeout=5
            )
            
            if response.status_code == 200:
                return Response({'message': '连接成功', 'status': 'ok'})
            else:
                return Response(
                    {'message': f'连接失败: HTTP {response.status_code}', 'status': 'error'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except requests.exceptions.Timeout:
            return Response(
                {'message': '连接超时', 'status': 'error'},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return Response(
                {'message': f'连接失败: {str(e)}', 'status': 'error'},
                status=status.HTTP_400_BAD_REQUEST
            )
