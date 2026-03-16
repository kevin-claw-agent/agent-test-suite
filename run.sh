#!/bin/bash

# Agent Test Suite 启动脚本

echo "🚀 Agent Test Suite 启动中..."
echo ""

# 检查Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到 Python3"
    exit 1
fi

# 检查依赖
echo "📦 检查依赖..."
pip install -q -r requirements.txt

# 创建上传目录
mkdir -p test_files

# 启动服务
echo ""
echo "✅ 服务启动成功!"
echo "🌐 Web UI: http://localhost:8080"
echo "📁 上传目录: ./test_files"
echo ""
echo "按 Ctrl+C 停止服务"
echo ""

cd app && python3 main.py
