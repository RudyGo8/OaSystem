import http from "./http";

export default {
  // 获取工作日志列表
  getWorkLogs(who = 'my', page = 1) {
    return http.get('/worklog/logs', { who, page });
  },

  // 创建工作日志
  createWorkLog(data) {
    return http.post('/worklog/logs', data);
  },

  // 更新工作日志
  updateWorkLog(id, data) {
    return http.put(`/worklog/logs/${id}`, data);
  },

  // 删除工作日志
  deleteWorkLog(id) {
    return http.delete(`/worklog/logs/${id}`);
  },

  // 获取日志统计
  getStatistics() {
    return http.get('/worklog/logs/statistics');
  }
};
