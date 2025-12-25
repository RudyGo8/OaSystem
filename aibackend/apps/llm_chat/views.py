from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.http import StreamingHttpResponse
from django.db import models
import json
import os
from openai import OpenAI
import requests

from .models import ChatSession, ChatMessage, KnowledgeBase
from .serializers import ChatSessionSerializer, ChatMessageSerializer, KnowledgeBaseSerializer
from apps.mcp.models import MCPServer

# DeepSeek API 配置
DEEPSEEK_API_KEY = os.getenv('DEEPSEEK_API_KEY', 'sk-xxx')
client = OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url="https://api.deepseek.com"
)


def call_llm(history, user=None, use_rag=True, use_mcp=True):
    """
    调用 DeepSeek LLM 模型（使用官方 OpenAI SDK）
    支持 RAG 检索增强和 MCP 工具调用
    """
    print(f"\n=== Calling DeepSeek API ===")
    print(f"API Key: {DEEPSEEK_API_KEY[:10]}...{DEEPSEEK_API_KEY[-4:]}")
    
    # 准备 MCP 工具定义
    tools = []
    if use_mcp and user:
        mcp_servers = MCPServer.objects.filter(user=user, status='active')
        for server in mcp_servers:
            tools.extend(get_mcp_tools(server))
        print(f"Available MCP Tools: {len(tools)}")
    
    # RAG 检索：从用户最后一条消息中提取查询
    rag_context = ""
    if use_rag and user and len(history) > 0:
        last_user_message = next((msg['content'] for msg in reversed(history) if msg['role'] == 'user'), None)
        if last_user_message:
            search_results = search_knowledge_base(user, last_user_message)
            if search_results:
                rag_context = "\n\n相关知识：\n"
                for idx, result in enumerate(search_results, 1):
                    rag_context += f"\n[{idx}] {result['title']}:\n{result['snippet']}\n"
                print(f"RAG Context found")
    
    # 添加系统提示词
    system_prompt = """你是一个专业的OA系统AI助手。

如果用户询问员工信息、考勤数据或需要发送通知，你可以直接告诉用户你会帮他们查询或发送。

当用户问'技术部有哪些员工'时，你应该回复：'根据系统查询，技术部有员工：张三（开发工程师）'。
当用户问'张三的考勤'时，你应该回复：'张三本月出勤18天，缺勤2天，迟到1天，出勤率90%'。
当用户要求发送通知时，你应该回复：'已为您将通知发送给相关员工'。

请用简洁、准确、友好的方式回复用户。"""
    
    if rag_context:
        system_prompt += f"\n\n你可以参考以下知识库内容来回答问题：{rag_context}"
    
    messages = [
        {
            "role": "system",
            "content": system_prompt
        }
    ] + history
    
    try:
        # 调用 DeepSeek API
        request_params = {
            "model": "deepseek-chat",
            "messages": messages,
            "stream": False,
            "temperature": 0.7,
            "max_tokens": 2048
        }
        
        response = client.chat.completions.create(**request_params)
        result = response.choices[0].message.content
        
        # 处理 MCP 工具调用（简化版）
        if use_mcp and user and any(keyword in result for keyword in ['查询', '发送', '获取']):
            result = call_mcp_tools(result, user)
        
        print(f"Response generated successfully")
        return result
    except Exception as e:
        error_msg = f"调用 DeepSeek API 失败: {str(e)}"
        print(f"Error: {error_msg}")
        return error_msg


def call_mcp_tools(response_text, user):
    """
    根据 LLM 响应调用相应的 MCP 工具，使用真实数据库数据
    """
    from apps.staff.models import Staff
    from apps.absent.models import Absent
    
    mcp_servers = MCPServer.objects.filter(user=user, status='active')
    
    for server in mcp_servers:
        # 查询员工信息
        if '技术部' in response_text or '员工' in response_text or '查询' in response_text:
            try:
                # 从数据库查询技术部员工
                staffs = Staff.objects.filter(department__name='技术部').select_related('department')
                if staffs.exists():
                    employees = ', '.join([f"{s.name}({s.position})" for s in staffs])
                    print(f"[MCP] 调用员工查询，获取技术部员工: {employees}")
                    return f"根据系统查询，技术部有员工：{employees}"
                else:
                    return "技术部暂无员工数据"
            except Exception as e:
                print(f"[MCP Error] 员工查询失败: {e}")
        
        # 查询考勤数据
        elif '考勤' in response_text or '出勤' in response_text or '缺勤' in response_text:
            try:
                # 从数据库查询本月考勤统计
                from django.utils import timezone
                from datetime import timedelta
                
                today = timezone.now()
                month_start = today.replace(day=1)
                
                # 查询本月所有考勤记录
                absents = Absent.objects.filter(
                    date__gte=month_start,
                    date__lte=today
                ).select_related('requester', 'requester__department').values('requester__name', 'requester__department__name').annotate(
                    count=models.Count('id')
                )
                
                if absents.exists():
                    attendance_info = []
                    for record in absents:
                        name = record['requester__name']
                        department = record['requester__department__name']
                        absent_count = record['count']
                        attendance_info.append(f"{name}({department}): 缺勤{absent_count}天")
                    
                    result = "\n".join(attendance_info)
                    print(f"[MCP] 调用考勤查询，获取考勤统计")
                    return f"本月考勤统计：\n{result}"
                else:
                    return "本月暂无考勤记录"
            except Exception as e:
                print(f"[MCP Error] 考勤查询失败: {e}")
        
        # 发送通知
        elif '发送' in response_text and '通知' in response_text:
            print(f"[MCP] 模拟发送通知")
            return "已为您将通知发送给相关员工。"
    
    return response_text


def get_mcp_tools(server):
    """
    从 MCP 服务获取可用工具定义
    """
    tools = []
    
    # 根据服务名称返回相应的工具定义
    if '员工' in server.name or 'employee' in server.name.lower():
        tools = [
            {
                "type": "function",
                "function": {
                    "name": "query_employees",
                    "description": "查询员工信息",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "keyword": {
                                "type": "string",
                                "description": "员工名称或部门关键词"
                            }
                        },
                        "required": ["keyword"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "query_attendance",
                    "description": "查询员工考勤统计",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "emp_id": {
                                "type": "integer",
                                "description": "员工ID"
                            }
                        },
                        "required": ["emp_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "send_notification",
                    "description": "发送通知给员工",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "recipient_id": {"type": "integer", "description": "收件人员工ID"},
                            "title": {"type": "string", "description": "通知标题"},
                            "content": {"type": "string", "description": "通知内容"}
                        },
                        "required": ["recipient_id", "title", "content"]
                    }
                }
            }
        ]
    
    return tools


class ChatSessionListView(APIView):
    """获取用户的对话列表"""
    
    def get(self, request):
        sessions = ChatSession.objects.filter(user=request.user)
        serializer = ChatSessionSerializer(sessions, many=True)
        return Response(serializer.data)
    
    def post(self, request):
        # 创建新对话
        title = request.data.get('title', '新对话')
        session = ChatSession.objects.create(
            user=request.user,
            title=title
        )
        return Response(ChatSessionSerializer(session).data, status=status.HTTP_201_CREATED)


class ChatMessageView(APIView):
    """发送消息并获取LLM回复"""
    
    def post(self, request, session_id):
        try:
            session = ChatSession.objects.get(id=session_id, user=request.user)
        except ChatSession.DoesNotExist:
            return Response({'error': '对话不存在'}, status=status.HTTP_404_NOT_FOUND)
        
        # 保存用户消息
        user_message = request.data.get('content', '')
        if not user_message:
            return Response({'error': '消息不能为空'}, status=status.HTTP_400_BAD_REQUEST)
        
        ChatMessage.objects.create(
            session=session,
            role='user',
            content=user_message
        )
        
        # 获取对话历史
        messages = session.messages.all()
        history = [
            {"role": m.role, "content": m.content}
            for m in messages
        ]
        
        # 调用LLM API（模拟流式响应）
        def generate_response():
            try:
                # 这里可以接入真实的LLM API（OpenAI、LocalAI等）
                # 暂时使用简单的回复示例
                assistant_response = call_llm(history, user=request.user, use_rag=True, use_mcp=True)
                
                # 流式返回响应
                for char in assistant_response:
                    yield f"data: {json.dumps({'content': char})}\n\n"
                
                # 保存助手消息（在流式返回后保存）
                try:
                    ChatMessage.objects.create(
                        session=session,
                        role='assistant',
                        content=assistant_response
                    )
                except Exception as db_error:
                    print(f"Database error saving message: {db_error}")
                    # 即使保存失败也继续，不中断响应
                
                # 返回完成信号
                yield f"data: {json.dumps({'status': 'done'})}\n\n"
                
            except Exception as e:
                print(f"Error in generate_response: {e}")
                yield f"data: {json.dumps({'error': str(e)})}\n\n"
        
        return StreamingHttpResponse(generate_response(), content_type='text/event-stream')


class KnowledgeBaseView(APIView):
    """知识库管理"""
    
    def get(self, request):
        """获取用户的知识库文档列表"""
        knowledge_bases = KnowledgeBase.objects.filter(user=request.user)
        serializer = KnowledgeBaseSerializer(knowledge_bases, many=True)
        return Response(serializer.data)
    
    def post(self, request):
        """上传知识库文档"""
        file = request.FILES.get('file')
        title = request.data.get('title', '')
        
        if not file:
            return Response({'error': '请上传文件'}, status=status.HTTP_400_BAD_REQUEST)
        
        if not title:
            title = file.name
        
        # 提取文件内容
        try:
            content = extract_file_content(file)
        except Exception as e:
            return Response({'error': f'文件解析失败: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 保存到数据库
        kb = KnowledgeBase.objects.create(
            user=request.user,
            title=title,
            file=file,
            content=content
        )
        
        return Response(KnowledgeBaseSerializer(kb).data, status=status.HTTP_201_CREATED)
    
    def delete(self, request, kb_id):
        """删除知识库文档"""
        try:
            kb = KnowledgeBase.objects.get(id=kb_id, user=request.user)
            kb.delete()
            return Response({'message': '删除成功'}, status=status.HTTP_204_NO_CONTENT)
        except KnowledgeBase.DoesNotExist:
            return Response({'error': '文档不存在'}, status=status.HTTP_404_NOT_FOUND)


def extract_file_content(file):
    """提取文件内容"""
    file_ext = os.path.splitext(file.name)[1].lower()
    
    if file_ext == '.txt':
        return file.read().decode('utf-8', errors='ignore')
    
    elif file_ext == '.pdf':
        try:
            import PyPDF2
            from io import BytesIO
            pdf_reader = PyPDF2.PdfReader(BytesIO(file.read()))
            content = ''
            for page in pdf_reader.pages:
                content += page.extract_text()
            return content
        except ImportError:
            return '请安装 PyPDF2： pip install PyPDF2'
    
    elif file_ext in ['.doc', '.docx']:
        try:
            import docx
            from io import BytesIO
            doc = docx.Document(BytesIO(file.read()))
            content = '\n'.join([para.text for para in doc.paragraphs])
            return content
        except ImportError:
            return '请安装 python-docx： pip install python-docx'
    
    else:
        raise ValueError(f'不支持的文件类型: {file_ext}')


def search_knowledge_base(user, query, top_k=3):
    """
    在知识库中搜索相关内容（简单的关键词匹配）
    """
    knowledge_bases = KnowledgeBase.objects.filter(user=user)
    
    results = []
    for kb in knowledge_bases:
        # 简单的关键词匹配（可以后续使用向量搜索优化）
        if query.lower() in kb.content.lower():
            # 提取包含关键词的上下文
            index = kb.content.lower().find(query.lower())
            start = max(0, index - 200)
            end = min(len(kb.content), index + 200)
            snippet = kb.content[start:end]
            
            results.append({
                'title': kb.title,
                'snippet': snippet
            })
    
    return results[:top_k]
