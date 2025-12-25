# Docker 服务器部署指南

> 使用 Docker Compose 在服务器上部署 AI_Demo1

---

## 🚀 快速开始

### 1. 服务器环境准备

```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装 Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# 安装 Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# 验证安装
docker --version
docker-compose --version
```

### 2. 克隆项目

```bash
# 进入目录
cd /home/username

# 克隆项目（或上传项目文件）
git clone your-repo-url
cd AI_Demo1
```

### 3. 配置环境变量

```bash
# 复制生产环境配置
cp .env.production .env

# 编辑配置文件
nano .env

# 需要修改的项：
# - ALLOWED_HOSTS: 改为你的域名
# - DEEPSEEK_API_KEY: 填入你的 API Key
# - SECRET_KEY: 生成新的 Django 密钥
```

生成 Django SECRET_KEY：

```bash
python3 -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
```

### 4. 启动服务

```bash
# 构建镜像并启动容器
docker-compose up -d

# 查看日志
docker-compose logs -f

# 检查容器状态
docker-compose ps
```

### 5. 数据库初始化（首次部署）

```bash
# 进入后端容器
docker-compose exec backend bash

# 执行迁移
python manage.py migrate

# 创建超级用户
python manage.py createsuperuser

# 初始化部门和用户
python manage.py initdepartments
python manage.py inituser

# 退出容器
exit
```

### 6. 配置域名和 SSL（可选）

#### 使用 Let's Encrypt 自动配置 SSL

```bash
# 安装 Certbot
sudo apt install certbot python3-certbot-nginx -y

# 获取证书
sudo certbot certonly --standalone -d your-domain.com -d www.your-domain.com

# 证书位置
# /etc/letsencrypt/live/your-domain.com/

# 复制证书到 Docker 挂载目录
sudo cp /etc/letsencrypt/live/your-domain.com/fullchain.pem ./certs/your-domain.com.crt
sudo cp /etc/letsencrypt/live/your-domain.com/privkey.pem ./certs/your-domain.com.key
sudo chown $USER:$USER ./certs/*
```

#### 配置 Nginx SSL

编辑 `aifront/nginx.conf`，取消注释 HTTPS 部分：

```nginx
# 监听 443 端口
listen 443 ssl http2;
ssl_certificate /etc/nginx/certs/your-domain.com.crt;
ssl_certificate_key /etc/nginx/certs/your-domain.com.key;
```

重启容器：

```bash
docker-compose restart frontend
```

---

## 📊 常用命令

```bash
# 查看所有容器
docker-compose ps

# 查看日志
docker-compose logs -f backend      # 查看后端日志
docker-compose logs -f frontend     # 查看前端日志
docker-compose logs -f mysql        # 查看数据库日志

# 进入容器
docker-compose exec backend bash
docker-compose exec mysql bash

# 停止服务
docker-compose down

# 重启服务
docker-compose restart

# 删除所有数据（危险！）
docker-compose down -v

# 查看容器占用空间
docker system df

# 清理无用镜像
docker image prune -a
```

---

## 🔧 维护和更新

### 更新项目代码

```bash
# 拉取最新代码
git pull origin main

# 重新构建镜像
docker-compose build

# 重启服务
docker-compose up -d
```

### 数据库备份

```bash
# 备份数据库
docker-compose exec mysql mysqldump -uroot -p123456 aidemo1 > backup_$(date +%Y%m%d).sql

# 恢复数据库
docker-compose exec -T mysql mysql -uroot -p123456 aidemo1 < backup_20251226.sql
```

### 查看容器资源使用

```bash
docker stats
```

---

## 🐛 常见问题

### 1. 数据库连接失败

**问题：** 后端无法连接到 MySQL

**解决：**

```bash
# 检查容器是否运行
docker-compose ps

# 检查网络连接
docker-compose exec backend ping mysql

# 查看 MySQL 日志
docker-compose logs mysql
```

### 2. 前端无法连接后端

**问题：** 前端 404 或 CORS 错误

**解决：**

- 检查 `nginx.conf` 中的代理配置
- 确保后端容器正在运行
- 检查 `ALLOWED_HOSTS` 配置

```bash
# 查看 Nginx 配置是否有效
docker-compose exec frontend nginx -t
```

### 3. 磁盘空间不足

**解决：**

```bash
# 清理 Docker 无用文件
docker system prune -a

# 检查数据库大小
docker-compose exec mysql du -sh /var/lib/mysql
```

### 4. SSL 证书过期

**解决：**

```bash
# 自动续期（Certbot）
sudo certbot renew --dry-run  # 测试续期
sudo certbot renew           # 真实续期

# 复制新证书
sudo cp /etc/letsencrypt/live/your-domain.com/fullchain.pem ./certs/your-domain.com.crt
sudo cp /etc/letsencrypt/live/your-domain.com/privkey.pem ./certs/your-domain.com.key

# 重启容器
docker-compose restart frontend
```

---

## 🔐 安全建议

1. **更改默认密码**
   - MySQL root 密码
   - Django 超级用户密码

2. **配置防火墙**
   ```bash
   sudo ufw enable
   sudo ufw allow 22/tcp
   sudo ufw allow 80/tcp
   sudo ufw allow 443/tcp
   ```

3. **定期备份数据库**
   ```bash
   # 编辑 crontab
   crontab -e
   
   # 添加每日备份任务
   0 2 * * * cd /home/username/AI_Demo1 && docker-compose exec -T mysql mysqldump -uroot -p123456 aidemo1 > backups/backup_$(date +\%Y\%m\%d).sql
   ```

4. **使用 HTTPS**
   - 申请 SSL 证书
   - 强制使用 HTTPS

5. **隐藏敏感信息**
   - 不要在 `.env` 中提交密钥
   - 使用 `.gitignore` 排除敏感文件

---

## 📈 性能优化

### 1. 增加 Gunicorn Worker 数量

编辑 `docker-compose.yml`：

```yaml
command: >
  sh -c "
    python manage.py migrate &&
    gunicorn AI_Demo1.wsgi:application --bind 0.0.0.0:8000 --workers 8
  "
```

### 2. Redis 缓存优化

```bash
# 编辑 Redis 配置
docker-compose exec redis redis-cli CONFIG SET maxmemory 256mb
docker-compose exec redis redis-cli CONFIG SET maxmemory-policy allkeys-lru
```

### 3. Nginx 优化

在 `nginx.conf` 中添加：

```nginx
client_max_body_size 50M;  # 上传文件大小限制
keepalive_timeout 65;      # 连接超时
```

---

## 🚀 CI/CD 集成（可选）

### 自动部署脚本

创建 `deploy.sh`：

```bash
#!/bin/bash
cd /home/username/AI_Demo1
git pull origin main
docker-compose build
docker-compose up -d
docker-compose exec backend python manage.py migrate
```

设置 Git Hook：

```bash
chmod +x deploy.sh
# 在 Git 服务器上配置 push hook 调用此脚本
```

---

## 📞 需要帮助？

查看 Docker 官方文档：https://docs.docker.com/

---

**更新时间：** 2025-12-26
