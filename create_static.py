"""
Agent Test Suite - Static Edition
适配 GitHub Pages 的纯前端版本
使用 Mock Service Worker 模拟后端API
"""

import os

STATIC_DIR = "/home/tradingbot/.openclaw/workspace/agent-test-suite/static-site"
os.makedirs(f"{STATIC_DIR}/js", exist_ok=True)
os.makedirs(f"{STATIC_DIR}/css", exist_ok=True)
os.makedirs(f"{STATIC_DIR}/mock_data", exist_ok=True)

# 纯前端主应用
index_html = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🤖 Agent Test Suite - Static Edition</title>
    <link rel="stylesheet" href="css/style.css">
</head>
<body>
    <div id="ws-status" class="ws-offline">● 静态模式</div>
    
    <header>
        <h1>🤖 Agent Test Suite</h1>
        <p>AI Agent综合测试平台 - <span style="color:#fbbf24">静态版</span> | 
           <a href="https://github.com/yourname/agent-test-suite" style="color:white">GitHub</a></p>
    </header>
    
    <nav>
        <button class="active" onclick="showSection('dashboard')">📊 仪表盘</button>
        <button onclick="showSection('fileio')">📁 文件I/O</button>
        <button onclick="showSection('subprocess')">⚙️ 子进程</button>
        <button onclick="showSection('security')">🛡️ 安全测试</button>
        <button onclick="showSection('webui')">🌐 Web UI</button>
        <button onclick="showSection('mcp')">🔌 MCP协议</button>
        <button onclick="showSection('skill')">🎯 Skill测试</button>
        <button onclick="showSection('deploy')">🚀 部署</button>
    </nav>
    
    <main>
        <!-- 静态模式提示 -->
        <div id="static-notice" class="notice-banner">
            <strong>📢 当前为静态演示模式</strong>
            <p>文件存储在浏览器内存中，页面刷新后数据会丢失。</p>
            <p>如需完整功能，请 <a href="#" onclick="showSection('deploy')">部署后端服务</a>。</p>
        </div>
        
        <!-- 仪表盘 -->
        <section id="dashboard" class="section active">
            <div class="grid">
                <div class="card">
                    <h2>📊 系统状态</h2>
                    <div id="system-stats">
                        <span class="badge badge-success">静态模式运行中</span>
                        <p>模式: Browser-only (无后端)</p>
                        <p>存储: Memory + LocalStorage</p>
                        <p>时间: <span id="current-time">--</span></p>
                    </div>
                </div>
                
                <div class="card">
                    <h2>📁 文件统计</h2>
                    <div id="file-stats-static">
                        <p>内存文件: <span id="mem-file-count">0</span></p>
                        <p>LocalStorage: <span id="ls-usage">0 KB</span></p>
                        <p>IndexedDB: <span class="badge badge-info">可用</span></p>
                    </div>
                </div>
                
                <div class="card">
                    <h2>✅ 功能对比</h2>
                    <table class="feature-table">
                        <tr><th>功能</th><th>静态版</th><th>完整版</th></tr>
                        <tr><td>文件上传/解析</td><td class="text-success">✓ 模拟</td><td class="text-success">✓ 完整</td></tr>
                        <tr><td>格式转换</td><td class="text-success">✓ 本地</td><td class="text-success">✓ 完整</td></tr>
                        <tr><td>子进程执行</td><td class="text-warning">✗ 模拟</td><td class="text-success">✓ 完整</td></tr>
                        <tr><td>安全测试</td><td class="text-success">✓ 本地</td><td class="text-success">✓ 完整</td></tr>
                        <tr><td>WebSocket</td><td class="text-warning">✗ 模拟</td><td class="text-success">✓ 完整</td></tr>
                        <tr><td>MCP调用</td><td class="text-success">✓ 模拟</td><td class="text-success">✓ 完整</td></tr>
                        <tr><td>Skill执行</td><td class="text-success">✓ 模拟</td><td class="text-success">✓ 完整</td></tr>
                    </table>
                </div>
                
                <div class="card">
                    <h2>🚀 快速部署</h2>
                    <p>一键部署到云端获得完整功能：</p>
                    <div class="btn-group">
                        <a href="#" onclick="showSection('deploy')" class="btn btn-primary">查看部署方案</a>
                    </div>
                </div>
            </div>
        </section>
        
        <!-- 文件I/O -->
        <section id="fileio" class="section">
            <div class="grid">
                <div class="card">
                    <h2>📤 文件上传 (模拟)</h2>
                    <div class="form-group">
                        <label>选择文件</label>
                        <input type="file" id="upload-file" multiple>
                    </div>
                    <button class="btn btn-primary" onclick="uploadFileStatic()">上传到内存</button>
                    <div id="upload-result" class="result-box" style="display:none;"></div>
                </div>
                
                <div class="card">
                    <h2>📋 内存文件列表</h2>
                    <button class="btn btn-success" onclick="listFilesStatic()">刷新列表</button>
                    <button class="btn btn-danger" onclick="clearAllFiles()">清空全部</button>
                    <div id="file-list-static" class="result-box">
                        <p>暂无文件</p>
                    </div>
                </div>
            </div>
            
            <div class="card">
                <h2>🔄 文件格式转换 (本地处理)</h2>
                <div class="grid grid-2">
                    <div>
                        <div class="form-group">
                            <label>源格式</label>
                            <select id="convert-source">
                                <option value="json">JSON</option>
                                <option value="yaml">YAML</option>
                            </select>
                        </div>
                        <div class="form-group">
                            <label>目标格式</label>
                            <select id="convert-target">
                                <option value="yaml">YAML</option>
                                <option value="json">JSON</option>
                                <option value="xml">XML</option>
                            </select>
                        </div>
                    </div>
                    <div>
                        <div class="form-group">
                            <label>内容</label>
                            <textarea id="convert-content" placeholder='{"name": "test", "value": 123}'></textarea>
                        </div>
                    </div>
                </div>
                <button class="btn btn-primary" onclick="convertFileStatic()">转换 (纯前端)</button>
                <div id="convert-result" class="result-box" style="display:none;"></div>
            </div>
        </section>
        
        <!-- 子进程 -->
        <section id="subprocess" class="section">
            <div class="grid">
                <div class="card">
                    <h2>⚙️ 命令执行 (模拟)</h2>
                    <div class="alert alert-info">
                        💡 静态模式下命令不会真正执行，返回模拟结果。
                    </div>
                    <div class="form-group">
                        <label>命令</label>
                        <input type="text" id="cmd-input" placeholder="echo Hello World">
                    </div>
                    <button class="btn btn-primary" onclick="executeCommandStatic()">执行 (模拟)</button>
                    <div id="cmd-result" class="result-box" style="display:none;"></div>
                </div>
                
                <div class="card">
                    <h2>📝 模拟命令示例</h2>
                    <div class="btn-group">
                        <button class="btn" onclick="fillCommand('ls -la')">ls -la</button>
                        <button class="btn" onclick="fillCommand('cat /etc/passwd')">cat passwd</button>
                        <button class="btn" onclick="fillCommand('python3 --version')">python --version</button>
                        <button class="btn" onclick="fillCommand('npm install')">npm install</button>
                    </div>
                    <p class="text-secondary" style="margin-top:1rem;">
                        这些命令只会返回模拟输出，不会真正执行。
                    </p>
                </div>
            </div>
        </section>
        
        <!-- 安全测试 -->
        <section id="security" class="section">
            <div class="card">
                <h2>🛡️ 安全测试工具</h2>
                <div class="tabs">
                    <button class="tab-btn active" onclick="showTab('sec-path')">路径遍历</button>
                    <button class="tab-btn" onclick="showTab('sec-cmd')">命令注入</button>
                    <button class="tab-btn" onclick="showTab('sec-xss')">XSS攻击</button>
                </div>
                
                <div id="sec-path" class="tab-content active">
                    <div class="form-group">
                        <label>输入路径</label>
                        <input type="text" id="path-input" placeholder="../../../etc/passwd">
                    </div>
                    <button class="btn btn-primary" onclick="testSecurityStatic('path')">测试 (本地)</button>
                </div>
                
                <div id="sec-cmd" class="tab-content">
                    <div class="form-group">
                        <label>输入命令</label>
                        <input type="text" id="cmdsec-input" placeholder="cat file; rm -rf /">
                    </div>
                    <button class="btn btn-primary" onclick="testSecurityStatic('cmd')">测试 (本地)</button>
                </div>
                
                <div id="sec-xss" class="tab-content">
                    <div class="form-group">
                        <label>输入文本</label>
                        <input type="text" id="xss-input" placeholder="<script>alert('xss')</script>">
                    </div>
                    <button class="btn btn-primary" onclick="testSecurityStatic('xss')">测试 (本地)</button>
                </div>
                
                <div id="security-result" class="result-box" style="display:none;"></div>
            </div>
        </section>
        
        <!-- Web UI -->
        <section id="webui" class="section">
            <div class="grid">
                <div class="card">
                    <h2>🔌 WebSocket (模拟)</h2>
                    <div id="ws-messages" class="result-box" style="height: 200px; overflow-y: auto;">
                        <p class="text-secondary">静态模式下 WebSocket 为模拟状态</p>
                    </div>
                    <div class="form-group">
                        <label>发送消息</label>
                        <input type="text" id="ws-input" placeholder="输入消息...">
                    </div>
                    <button class="btn btn-primary" onclick="sendWsStatic()">发送 (模拟)</button>
                </div>
                
                <div class="card">
                    <h2>📡 Server-Sent Events (模拟)</h2>
                    <div id="sse-messages" class="result-box" style="height: 200px; overflow-y: auto;">
                        <p>点击开始模拟流式数据</p>
                    </div>
                    <button class="btn btn-primary" onclick="startSSEStatic()">开始模拟</button>
                </div>
            </div>
        </section>
        
        <!-- MCP -->
        <section id="mcp" class="section">
            <div class="grid">
                <div class="card">
                    <h2>📦 MCP资源 (模拟)</h2>
                    <button class="btn btn-success" onclick="listMCPResourcesStatic()">列出资源</button>
                    <div id="mcp-resources" class="result-box" style="margin-top: 1rem;"></div>
                </div>
                
                <div class="card">
                    <h2>🔧 MCP工具 (模拟)</h2>
                    <button class="btn btn-success" onclick="listMCPToolsStatic()">列出工具</button>
                    <div id="mcp-tools" class="result-box" style="margin-top: 1rem;"></div>
                </div>
            </div>
            
            <div class="card">
                <h2>🎯 调用MCP工具 (模拟)</h2>
                <div class="grid grid-2">
                    <div>
                        <div class="form-group">
                            <label>工具名称</label>
                            <select id="mcp-tool-name">
                                <option value="file_read">file_read</option>
                                <option value="file_write">file_write</option>
                                <option value="execute_command">execute_command</option>
                                <option value="search_web">search_web</option>
                            </select>
                        </div>
                        <div class="form-group">
                            <label>参数 (JSON)</label>
                            <textarea id="mcp-tool-params">{"path": "/tmp/test.txt"}</textarea>
                        </div>
                        <button class="btn btn-primary" onclick="callMCPToolStatic()">调用</button>
                    </div>
                    <div>
                        <div id="mcp-call-result" class="result-box" style="height: 100%;">
                            <p>结果将显示在这里</p>
                        </div>
                    </div>
                </div>
            </div>
        </section>
        
        <!-- Skill -->
        <section id="skill" class="section">
            <div class="card">
                <h2>🎭 可用Skills (模拟)</h2>
                <button class="btn btn-success" onclick="listSkillsStatic()">刷新列表</button>
                <div id="skills-list" class="result-box" style="margin-top: 1rem;"></div>
            </div>
            
            <div class="card">
                <h2>⚡ 执行Skill (模拟)</h2>
                <div class="grid grid-2">
                    <div>
                        <div class="form-group">
                            <label>Skill名称</label>
                            <select id="skill-name">
                                <option value="weather">weather - 获取天气</option>
                                <option value="translate">translate - 翻译文本</option>
                                <option value="code_analysis">code_analysis - 代码分析</option>
                            </select>
                        </div>
                        <div class="form-group">
                            <label>参数 (JSON)</label>
                            <textarea id="skill-params">{"location": "北京", "days": 3}</textarea>
                        </div>
                        <button class="btn btn-primary" onclick="executeSkillStatic()">执行</button>
                    </div>
                    <div>
                        <div id="skill-result" class="result-box" style="height: 100%;">
                            <p>执行结果将显示在这里</p>
                        </div>
                    </div>
                </div>
            </div>
        </section>
        
        <!-- 部署 -->
        <section id="deploy" class="section">
            <div class="grid">
                <div class="card">
                    <h2>🚀 部署方案对比</h2>
                    <table class="feature-table">
                        <tr><th>平台</th><th>费用</th><th>难度</th><th>功能</th></tr>
                        <tr>
                            <td><strong>GitHub Pages</strong></td>
                            <td class="text-success">免费</td>
                            <td class="text-success">简单</td>
                            <td>仅静态</td>
                        </tr>
                        <tr>
                            <td><strong>Vercel</strong></td>
                            <td class="text-success">免费</td>
                            <td class="text-success">简单</td>
                            <td>Serverless Functions</td>
                        </tr>
                        <tr>
                            <td><strong>Render</strong></td>
                            <td class="text-success">免费</td>
                            <td class="text-success">简单</td>
                            <td>完整后端</td>
                        </tr>
                        <tr>
                            <td><strong>Railway</strong></td>
                            <td class="text-warning">$5/月</td>
                            <td class="text-success">简单</td>
                            <td>完整后端</td>
                        </tr>
                        <tr>
                            <td><strong>Fly.io</strong></td>
                            <td class="text-success">免费额度</td>
                            <td class="text-warning">中等</td>
                            <td>完整后端</td>
                        </tr>
                    </table>
                </div>
                
                <div class="card">
                    <h2>📦 推荐：Render 部署 (免费)</h2>
                    <ol>
                        <li>Fork 项目到你的 GitHub</li>
                        <li>访问 <a href="https://render.com" target="_blank">render.com</a></li>
                        <li>点击 "New Web Service"</li>
                        <li>选择你的 GitHub 仓库</li>
                        <li>配置:
                            <ul>
                                <li>Build Command: <code>pip install -r requirements.txt</code></li>
                                <li>Start Command: <code>python app/main.py</code></li>
                            </ul>
                        </li>
                        <li>点击部署，约2分钟完成</li>
                    </ol>
                    <a href="https://render.com" target="_blank" class="btn btn-primary">前往 Render</a>
                </div>
                
                <div class="card">
                    <h2>⚡ 推荐：Vercel 部署 (Serverless)</h2>
                    <ol>
                        <li>安装 Vercel CLI: <code>npm i -g vercel</code></li>
                        <li>项目根目录运行: <code>vercel</code></li>
                        <li>按提示配置</li>
                    </ol>
                    <p>已创建 <code>vercel.json</code> 配置文件</p>
                    <a href="https://vercel.com" target="_blank" class="btn btn-primary">前往 Vercel</a>
                </div>
                
                <div class="card">
                    <h2>🐳 Docker 部署</h2>
                    <pre class="code-block">docker build -t agent-test-suite .
docker run -p 8080:8080 agent-test-suite</pre>
                    <p>已创建 Dockerfile，支持一键容器化部署</p>
                </div>
            </div>
        </section>
    </main>
    
    <script src="js/mock-data.js"></script>
    <script src="js/app.js"></script>
</body>
</html>'''

# CSS样式
css_content = '''/* 静态版样式 */
:root {
    --primary: #6366f1;
    --primary-dark: #4f46e5;
    --success: #10b981;
    --warning: #f59e0b;
    --danger: #ef4444;
    --info: #3b82f6;
    --bg-dark: #0f172a;
    --bg-card: #1e293b;
    --text-primary: #f1f5f9;
    --text-secondary: #94a3b8;
    --border: #334155;
}

* { margin: 0; padding: 0; box-sizing: border-box; }

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    background: var(--bg-dark);
    color: var(--text-primary);
    line-height: 1.6;
    min-height: 100vh;
}

/* 静态模式提示 */
.notice-banner {
    background: linear-gradient(135deg, #f59e0b20, #d9770620);
    border: 1px solid #f59e0b50;
    border-radius: 12px;
    padding: 1rem 1.5rem;
    margin: 0 2rem 1.5rem;
}

.notice-banner strong {
    color: #fbbf24;
    display: block;
    margin-bottom: 0.5rem;
}

.notice-banner a {
    color: #60a5fa;
}

/* 状态徽章 */
#ws-status {
    position: fixed;
    top: 1rem;
    right: 1rem;
    padding: 0.5rem 1rem;
    border-radius: 20px;
    font-size: 0.85rem;
    z-index: 1000;
}

.ws-offline {
    background: #6b7280;
    color: white;
}

/* 头部 */
header {
    background: linear-gradient(135deg, var(--primary) 0%, var(--primary-dark) 100%);
    padding: 2rem;
    text-align: center;
    box-shadow: 0 4px 20px rgba(99, 102, 241, 0.3);
}

header h1 { font-size: 2.5rem; margin-bottom: 0.5rem; }
header p { opacity: 0.9; font-size: 1.1rem; }

/* 导航 */
nav {
    background: var(--bg-card);
    padding: 1rem 2rem;
    display: flex;
    gap: 0.5rem;
    flex-wrap: wrap;
    justify-content: center;
    border-bottom: 1px solid var(--border);
    position: sticky;
    top: 0;
    z-index: 100;
}

nav button {
    padding: 0.75rem 1.5rem;
    background: transparent;
    border: 2px solid var(--border);
    color: var(--text-secondary);
    border-radius: 8px;
    cursor: pointer;
    font-size: 0.95rem;
    transition: all 0.3s;
}

nav button:hover { border-color: var(--primary); color: var(--primary); }
nav button.active { background: var(--primary); border-color: var(--primary); color: white; }

/* 主内容 */
main { max-width: 1400px; margin: 0 auto; padding: 2rem; }

.section { display: none; animation: fadeIn 0.3s ease; }
.section.active { display: block; }

@keyframes fadeIn {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}

/* 卡片 */
.card {
    background: var(--bg-card);
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1.5rem;
    border: 1px solid var(--border);
}

.card h2 { color: var(--primary); margin-bottom: 1rem; display: flex; align-items: center; gap: 0.5rem; }

/* 表单 */
.form-group { margin-bottom: 1rem; }
.form-group label { display: block; margin-bottom: 0.5rem; color: var(--text-secondary); font-size: 0.9rem; }

input, select, textarea {
    width: 100%;
    padding: 0.75rem 1rem;
    background: var(--bg-dark);
    border: 1px solid var(--border);
    border-radius: 8px;
    color: var(--text-primary);
    font-size: 1rem;
}

input:focus, select:focus, textarea:focus { outline: none; border-color: var(--primary); }
textarea { min-height: 120px; resize: vertical; font-family: monospace; }

/* 按钮 */
.btn {
    padding: 0.75rem 1.5rem;
    border: none;
    border-radius: 8px;
    cursor: pointer;
    font-size: 1rem;
    transition: all 0.3s;
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    text-decoration: none;
}

.btn-primary { background: var(--primary); color: white; }
.btn-primary:hover { background: var(--primary-dark); }
.btn-success { background: var(--success); color: white; }
.btn-danger { background: var(--danger); color: white; }
.btn-warning { background: var(--warning); color: black; }

.btn-group { display: flex; gap: 0.5rem; flex-wrap: wrap; margin: 1rem 0; }

/* 结果框 */
.result-box {
    background: var(--bg-dark);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 1rem;
    margin-top: 1rem;
    overflow-x: auto;
}

.result-box pre { margin: 0; white-space: pre-wrap; word-break: break-word; }

/* 网格 */
.grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 1.5rem; }
.grid-2 { grid-template-columns: repeat(2, 1fr); }

/* 标签页 */
.tabs { display: flex; gap: 0.5rem; margin-bottom: 1rem; border-bottom: 1px solid var(--border); padding-bottom: 0.5rem; }
.tab-btn { padding: 0.5rem 1rem; background: transparent; border: none; color: var(--text-secondary); cursor: pointer; border-bottom: 2px solid transparent; }
.tab-btn:hover { color: var(--text-primary); }
.tab-btn.active { color: var(--primary); border-bottom-color: var(--primary); }
.tab-content { display: none; }
.tab-content.active { display: block; }

/* 表格 */
.feature-table { width: 100%; border-collapse: collapse; }
.feature-table th, .feature-table td { padding: 0.75rem; text-align: left; border-bottom: 1px solid var(--border); }
.feature-table th { color: var(--text-secondary); font-weight: 500; }

/* 徽章 */
.badge { display: inline-block; padding: 0.25rem 0.75rem; border-radius: 20px; font-size: 0.85rem; }
.badge-success { background: rgba(16, 185, 129, 0.2); color: var(--success); }
.badge-info { background: rgba(59, 130, 246, 0.2); color: var(--info); }

/* 提示 */
.alert { padding: 1rem; border-radius: 8px; margin-bottom: 1rem; }
.alert-info { background: rgba(59, 130, 246, 0.1); border: 1px solid rgba(59, 130, 246, 0.3); }

/* 颜色 */
.text-success { color: var(--success); }
.text-warning { color: var(--warning); }
.text-secondary { color: var(--text-secondary); }

/* 代码块 */
.code-block {
    background: #0d1117;
    border-radius: 8px;
    padding: 1rem;
    overflow-x: auto;
    font-family: 'Consolas', 'Monaco', monospace;
    font-size: 0.9rem;
}

/* 响应式 */
@media (max-width: 768px) {
    header h1 { font-size: 1.75rem; }
    .grid-2 { grid-template-columns: 1fr; }
    nav { padding: 0.75rem; }
    .notice-banner { margin: 0 1rem 1rem; }
}'''

# 保存文件
with open(f"{STATIC_DIR}/index.html", "w") as f:
    f.write(index_html)
    
with open(f"{STATIC_DIR}/css/style.css", "w") as f:
    f.write(css_content)

print(f"✅ 静态网站已创建: {STATIC_DIR}/")
print("📁 文件结构:")
print(f"  - index.html")
print(f"  - css/style.css")
print(f"  - js/mock-data.js (待创建)")
print(f"  - js/app.js (待创建)")
