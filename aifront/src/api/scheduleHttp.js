import http from "./http";

export default {
  // 获取日程列表
  getSchedules(status = '', page = 1) {
    const params = { page };
    if (status) params.status = status;
    return http.get('/schedule/schedules', params);
  },

  // 创建日程
  createSchedule(data) {
    return http.post('/schedule/schedules', data);
  },

  // 更新日程
  updateSchedule(id, data) {
    return http.put(`/schedule/schedules/${id}`, data);
  },

  // 删除日程
  deleteSchedule(id) {
    return http.delete(`/schedule/schedules/${id}`);
  },

  // 标记完成
  completeSchedule(id) {
    return http.post(`/schedule/schedules/${id}/complete`);
  },

  // 今日日程
  getTodaySchedules() {
    return http.get('/schedule/schedules/today');
  },

  // 获取统计
  getStatistics() {
    return http.get('/schedule/schedules/statistics');
  }
};
