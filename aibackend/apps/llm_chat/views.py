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
    
    # 获取用户最后一条消息
    last_user_message = next((msg['content'] for msg in reversed(history) if msg['role'] == 'user'), None) if history else None
    
    # 获取上下文：最近几轮对话
    context_messages = []
    if history and len(history) >= 2:
        # 获取最近两轮对话（用户问 + AI答）
        recent_history = history[-4:] if len(history) >= 4 else history
        context_messages = [msg['content'] for msg in recent_history if msg['role'] == 'user']
    
    # MCP 工具调用：先查询数据库
    mcp_context = ""
    if use_mcp and user and last_user_message:
        mcp_context = query_mcp_data(last_user_message, user, context_messages)
        if mcp_context:
            print(f"[MCP] 获取到数据: {mcp_context[:100]}...")
        else:
            print(f"[MCP] 未查询到数据")
    
    # RAG 检索：从用户最后一条消息中提取查询
    rag_context = ""
    if use_rag and user and last_user_message:
        search_results = search_knowledge_base(user, last_user_message)
        if search_results:
            rag_context = "\n\n相关知识：\n"
            for idx, result in enumerate(search_results, 1):
                rag_context += f"\n[{idx}] {result['title']}:\n{result['snippet']}\n"
            print(f"RAG Context found")
    
   # 添加系统提示词
    system_prompt = """你是由Ryder开发的一个专业的OA系统AI助手。

**重要规则：**
1. 只能使用系统查询结果中的真实数据回答问题
2. 严禁编造任何员工信息（姓名、联系方式、部门等）
3. 如果系统查询结果为空或没有相关数据，明确告诉用户"暂无相关数据"
4. 不要猜测或假设任何信息

请用简洁、准确、友好的方式回复用户。"""
    
    # 添加 MCP 查询结果
    if mcp_context:
        system_prompt += f"\n\n系统查询结果：\n{mcp_context}"
    
    # 添加 RAG 知识库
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
        
        print(f"Response generated successfully")
        return result
    except Exception as e:
        error_msg = f"调用 DeepSeek API 失败: {str(e)}"
        print(f"Error: {error_msg}")
        return error_msg


def query_mcp_data(user_question, user, context_messages=None):
    """
    根据用户问题直接查询数据库，返回查询结果
    支持上下文理解（上几轮对话）
    """
    from apps.ai_auth.models import AIUser, AIDepartment
    from apps.absent.models import Absent
    from apps.inform.models import Inform
    from apps.worklog.models import WorkLog
    from apps.schedule.models import Schedule
    from django.utils import timezone
    
    mcp_servers = MCPServer.objects.filter(user=user, status='active')
    if not mcp_servers.exists():
        print(f"[MCP] 未找到活跃的 MCP 服务")
        return ""
    
    # 合并上下文消息
    full_context = user_question
    if context_messages:
        full_context = ' '.join(context_messages) + ' ' + user_question
    
    print(f"[MCP] 查询上下文: {full_context[:100]}...")
    
    result_text = ""
    
    try:
        # 查询工作日志
        if any(kw in full_context for kw in ['日志', '工作报告', '日报', '周报']):
            if '我的' in full_context or '自己' in full_context:
                # 查询自己的日志
                logs = WorkLog.objects.filter(author=user).order_by('-log_date')[:5]
                if logs.exists():
                    log_list = []
                    for log in logs:
                        log_list.append(f"{log.log_date} - {log.get_log_type_display()}：{log.title}")
                    result_text = f"我的最近工作日志：\n" + "\n".join(log_list)
                    print(f"[MCP] 查询个人日志，返回{len(logs)}条")
                    return result_text
                else:
                    return "您还没有创建工作日志"
            else:
                # 查询所有日志
                today = timezone.now()
                week_ago = today - timezone.timedelta(days=7)
                logs = WorkLog.objects.filter(log_date__gte=week_ago.date()).order_by('-log_date')[:10]
                if logs.exists():
                    log_list = []
                    for log in logs:
                        log_list.append(f"{log.author.realname} - {log.log_date} - {log.title}")
                    result_text = f"最近一周的工作日志：\n" + "\n".join(log_list)
                    print(f"[MCP] 查询团队日志，返回{len(logs)}条")
                    return result_text
        
        # 查询日程安排
        if any(kw in full_context for kw in ['日程', '待办', '任务', '安排']):
            if '今日' in full_context or '今天' in full_context:
                # 今日日程
                today = timezone.now().date()
                schedules = Schedule.objects.filter(
                    user=user,
                    start_time__date=today,
                    status=1  # 待办
                ).order_by('start_time')
                if schedules.exists():
                    schedule_list = []
                    for sch in schedules:
                        priority_text = sch.get_priority_display()
                        schedule_list.append(f"{sch.start_time.strftime('%H:%M')} - [{priority_text}] {sch.title}")
                    result_text = f"今日待办事项：\n" + "\n".join(schedule_list)
                    print(f"[MCP] 查询今日日程，返回{len(schedules)}条")
                    return result_text
                else:
                    return "今天暂无待办事项"
            else:
                # 查询所有待办
                schedules = Schedule.objects.filter(
                    user=user,
                    status=1  # 待办
                ).order_by('start_time')[:10]
                if schedules.exists():
                    schedule_list = []
                    for sch in schedules:
                        date_str = sch.start_time.strftime('%m-%d %H:%M')
                        priority_text = sch.get_priority_display()
                        schedule_list.append(f"{date_str} - [{priority_text}] {sch.title}")
                    result_text = f"我的待办事项（共{len(schedules)}条）：\n" + "\n".join(schedule_list)
                    print(f"[MCP] 查询待办事项，返回{len(schedules)}条")
                    return result_text
                else:
                    return "您暂无待办事项"
        
        # 查询部门信息（优先级最高）
        departments = AIDepartment.objects.all()
        for dept in departments:
            if dept.name in full_context:
                # 判断查询类型（使用 full_context）
                if any(kw in full_context for kw in ['信息', '详细', '介绍', '负责人', '领导', '经理']):
                    # 查询部门详细信息
                    dept_info = [f"部门名称：{dept.name}"]
                    if dept.intro:
                        dept_info.append(f"部门介绍：{dept.intro}")
                    if dept.leader:
                        dept_info.append(f"部门领导：{dept.leader.realname}")
                    if dept.manager:
                        dept_info.append(f"部门经理：{dept.manager.realname}")
                    
                    result_text = "\n".join(dept_info)
                    print(f"[MCP] 查询部门详细信息 - {dept.name}")
                    return result_text
                
                # 查询部门员工（包括联系方式）
                if any(kw in full_context for kw in ['员工', '人', '成员', '联系方式', '邮箱', '电话', '手机']):
                    staffs = AIUser.objects.filter(department=dept)
                    if staffs.exists():
                        # 根据问题类型返回不同信息（使用 full_context）
                        if any(kw in full_context for kw in ['联系方式', '邮箱', '电话', '手机']):
                            staff_info = []
                            for s in staffs:
                                staff_info.append(f"{s.realname}：{s.email}")
                            result_text = f"{dept.name}的员工联系方式：\n" + "\n".join(staff_info)
                            print(f"[MCP] 查询员工联系方式 - {dept.name}")
                        else:
                            employees = ', '.join([f"{s.realname}" for s in staffs])
                            result_text = f"{dept.name}的员工有：{employees}"
                            print(f"[MCP] 查询员工 - {dept.name}")
                        return result_text
        
        # 查询所有员工
        if any(kw in full_context for kw in ['所有员工', '全部员工']):
            all_staffs = AIUser.objects.select_related('department').all()[:20]
            if all_staffs.exists():
                staff_list = []
                for s in all_staffs:
                    dept_name = s.department.name if s.department else '未分配'
                    if any(kw in full_context for kw in ['联系方式', '邮箱']):
                        staff_list.append(f"{s.realname}({dept_name})：{s.email}")
                    else:
                        staff_list.append(f"{s.realname}({dept_name})")
                result_text = f"员工列表：\n" + "\n".join(staff_list)
                print(f"[MCP] 查询所有员工")
                return result_text
        
        # 查询请假/考勤
        if any(kw in full_context for kw in ['请假', '考勤', '缺勤']):
            from django.utils import timezone
            today = timezone.now()
            month_start = today.replace(day=1)
            
            absents = Absent.objects.filter(
                start_time__gte=month_start.date(),
                start_time__lte=today.date()
            ).select_related('requester')
            
            if absents.exists():
                absence_dict = {}
                for absent in absents:
                    emp_name = absent.requester.realname
                    days = (absent.end_time - absent.start_time).days + 1
                    if emp_name not in absence_dict:
                        absence_dict[emp_name] = 0
                    absence_dict[emp_name] += days
                
                attendance_list = [f"{name}：请假{days}天" for name, days in absence_dict.items()]
                result_text = f"本月请假情况：\n" + "\n".join(attendance_list)
                print(f"[MCP] 查询请假数据")
                return result_text
            else:
                print(f"[MCP] 本月无请假记录")
        
        # 查询通知（放宽关键词限制，使用 full_context）
        if '通知' in full_context or '查看' in full_context:
            informs = Inform.objects.select_related('author').all()[:5]
            if informs.exists():
                inform_list = [f"《{inf.title}》 - {inf.author.realname}发布" for inf in informs]
                result_text = f"最新通知：\n" + "\n".join(inform_list)
                print(f"[MCP] 查询通知，返回{len(informs)}条")
                return result_text
            else:
                print(f"[MCP] 数据库中无通知数据")
                return "系统中暂无通知数据"
        
        # 查询部门列表
        if '部门' in full_context and any(kw in full_context for kw in ['有哪些', '列表', '几个', '多少']):
            departments = AIDepartment.objects.all()
            if departments.exists():
                dept_list = [dept.name for dept in departments]
                result_text = f"系统部门列表：{', '.join(dept_list)}（共{len(dept_list)}个部门）"
                print(f"[MCP] 查询部门列表")
                return result_text
    
    except Exception as e:
        print(f"[MCP Error] 数据查询失败: {e}")
        import traceback
        traceback.print_exc()
        return ""
    
    print(f"[MCP] 未匹配到任何查询条件")
    return result_text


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
