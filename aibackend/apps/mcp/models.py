from django.db import models
from apps.ai_auth.models import AIUser


class MCPServer(models.Model):
    """MCP 服务器配置"""
    STATUS_CHOICES = [
        ('active', '运行中'),
        ('inactive', '已停止'),
    ]
    
    user = models.ForeignKey(AIUser, on_delete=models.CASCADE, related_name='mcp_servers')
    name = models.CharField(max_length=255, verbose_name="服务名称")
    url = models.URLField(verbose_name="服务地址")
    description = models.TextField(blank=True, verbose_name="描述")
    api_key = models.CharField(max_length=500, blank=True, verbose_name="API Key")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='inactive', verbose_name="状态")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "MCP服务器"
        verbose_name_plural = "MCP服务器"
    
    def __str__(self):
        return self.name
