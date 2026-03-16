# Dockerfile - 完整后端部署

FROM python:3.11-slim

WORKDIR /app

# 安装依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY app/ ./app/
COPY README.md .

# 创建上传目录
RUN mkdir -p test_files

# 暴露端口
EXPOSE 8080

# 启动命令
CMD ["python", "app/main.py"]
