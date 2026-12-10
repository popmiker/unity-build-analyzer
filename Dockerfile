# 基础镜像：一个带 Python 3.11 的精简 Linux 系统
FROM python:3.11-slim

# 在镜像里创建一个工作目录 /app，并切换到它
WORKDIR /app

# 把当前文件夹里的 analyze.py 复制进镜像的 /app 目录
COPY analyze.py .

# 指定容器启动时默认执行的命令
ENTRYPOINT ["python", "analyze.py"]
