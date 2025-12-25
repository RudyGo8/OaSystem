import http from './http'

const llmHttp = {
  // 获取对话列表
  getSessions() {
    return http.get('/llm/sessions')
  },

  // 创建新对话
  createSession(title = '新对话') {
    return http.post('/llm/sessions', { title })
  },

  // 发送消息
  sendMessage(sessionId, content) {
    return http.post(`/llm/sessions/${sessionId}/message`, { content })
  }
}

export default llmHttp
