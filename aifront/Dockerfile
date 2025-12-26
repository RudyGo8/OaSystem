# 前端 Dockerfile
FROM node:18-alpine as builder

WORKDIR /app

# 复制前端项目文件
COPY . .

# 安装依赖
RUN npm install

# 构建项目
RUN npm run build

# 运行阶段
FROM nginx:alpine

# 复制 nginx 配置
COPY nginx.conf /etc/nginx/conf.d/default.conf

# 复制构建产物
COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
