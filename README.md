# AI Demo 项目脚手架

这是一个基于Django和Vue 3的前后端分离项目脚手架，主要用于快速搭建具有用户认证功能的Web应用。

## 技术栈

### 后端
- Python 3.x
- Django 4.x
- Django REST Framework
- PyJWT (JWT认证)

### 前端
- Vue 3
- Vite
- Pinia (状态管理)
- Element Plus (UI组件库)
- Axios (HTTP客户端)

## 项目结构

```
.
├── aibackend/           # Django后端
│   ├── apps/
│   │   └── ai_auth/    # 用户认证模块
│   └── ...
└── aifront/            # Vue前端
    ├── src/
    │   ├── api/        # API封装
    │   ├── stores/     # 状态管理
    │   ├── views/      # 页面组件
    │   └── ...
    └── ...
```

## 核心功能

### 用户认证系统
1. 自定义用户模型 (AIUser)
2. JWT Token认证机制
3. 登录/登出功能
4. 密码重置功能
5. 用户状态持久化

### 数据模型
- 用户模型 (AIUser): 包含真实姓名、邮箱、部门关联等字段
- 部门模型 (AIDepartment): 支持组织架构管理

## 快速开始

### 后端启动
1. 进入虚拟环境: `cd aibackend && .venv/Scripts/activate`
2. 安装依赖: `pip install -r requirement.txt`
3. 数据库迁移: `python manage.py migrate`
4. 启动服务: `python manage.py runserver`

### 前端启动
1. 安装依赖: `cd aifront && npm install`
2. 启动开发服务器: `npm run dev`

## 开发规范
- 遵循RESTful API设计原则
- 使用ESLint和Prettier保证代码风格统一
- 提交前运行测试确保代码质量

## 扩展建议
1. 添加角色权限管理系统
2. 集成Redis缓存提升性能
3. 添加单元测试和集成测试
4. 实现文件上传功能
5. 添加日志记录机制