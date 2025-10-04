# 1. 使用官方轻量级 Python 镜像
FROM python:3.12-slim

# 2. 设置工作目录
WORKDIR /app

# 3. 复制依赖文件并安装依赖
# 单独复制 requirements.txt 可以利用 Docker 的层缓存机制
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. 复制项目所有文件
COPY . .

# 5. 声明容器对外暴露的端口
EXPOSE 8000

# 6. 定义容器启动时执行的命令
# 使用 0.0.0.0 使其可以从外部访问
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
