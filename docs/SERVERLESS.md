# Serverless 适配方案

## 🔧 需要 Serverless 支持的功能

| 功能 | 纯前端限制 | Serverless 解决方案 |
|------|-----------|-------------------|
| **真实子进程执行** | 浏览器无法执行系统命令 | Vercel/Python Function |
| **文件持久化** | LocalStorage 容量有限 (~5MB) | Cloudflare R2 / AWS S3 |
| **WebSocket 实时通信** | 需要后端服务器 | Vercel Edge + PartyKit |
| **SSE 流式响应** | 可模拟但非真实 | Vercel Streaming |
| **MCP 真实调用** | 只能 Mock | Serverless Function |
| **Skill 真实执行** | 只能 Mock | Serverless Function |

## 📦 推荐部署架构

```
┌─────────────────────────────────────────────────────────┐
│                     前端 (GitHub Pages)                  │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────────┐   │
│  │ 文件I/O │ │安全测试 │ │MCP模拟  │ │Skill模拟   │   │
│  │ (本地)  │ │ (本地)  │ │(可切换) │ │(可切换)    │   │
│  └────┬────┘ └─────────┘ └────┬────┘ └──────┬──────┘   │
│       │                        │             │          │
│       ▼                        ▼             ▼          │
│  ┌─────────────────────────────────────────────────┐   │
│  │         API 路由 (Vercel Edge Functions)         │   │
│  │  /api/subprocess/*  /api/mcp/*  /api/skills/*   │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────┐
│                  Vercel Serverless                       │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐ │
│  │ subprocess  │  │   MCP API   │  │   Skill API     │ │
│  │  Function   │  │  Function   │  │    Function     │ │
│  └─────────────┘  └─────────────┘  └─────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

## 🚀 部署配置

### 方案1: Vercel (推荐 ⭐)

**优势:**
- 免费额度充足 (125k 请求/天)
- Python + Node.js 原生支持
- Edge Functions 低延迟
- WebSocket 支持 (需配置)
- 自动 CI/CD

**适用功能:**
- ✅ 子进程执行 (Python)
- ✅ MCP/Skill API
- ✅ 文件处理 (临时存储)
- ⚠️ WebSocket (需要额外配置)

### 方案2: Cloudflare Workers

**优势:**
- 全球边缘部署
- 极低的冷启动时间
- 免费额度高 (100k 请求/天)
- R2 对象存储集成

**适用功能:**
- ✅ MCP/Skill API (轻量级)
- ✅ 安全检测 API
- ✅ 格式转换 API
- ❌ 子进程 (不支持)

### 方案3: Render

**优势:**
- 完整服务器环境
- 支持 WebSocket
- 支持长时间运行
- 免费 tier 可用

**适用功能:**
- ✅ 所有功能完整支持
- ✅ WebSocket 原生支持
- ✅ 子进程完整权限

## 📋 具体适配代码

### Vercel API Route (Python)

```python
# api/subprocess.py
from http.server import BaseHTTPRequestHandler
import json
import subprocess

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        data = json.loads(post_data)
        
        cmd = data.get('command', '')
        timeout = data.get('timeout', 30)
        
        # 安全限制
        allowed = ['echo', 'cat', 'ls', 'pwd', 'python', 'node']
        if not any(cmd.startswith(a) for a in allowed):
            self.send_response(403)
            self.end_headers()
            self.wfile.write(json.dumps({'error': 'Command not allowed'}).encode())
            return
        
        try:
            result = subprocess.run(
                cmd, shell=True, capture_output=True,
                text=True, timeout=timeout
            )
            response = {
                'stdout': result.stdout,
                'stderr': result.stderr,
                'returncode': result.returncode
            }
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode())
        except Exception as e:
            self.send_response(500)
            self.end_headers()
            self.wfile.write(json.dumps({'error': str(e)}).encode())
```

### Vercel API Route (Node.js/Edge)

```javascript
// api/mcp/[...path].js
export const config = { runtime: 'edge' };

const MCP_RESOURCES = {
    'user/profile': {
        id: 'user_123',
        name: 'Test User',
        email: 'test@example.com'
    },
    'system/status': {
        cpu: '45%',
        memory: '60%',
        uptime: '3d 12h'
    }
};

export default async function handler(request) {
    const url = new URL(request.url);
    const path = url.pathname.replace('/api/mcp/', '');
    
    if (path === 'resources') {
        return Response.json({ resources: Object.keys(MCP_RESOURCES) });
    }
    
    if (path.startsWith('resource/')) {
        const resourceId = path.replace('resource/', '');
        const data = MCP_RESOURCES[resourceId];
        if (data) {
            return Response.json({ data });
        }
        return Response.json({ error: 'Not found' }, { status: 404 });
    }
    
    return Response.json({ error: 'Invalid path' }, { status: 400 });
}
```

## 🛠️ 部署步骤

### 1. Vercel 部署 (完整后端)

```bash
# 1. 安装 Vercel CLI
npm i -g vercel

# 2. 创建配置文件
cat > vercel.json << 'EOF'
{
  "version": 2,
  "builds": [
    { "src": "api/**/*.py", "use": "@vercel/python" },
    { "src": "package.json", "use": "@vercel/static-build" }
  ],
  "routes": [
    { "src": "/api/(.*)", "dest": "/api/$1" },
    { "src": "/(.*)", "dest": "/$1" }
  ],
  "env": {
    "PYTHONPATH": "."
  }
}
EOF

# 3. 部署
vercel --prod
```

### 2. Cloudflare Workers 部署 (轻量级 API)

```bash
# 安装 Wrangler
npm install -g wrangler

# 登录
wrangler login

# 创建项目
wrangler init agent-test-api

# 部署
wrangler deploy
```

### 3. Render 部署 (完整服务器)

1. 访问 https://render.com
2. 点击 "New Web Service"
3. 连接 GitHub 仓库
4. 配置:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python app/main.py`
   - **Plan:** Free
5. 点击部署

## 🎯 功能分级部署建议

### Tier 1 - 纯静态 (GitHub Pages)
- ✅ 文件格式转换 (JSON/YAML/XML)
- ✅ 安全模式检测
- ✅ MCP/Skill Mock 界面
- ✅ 本地文件预览

### Tier 2 - Serverless API (Vercel)
- ✅ 安全命令执行 (受限子进程)
- ✅ MCP 资源读取
- ✅ Skill 模拟执行
- ✅ 格式验证 API

### Tier 3 - 完整服务器 (Render/Fly.io)
- ✅ 完整子进程权限
- ✅ WebSocket 实时通信
- ✅ 文件持久化存储
- ✅ 长时间运行任务

## 💰 成本对比

| 平台 | 免费额度 | 超出费用 | 适合场景 |
|-----|---------|---------|---------|
| GitHub Pages | 无限 | 免费 | 纯静态 |
| Vercel | 125k/天 | $0.40/百万 | API + 静态 |
| Cloudflare Workers | 100k/天 | $0.50/百万 | 轻量 API |
| Render | 750h/月 | $7/月 | 完整后端 |
| Fly.io | $5/月额度 | 按量 | 容器部署 |

## 🔌 混合部署推荐

**最佳实践架构:**

1. **GitHub Pages** - 主站点 (静态 UI)
2. **Vercel Functions** - API 层 (子进程、MCP、Skill)
3. **Cloudflare R2** - 文件存储 (免费 10GB)
4. **PartyKit** - WebSocket (如需要实时通信)

这样可以获得：
- 🆓 完全免费的静态托管
- ⚡ 边缘部署的低延迟 API
- 💾 可靠的文件存储
- 🔌 可选的实时通信
