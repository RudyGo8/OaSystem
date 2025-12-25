from django.db import models
from apps.ai_auth.models import AIUser
import os


class ChatSession(models.Model):
    """对话会话"""
    user = models.ForeignKey(AIUser, on_delete=models.CASCADE, related_name='chat_sessions')
    title = models.CharField(max_length=255, default="新对话")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return self.title


class ChatMessage(models.Model):
    """对话消息"""
    ROLE_CHOICES = [
        ('user', '用户'),
        ('assistant', '助手'),
    ]

    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.role}: {self.content[:50]}"


class KnowledgeBase(models.Model):
    """知识库文档"""
    user = models.ForeignKey(AIUser, on_delete=models.CASCADE, related_name='knowledge_bases')
    title = models.CharField(max_length=255, verbose_name="文档标题")
    file = models.FileField(upload_to='knowledge_base/', verbose_name="文件")
    content = models.TextField(blank=True, verbose_name="文档内容")
    file_type = models.CharField(max_length=50, blank=True, verbose_name="文件类型")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "知识库文档"
        verbose_name_plural = "知识库文档"
    
    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        # 自动提取文件类型
        if self.file:
            self.file_type = os.path.splitext(self.file.name)[1].lower()
        super().save(*args, **kwargs)
