# Agent Test Suite - Serverless 部署指南

## 🚀 快速开始

### 一键部署 (推荐 Vercel)

```bash
./deploy.sh vercel
```

### 手动部署

```bash
# 安装 Vercel CLI
npm install -g vercel

# 部署
vercel --prod
```

## 📊 功能支持矩阵

| 功能 | 纯静态 | Vercel | Cloudflare | Render |
|-----|--------|--------|------------|--------|
| 文件格式转换 | ✅ 本地 | ✅ API | ✅ API | ✅ 完整 |
| 文件上传/下载 | ⚠️ 内存 | ⚠️ 临时 | ✅ R2 | ✅ 持久 |
| 安全检测 | ✅ 本地 | ✅ API | ✅ Edge | ✅ 完整 |
| 子进程执行 | ❌ 模拟 | ✅ 受限 | ❌ 不支持 | ✅ 完整 |
| WebSocket | ❌ 模拟 | ⚠️ 需配置 | ✅ 原生 | ✅ 原生 |
| MCP API | ⚠️ 模拟 | ✅ API | ✅ Edge | ✅ 完整 |
| Skill 执行 | ⚠️ 模拟 | ✅ API | ✅ Edge | ✅ 完整 |
| SSE 流式 | ⚠️ 模拟 | ✅ 支持 | ✅ 支持 | ✅ 完整 |

## 🎯 推荐方案

### 方案 A: 纯静态 (GitHub Pages) - 免费
适合: 演示、个人使用、无需后端功能

```bash
# 部署
./deploy.sh static
```

**限制:**
- 文件存储在浏览器内存 (刷新丢失)
- 子进程仅返回模拟结果
- WebSocket 为模拟模式

---

### 方案 B: Vercel Serverless - 免费
适合: 需要 API 但预算有限

```bash
# 部署
./deploy.sh vercel
```

**包含:**
- ✅ 子进程执行 (安全限制)
- ✅ MCP/Skill API
- ✅ 格式转换 API
- ✅ CORS 支持

**限制:**
- 执行时间 ≤ 60秒
- 内存 ≤ 1GB
- 文件临时存储

---

### 方案 C: Render Web Service - 免费
适合: 需要完整功能

```bash
# 手动部署到 Render
./deploy.sh render
```

**包含:**
- ✅ 所有功能完整支持
- ✅ WebSocket 原生支持
- ✅ 文件持久化
- ✅ 长时间运行任务

---

### 方案 D: Docker 本地部署
适合: 开发测试、私有部署

```bash
./deploy.sh docker
```

## 🔧 配置文件说明

### Vercel (`vercel.json`)
- Python Functions 配置
- 路由规则
- CORS 设置
- 环境变量

### Cloudflare (`wrangler.toml`)
- Workers 配置
- R2 存储绑定
- 环境变量

### Render
- 使用 `Dockerfile`
- 自动检测 Python 项目
- 配置 Build/Start 命令

## 💰 成本估算

### 免费额度对比

| 平台 | 请求数 | 执行时间 | 存储 | 带宽 |
|-----|-------|---------|-----|-----|
| Vercel | 125k/天 | 1000 GB-hrs | - | 100 GB |
| Cloudflare Workers | 100k/天 | 50ms CPU | 1 GB | 100k/天 |
| Render | 750 hrs/月 | 无限 | 512 MB | 100 GB |
| GitHub Pages | 无限 | N/A | 1 GB | 100 GB |

### 超出费用

| 平台 | 每百万请求 | 每GB计算 | 每GB存储 |
|-----|-----------|---------|---------|
| Vercel | $0.40 | $40 | - |
| Cloudflare | $0.50 | - | $0.015 |
| Render | $7/月 | 包含 | 包含 |

## 🛠️ 自定义配置

### 添加自定义命令到白名单

编辑 `vercel.json`:
```json
{
  "env": {
    "ALLOWED_COMMANDS": "echo,cat,ls,pwd,my-custom-command"
  }
}
```

### 自定义 MCP Resources

编辑 `api/mcp.py`:
```python
RESOURCES = {
    'my/resource': {
        'uri': 'resource://my/resource',
        'name': 'My Resource',
        'data': { ... }
    }
}
```

### 添加新 Skill

编辑 `api/skills.py`:
```python
SKILLS = {
    'my_skill': {
        'name': 'my_skill',
        'description': 'My custom skill',
        'parameters': { ... }
    }
}
```

## 🔍 故障排除

### Vercel
```bash
# 查看日志
vercel logs --all

# 本地测试
vercel dev
```

### Cloudflare
```bash
# 本地测试
wrangler dev

# 查看日志
wrangler tail
```

### Render
- 查看 Dashboard Logs
- 检查 Build 日志

## 📚 相关链接

- [Vercel Docs](https://vercel.com/docs)
- [Cloudflare Workers Docs](https://developers.cloudflare.com/workers/)
- [Render Docs](https://render.com/docs)
- [FastAPI Deployment](https://fastapi.tiangolo.com/deployment/)

## 🤝 贡献

欢迎提交 PR 添加更多部署方案!
