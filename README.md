# Agent Test Suite - AI Agent综合测试平台

🤖 一个全面的Agent能力测试网站，支持多格式文件I/O、子进程执行、安全测试、Web UI交互、MCP协议和Skill测试。

## 📋 功能特性

### 1. 📁 多格式文件I/O
- 支持 JSON, YAML, XML, CSV, Markdown, TXT, Binary 格式
- 文件上传/下载
- 格式转换 (JSON ↔ YAML ↔ XML)
- 文件解析和验证

### 2. ⚙️ 子进程测试
- 安全的命令执行环境
- 超时控制
- 输出捕获
- 环境变量配置

### 3. 🛡️ 安全测试
- 路径遍历攻击检测
- 命令注入检测
- XSS攻击检测
- SQL注入模式检测
- 输入净化工具

### 4. 🌐 Web UI交互
- WebSocket实时通信
- Server-Sent Events (SSE) 流式响应
- 表单处理
- AJAX请求测试

### 5. 🔌 MCP (Model Context Protocol)
- 资源管理 (Resources)
- 工具调用 (Tools)
- 模拟MCP服务器端点

### 6. 🎯 Skill测试
- Skill注册表
- 模拟Skill执行
- 参数验证
- 执行结果展示

## 🚀 快速开始

### 安装依赖

```bash
cd /home/tradingbot/.openclaw/workspace/agent-test-suite
pip install -r requirements.txt
```

### 启动服务

```bash
./run.sh
```

或使用Python直接启动:

```bash
python app/main.py
```

服务将在 http://localhost:8080 启动

## 📚 API端点

### 健康检查
- `GET /api/health` - 服务健康状态
- `GET /api/stats` - 服务器统计信息

### 文件I/O
- `POST /api/file/upload` - 上传文件
- `POST /api/file/parse` - 解析文件
- `POST /api/file/convert` - 格式转换
- `GET /api/file/list` - 列出文件
- `GET /api/file/download/{filename}` - 下载文件

### 子进程
- `POST /api/subprocess/execute` - 执行命令
- `GET /api/subprocess/safe-commands` - 安全命令列表

### 安全测试
- `POST /api/security/test` - 安全测试
- `GET /api/security/patterns` - 安全检测模式

### MCP
- `GET /api/mcp/resources` - 列出资源
- `GET /api/mcp/resource` - 读取资源
- `GET /api/mcp/tools` - 列出工具
- `POST /api/mcp/tool/call` - 调用工具

### Skill
- `GET /api/skills` - 列出Skills
- `POST /api/skills/execute` - 执行Skill

### WebSocket
- `WS /ws` - WebSocket连接

### SSE
- `GET /api/sse/stream` - 流式响应

## 🔒 安全特性

- 路径遍历防护
- 命令白名单机制
- 危险命令过滤
- 输入HTML转义
- 安全沙箱环境

## 🛠️ 技术栈

- **后端**: Python 3.8+, FastAPI
- **前端**: HTML5, CSS3, Vanilla JavaScript
- **实时通信**: WebSocket, Server-Sent Events
- **数据验证**: Pydantic

## 📁 项目结构

```
agent-test-suite/
├── app/
│   ├── main.py          # 主应用
│   └── static/
│       └── index.html   # Web UI
├── test_files/          # 上传文件存储
├── requirements.txt     # Python依赖
├── run.sh              # 启动脚本
└── README.md           # 项目文档
```

## 📝 使用示例

### 上传文件
```bash
curl -X POST -F "file=@test.json" http://localhost:8080/api/file/upload
```

### 执行安全命令
```bash
curl -X POST http://localhost:8080/api/subprocess/execute \
  -H "Content-Type: application/json" \
  -d '{"command": "echo Hello", "timeout": 30, "safe_mode": true}'
```

### 调用MCP工具
```bash
curl -X POST http://localhost:8080/api/mcp/tool/call \
  -H "Content-Type: application/json" \
  -d '{"tool_name": "file_read", "parameters": {"path": "/tmp/test.txt"}}'
```

### 执行Skill
```bash
curl -X POST http://localhost:8080/api/skills/execute \
  -H "Content-Type: application/json" \
  -d '{"skill_name": "weather", "parameters": {"location": "北京"}}'
```

## 🔧 配置

可通过环境变量配置:
- `PORT` - 服务端口 (默认: 8080)
- `HOST` - 绑定地址 (默认: 0.0.0.0)
- `UPLOAD_DIR` - 上传文件目录

## 📄 许可证

MIT License
