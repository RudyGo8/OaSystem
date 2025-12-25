<script setup name="llm-chat">
import { ref, onMounted, nextTick, computed } from 'vue'
import { useAuthStore } from '@/stores/auth'
import llmHttp from '@/api/llmHttp'
import { ElMessage } from 'element-plus'
import { Refresh, Plus, Folder } from '@element-plus/icons-vue'

// 格式化时间
const formatTime = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  const now = new Date()
  const diff = now - date
  const minutes = Math.floor(diff / 60000)
  const hours = Math.floor(diff / 3600000)
  const days = Math.floor(diff / 86400000)

  if (minutes < 1) return '刚刚'
  if (minutes < 60) return `${minutes}分钟前`
  if (hours < 24) return `${hours}小时前`
  if (days < 7) return `${days}天前`

  return date.toLocaleDateString()
}

const authStore = useAuthStore()
const sessions = ref([])
const currentSession = ref(null)
const messages = ref([])
const inputMessage = ref('')
const loading = ref(false)
const messagesContainer = ref(null)

// 加载对话列表
const loadSessions = async () => {
  try {
    sessions.value = await llmHttp.getSessions()
    if (sessions.value.length > 0) {
      currentSession.value = sessions.value[0]
      messages.value = currentSession.value.messages || []
    }
  } catch (error) {
    ElMessage.error('加载对话列表失败: ' + error)
  }
}

// 创建新对话
const newSession = async () => {
  try {
    const session = await llmHttp.createSession('新对话')
    sessions.value.unshift(session)
    currentSession.value = session
    messages.value = []
    ElMessage.success('新对话已创建')
  } catch (error) {
    ElMessage.error('创建对话失败: ' + error)
  }
}

// 选择对话
const selectSession = (session) => {
  currentSession.value = session
  messages.value = session.messages || []
  scrollToBottom()
}

// 滚动到底部
const scrollToBottom = async () => {
  await nextTick()
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

// 发送消息
const sendMessage = async () => {
  if (!inputMessage.value.trim() || !currentSession.value) {
    ElMessage.warning('请输入消息')
    return
  }

  const userMsg = inputMessage.value.trim()
  inputMessage.value = ''

  // 添加用户消息
  messages.value.push({
    id: Date.now(),
    role: 'user',
    content: userMsg,
    created_at: new Date().toISOString()
  })

  loading.value = true
  await scrollToBottom()

  try {
    // 创建助手消息占位符
    let assistantMessage = {
      id: Date.now() + 1,
      role: 'assistant',
      content: '',
      created_at: new Date().toISOString()
    }
    messages.value.push(assistantMessage)

    // 使用标准的 HTTP 调用而不是 fetch
    const fullUrl = `http://127.0.0.1:8000/llm/sessions/${currentSession.value.id}/message`
    const response = await fetch(fullUrl, {
      method: 'POST',
      headers: {
        'Authorization': `JWT ${authStore.token}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ content: userMsg })
    })

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }

    const reader = response.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break

      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')

      // 保留最后一行（可能不完整）
      buffer = lines.pop()

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          try {
            const jsonStr = line.slice(6)
            const data = JSON.parse(jsonStr)

            if (data.content) {
              assistantMessage.content += data.content
              await nextTick()
              await scrollToBottom()
            } else if (data.status === 'done') {
              // 对话完成
              console.log('对话完成')
            } else if (data.error) {
              ElMessage.error('错误: ' + data.error)
            }
          } catch (e) {
            console.error('解析响应失败:', e)
          }
        }
      }
    }

    // 刷新对话列表以获取最新数据
    await loadSessions()

  } catch (error) {
    ElMessage.error('发送消息失败: ' + error)
    // 移除失败的消息
    messages.value.pop()
  } finally {
    loading.value = false
  }
}

// 按Enter发送
const handleKeyPress = (e) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    sendMessage()
  }
}

onMounted(() => {
  loadSessions()
})
</script>

<template>
  <div class="llm-chat">
    <!-- 侧边栏 -->
    <div class="sidebar">
      <div class="sidebar-header">
        <h3>对话列表</h3>
        <div class="header-actions">
          <el-button :icon="Folder" circle size="small" @click="$router.push({name: 'llm_knowledge'})" title="知识库" />
          <el-button :icon="Plus" circle size="small" @click="newSession" title="新建对话" />
        </div>
      </div>

      <div class="sessions-list">
        <div
          v-for="session in sessions"
          :key="session.id"
          class="session-item"
          :class="{ active: currentSession?.id === session.id }"
          @click="selectSession(session)"
        >
          <div class="session-title">{{ session.title }}</div>
          <div class="session-time">{{ formatTime(session.updated_at) }}</div>
        </div>
      </div>
    </div>

    <!-- 聊天区域 -->
    <div class="chat-container">
      <div class="chat-header">
        <h2>{{ currentSession?.title || '选择或创建对话' }}</h2>
        <el-button :icon="Refresh" circle size="small" @click="loadSessions" />
      </div>

      <!-- 消息列表 -->
      <div ref="messagesContainer" class="messages-container">
        <div
          v-for="msg in messages"
          :key="msg.id || msg.created_at"
          class="message"
          :class="msg.role"
        >
          <div class="message-content">
            {{ msg.content }}
          </div>
          <div class="message-time">{{ formatTime(msg.created_at) }}</div>
        </div>

        <div v-if="loading" class="message assistant">
          <div class="message-content">
            <el-skeleton :rows="2" animated />
          </div>
        </div>
      </div>

      <!-- 输入区域 -->
      <div class="input-area">
        <el-input
          v-model="inputMessage"
          type="textarea"
          :rows="3"
          placeholder="输入消息... (Shift+Enter 换行)"
          :disabled="loading || !currentSession"
          @keypress="handleKeyPress"
        />
        <el-button
          type="primary"
          @click="sendMessage"
          :loading="loading"
          :disabled="!currentSession"
        >
          发送
        </el-button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.llm-chat {
  display: flex;
  height: 100%;
  background: #f5f7fa;
}

/* 侧边栏 */
.sidebar {
  width: 280px;
  background: #fff;
  border-right: 1px solid #dcdfe6;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.sidebar-header {
  padding: 20px;
  border-bottom: 1px solid #ebeef5;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.sidebar-header h3 {
  margin: 0;
  font-size: 16px;
}

.sessions-list {
  flex: 1;
  overflow-y: auto;
  padding: 10px;
}

.session-item {
  padding: 12px;
  margin-bottom: 8px;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.3s;
  background: #f5f7fa;
}

.session-item:hover {
  background: #e8eef5;
}

.session-item.active {
  background: #409eff;
  color: #fff;
}

.session-title {
  font-weight: 500;
  margin-bottom: 4px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.session-time {
  font-size: 12px;
  opacity: 0.6;
}

.session-item.active .session-time {
  opacity: 0.8;
}

.header-actions {
  display: flex;
  gap: 8px;
}

/* 聊天区域 */
.chat-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #fff;
  overflow: hidden;
}

.chat-header {
  padding: 20px;
  border-bottom: 1px solid #ebeef5;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.chat-header h2 {
  margin: 0;
  font-size: 18px;
}

/* 消息区域 */
.messages-container {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.message {
  display: flex;
  flex-direction: column;
  margin-bottom: 12px;
  animation: slideIn 0.3s ease-in-out;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.message.user {
  align-items: flex-end;
}

.message.assistant {
  align-items: flex-start;
}

.message-content {
  max-width: 70%;
  padding: 12px 16px;
  border-radius: 8px;
  word-wrap: break-word;
  white-space: pre-wrap;
  line-height: 1.5;
}

.message.user .message-content {
  background: #409eff;
  color: #fff;
}

.message.assistant .message-content {
  background: #f0f2f5;
  color: #333;
}

.message-time {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
  padding: 0 16px;
}

/* 输入区域 */
.input-area {
  padding: 20px;
  border-top: 1px solid #ebeef5;
  display: flex;
  gap: 12px;
  align-items: flex-end;
}

:deep(.el-textarea__inner) {
  font-size: 14px;
  resize: none;
}

.el-button {
  white-space: nowrap;
}

/* 响应式 */
@media (max-width: 768px) {
  .sidebar {
    width: 200px;
  }

  .message-content {
    max-width: 90%;
  }
}
</style>
