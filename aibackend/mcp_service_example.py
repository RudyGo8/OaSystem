"""
MCP 服务示例 - 员工 OA 系统服务
这是一个独立的服务，可以单独运行在另一个端口
"""

from flask import Flask, request, jsonify
from datetime import datetime, timedelta
import random

app = Flask(__name__)

# 模拟数据库数据
EMPLOYEES = [
    {'id': 1, 'name': '张三', 'department': '技术部', 'position': '开发工程师', 'email': 'zhangsan@company.com'},
    {'id': 2, 'name': '李四', 'department': '销售部', 'position': '销售经理', 'email': 'lisi@company.com'},
    {'id': 3, 'name': '王五', 'department': '人力资源部', 'position': 'HR', 'email': 'wangwu@company.com'},
]

ATTENDANCE = {
    1: {'present': 18, 'absent': 2, 'late': 1},
    2: {'present': 19, 'absent': 1, 'late': 0},
    3: {'present': 20, 'absent': 0, 'late': 0},
}

NOTIFICATIONS = []


@app.route('/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({'status': 'ok', 'message': '服务正常运行'})


@app.route('/employees', methods=['GET'])
def get_employees():
    """获取员工列表"""
    return jsonify({
        'status': 'success',
        'data': EMPLOYEES,
        'total': len(EMPLOYEES)
    })


@app.route('/employees/<int:emp_id>', methods=['GET'])
def get_employee(emp_id):
    """获取特定员工信息"""
    employee = next((e for e in EMPLOYEES if e['id'] == emp_id), None)
    
    if not employee:
        return jsonify({'status': 'error', 'message': '员工不存在'}), 404
    
    return jsonify({
        'status': 'success',
        'data': employee
    })


@app.route('/employees/search', methods=['GET'])
def search_employees():
    """搜索员工"""
    keyword = request.args.get('keyword', '').lower()
    
    results = [
        e for e in EMPLOYEES 
        if keyword in e['name'].lower() or keyword in e['department'].lower()
    ]
    
    return jsonify({
        'status': 'success',
        'data': results,
        'total': len(results)
    })


@app.route('/attendance/<int:emp_id>', methods=['GET'])
def get_attendance(emp_id):
    """获取员工考勤统计"""
    if emp_id not in ATTENDANCE:
        return jsonify({'status': 'error', 'message': '员工不存在'}), 404
    
    employee = next((e for e in EMPLOYEES if e['id'] == emp_id), None)
    attendance = ATTENDANCE[emp_id]
    
    return jsonify({
        'status': 'success',
        'data': {
            'employee_id': emp_id,
            'employee_name': employee['name'],
            'month': datetime.now().strftime('%Y-%m'),
            'statistics': attendance,
            'attendance_rate': round(attendance['present'] / (attendance['present'] + attendance['absent'] + attendance['late']) * 100, 2)
        }
    })


@app.route('/attendance/monthly', methods=['GET'])
def get_monthly_attendance():
    """获取本月考勤汇总"""
    summary = {}
    
    for emp_id, attendance in ATTENDANCE.items():
        employee = next((e for e in EMPLOYEES if e['id'] == emp_id), None)
        summary[emp_id] = {
            'name': employee['name'],
            'department': employee['department'],
            **attendance
        }
    
    return jsonify({
        'status': 'success',
        'data': summary,
        'month': datetime.now().strftime('%Y-%m')
    })


@app.route('/notifications/send', methods=['POST'])
def send_notification():
    """发送通知"""
    data = request.get_json()
    
    required_fields = ['title', 'content', 'recipient_id']
    if not all(field in data for field in required_fields):
        return jsonify({'status': 'error', 'message': '缺少必需字段'}), 400
    
    notification = {
        'id': len(NOTIFICATIONS) + 1,
        'title': data['title'],
        'content': data['content'],
        'recipient_id': data['recipient_id'],
        'created_at': datetime.now().isoformat(),
        'status': 'sent'
    }
    
    NOTIFICATIONS.append(notification)
    
    return jsonify({
        'status': 'success',
        'message': '通知已发送',
        'data': notification
    }), 201


@app.route('/notifications/stats', methods=['GET'])
def get_notification_stats():
    """获取通知统计"""
    return jsonify({
        'status': 'success',
        'data': {
            'total_notifications': len(NOTIFICATIONS),
            'sent_today': len([n for n in NOTIFICATIONS if n['created_at'].startswith(datetime.now().strftime('%Y-%m-%d'))]),
            'recent_notifications': NOTIFICATIONS[-5:] if NOTIFICATIONS else []
        }
    })


if __name__ == '__main__':
    # 需要先安装 Flask: pip install flask
    app.run(host='0.0.0.0', port=5000, debug=True)
