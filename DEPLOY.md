# Docker 二级域名部署指南

> 在已有宝塔面板的服务器上，使用 Docker Compose 部署 OA 系统到二级域名

---

## 🚀 部署步骤

### 1. 上传项目

```bash
# 登录服务器
ssh root@your-server-ip

# 创建项目目录
mkdir -p /opt/ai-oa
cd /opt/ai-oa

# 上传项目（本地执行）
scp -r /path/to/AI_Demo1/* root@your-server-ip:/opt/ai-oa/
```

### 2. 环境变量配置

```bash
# 编辑 .env 文件
cd /opt/ai-oa
nano .env.production

# 修改以下内容：
# ALLOWED_HOSTS=oa.grover.top,localhost,127.0.0.1
# DEEPSEEK_API_KEY=你的API密钥
```

### 3. 启动 Docker

```bash
# 构建并启动
docker-compose up -d

# 查看日志
docker-compose logs -f
```

### 4. 初始化数据库

```bash
# 进入后端容器
docker-compose exec backend bash

# 创建超级用户
python manage.py createsuperuser

# 初始化数据
python manage.py initdepartments
python manage.py inituser
exit
```

### 5. 配置二级域名（宝塔面板）

在宝塔面板中新建站点配置：

```nginx
# 站点配置文件添加（在 www.grover.top 配置的同级）
server {
    listen 80;
    server_name oa.grover.top;

    location / {
        proxy_pass http://127.0.0.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

也可以通过宝塔面板 UI 直接新建反向代理：
- 域名: `oa.grover.top`
- 代理地址: `http://127.0.0.1`

### 6. SSL 证书（可选）

```bash
# 宝塔面板自动申请 Let's Encrypt 证书，或使用已有的通配符证书
# 在宝塔面板中关联到 oa.grover.top
```

---

## 📊 常用命令

```bash
# 查看容器状态
docker-compose ps

# 查看日志
docker-compose logs -f
docker-compose logs -f backend

# 进入容器
docker-compose exec backend bash

# 停止/重启服务
docker-compose restart
docker-compose down

# 更新项目代码后
git pull origin main
docker-compose build
docker-compose up -d
```

---

## 🔧 维护

### 数据库备份

```bash
# 备份
docker-compose exec mysql mysqldump -uroot -p123456 aidemo1 > backup_$(date +%Y%m%d).sql

# 恢复
docker-compose exec -T mysql mysql -uroot -p123456 aidemo1 < backup_20251226.sql
```

---

## 🐛 常见问题

### 1. 无法访问 oa.grover.top

```bash
# 检查 DNS 解析
nslookup oa.grover.top

# 检查容器是否运行
docker-compose ps

# 查看后端日志
docker-compose logs backend
```

### 2. 宝塔面板反向代理配置

如果通过宝塔 UI 添加反向代理，需确保：
- 代理地址: `http://127.0.0.1` （Docker 本地暴露）
- 不要勾选 "缓存" 和 "压缩"

### 3. 容器无法启动

```bash
# 检查日志
docker-compose logs

# 确保端口未被占用
netstat -tlnp | grep 80
```

---

## 🔐 安全建议

1. **修改数据库密码**：编辑 `docker-compose.yml` 的 MySQL 密码
2. **隐藏敏感信息**：不要将 `.env` 提交到 Git
3. **定期备份**：使用上述备份命令
4. **配置宝塔防火墙**：只开放 80、443 端口

---

**更新时间：** 2025-12-26
