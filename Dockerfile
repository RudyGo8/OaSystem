# 后端 Dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    mysql-client \
    gcc \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# 复制 requirements.txt（注意项目用的是 requirement.txt）
COPY aibackend/requirement.txt .

# 安装 Python 依赖
RUN pip install --no-cache-dir -r requirement.txt

# 安装 gunicorn
RUN pip install --no-cache-dir gunicorn

# 复制项目文件
COPY aibackend/ .

# 暴露端口
EXPOSE 8000

# 启动命令（生产环境用 gunicorn）
CMD ["gunicorn", "AI_Demo1.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "4"]
