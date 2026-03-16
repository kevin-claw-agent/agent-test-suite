#!/bin/bash

# Agent Test Suite - 一键部署脚本
# 支持: Vercel, Cloudflare Workers, Render

set -e

echo "🚀 Agent Test Suite 部署工具"
echo "================================"
echo ""

# 检查参数
DEPLOY_TARGET=${1:-"vercel"}

show_help() {
    echo "用法: ./deploy.sh [target]"
    echo ""
    echo "部署目标:"
    echo "  vercel     - Vercel Serverless (推荐)"
    echo "  cloudflare - Cloudflare Workers"
    echo "  render     - Render Web Service"
    echo "  docker     - 本地 Docker"
    echo "  static     - 纯静态 (GitHub Pages)"
    echo ""
    echo "示例:"
    echo "  ./deploy.sh vercel"
    echo "  ./deploy.sh static"
}

deploy_vercel() {
    echo "🎯 部署到 Vercel..."
    
    # 检查 Vercel CLI
    if ! command -v vercel &> /dev/null; then
        echo "📦 安装 Vercel CLI..."
        npm install -g vercel
    fi
    
    # 检查登录状态
    if ! vercel whoami &> /dev/null; then
        echo "🔑 请先登录 Vercel..."
        vercel login
    fi
    
    # 安装依赖
    echo "📦 安装依赖..."
    npm install
    
    # 部署
    echo "🚀 开始部署..."
    vercel --prod
    
    echo ""
    echo "✅ Vercel 部署完成!"
    echo "📖 查看文档: https://vercel.com/docs"
}

deploy_cloudflare() {
    echo "🎯 部署到 Cloudflare Workers..."
    
    # 检查 Wrangler
    if ! command -v wrangler &> /dev/null; then
        echo "📦 安装 Wrangler..."
        npm install -g wrangler
    fi
    
    # 检查登录
    if ! wrangler whoami &> /dev/null; then
        echo "🔑 请先登录 Cloudflare..."
        wrangler login
    fi
    
    # 部署
    echo "🚀 开始部署..."
    wrangler deploy
    
    echo ""
    echo "✅ Cloudflare Workers 部署完成!"
    echo "⚠️  注意: Workers 不支持子进程功能"
}

deploy_render() {
    echo "🎯 部署到 Render..."
    echo ""
    echo "Render 需要手动配置:"
    echo "1. 访问 https://dashboard.render.com"
    echo "2. 点击 'New Web Service'"
    echo "3. 连接你的 GitHub 仓库"
    echo "4. 配置:"
    echo "   - Build Command: pip install -r requirements.txt"
    echo "   - Start Command: python app/main.py"
    echo "   - Plan: Free"
    echo "5. 点击部署"
    echo ""
    echo "或者使用 Render Blueprint:"
    echo "  https://render.com/docs/deploy-fastapi"
}

deploy_docker() {
    echo "🎯 本地 Docker 部署..."
    
    # 检查 Docker
    if ! command -v docker &> /dev/null; then
        echo "❌ 请先安装 Docker"
        exit 1
    fi
    
    echo "🔨 构建镜像..."
    docker build -t agent-test-suite .
    
    echo "🚀 启动容器..."
    docker run -d \
        -p 8080:8080 \
        --name agent-test \
        -v $(pwd)/test_files:/app/test_files \
        agent-test-suite
    
    echo ""
    echo "✅ Docker 部署完成!"
    echo "🌐 访问: http://localhost:8080"
    echo ""
    echo "常用命令:"
    echo "  docker logs -f agent-test    # 查看日志"
    echo "  docker stop agent-test       # 停止"
    echo "  docker rm agent-test         # 删除"
}

deploy_static() {
    echo "🎯 纯静态部署 (GitHub Pages)..."
    echo ""
    echo "1. 进入静态目录:"
    echo "   cd static-site"
    echo ""
    echo "2. 推送到 GitHub Pages:"
    echo "   git init"
    echo "   git add ."
    echo "   git commit -m 'Initial commit'"
    echo "   git remote add origin https://github.com/username/agent-test-suite.git"
    echo "   git push -u origin main"
    echo ""
    echo "3. 在 GitHub 设置中启用 Pages"
    echo ""
    echo "⚠️  注意: 纯静态版本功能受限"
    echo "   - 子进程: 仅模拟"
    echo "   - WebSocket: 仅模拟"
    echo "   - 文件存储: 浏览器内存 (刷新丢失)"
}

# 主流程
case "$DEPLOY_TARGET" in
    vercel)
        deploy_vercel
        ;;
    cloudflare|cf|workers)
        deploy_cloudflare
        ;;
    render)
        deploy_render
        ;;
    docker)
        deploy_docker
        ;;
    static|github|pages)
        deploy_static
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        echo "❌ 未知部署目标: $DEPLOY_TARGET"
        show_help
        exit 1
        ;;
esac
