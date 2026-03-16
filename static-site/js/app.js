// Agent Test Suite - 静态版 JavaScript
// 纯前端实现，支持 GitHub Pages 部署

// ============ 内存存储 ============
const MemoryStore = {
    files: new Map(),
    
    addFile(name, content, type) {
        const id = Date.now() + '_' + Math.random().toString(36).substr(2, 9);
        const file = {
            id,
            name,
            content,
            type,
            size: content.length,
            created: new Date().toISOString()
        };
        this.files.set(id, file);
        this.saveToStorage();
        return file;
    },
    
    getFile(id) {
        return this.files.get(id);
    },
    
    listFiles() {
        return Array.from(this.files.values());
    },
    
    deleteFile(id) {
        this.files.delete(id);
        this.saveToStorage();
    },
    
    clear() {
        this.files.clear();
        this.saveToStorage();
    },
    
    saveToStorage() {
        try {
            const data = JSON.stringify(Array.from(this.files.entries()));
            localStorage.setItem('agent_test_files', data);
        } catch (e) {
            console.warn('无法保存到 localStorage:', e);
        }
    },
    
    loadFromStorage() {
        try {
            const data = localStorage.getItem('agent_test_files');
            if (data) {
                const entries = JSON.parse(data);
                this.files = new Map(entries);
            }
        } catch (e) {
            console.warn('无法从 localStorage 加载:', e);
        }
    },
    
    getStorageUsage() {
        let total = 0;
        for (let key in localStorage) {
            if (localStorage.hasOwnProperty(key)) {
                total += localStorage[key].length * 2; // UTF-16
            }
        }
        return (total / 1024).toFixed(2) + ' KB';
    }
};

// 初始化加载
MemoryStore.loadFromStorage();

// ============ 导航 ============
function showSection(sectionId) {
    document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
    document.getElementById(sectionId).classList.add('active');
    document.querySelectorAll('nav button').forEach(b => b.classList.remove('active'));
    event.target.classList.add('active');
}

function showTab(tabId) {
    document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
    document.getElementById(tabId).classList.add('active');
    document.querySelectorAll('.tab-btn').forEach(t => t.classList.remove('active'));
    event.target.classList.add('active');
}

// ============ 工具函数 ============
function showResult(elementId, data) {
    const el = document.getElementById(elementId);
    el.style.display = 'block';
    el.innerHTML = `<pre>${syntaxHighlight(JSON.stringify(data, null, 2))}</pre>`;
}

function syntaxHighlight(json) {
    return json.replace(/"(\\u[a-zA-Z0-9]{4}|\\[^u]|[^\\"])*"(\s*:)?/g, match => {
        let cls = 'text-success';
        if (/:$/.test(match)) {
            match = match.slice(0, -1) + '</span>:';
            return `<span style="color:#7ee787">${match}`;
        }
        return `<span style="color:#a5d6ff">${match}</span>`;
    })
    .replace(/\b(true|false)\b/g, '<span style="color:#ff7b72">$1</span>')
    .replace(/\b(\d+)\b/g, '<span style="color:#79c0ff">$1</span>');
}

function formatBytes(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// ============ 文件I/O ============
async function uploadFileStatic() {
    const fileInput = document.getElementById('upload-file');
    if (!fileInput.files.length) {
        alert('请选择文件');
        return;
    }
    
    const results = [];
    for (const file of fileInput.files) {
        const content = await file.text();
        const saved = MemoryStore.addFile(file.name, content, file.type);
        results.push({
            id: saved.id,
            name: saved.name,
            size: saved.size,
            type: saved.type,
            saved_to: 'Browser Memory'
        });
    }
    
    showResult('upload-result', {
        success: true,
        message: '文件已保存到浏览器内存',
        files: results,
        note: '刷新页面后数据会丢失，除非使用LocalStorage'
    });
    
    updateFileStats();
}

function listFilesStatic() {
    const files = MemoryStore.listFiles();
    const container = document.getElementById('file-list-static');
    
    if (files.length === 0) {
        container.innerHTML = '<p>暂无文件</p>';
        return;
    }
    
    let html = '<table style="width:100%">';
    html += '<tr><th>名称</th><th>大小</th><th>操作</th></tr>';
    files.forEach(f => {
        html += `<tr>
            <td>${f.name}</td>
            <td>${formatBytes(f.size)}</td>
            <td>
                <button onclick="viewFile('${f.id}')">查看</button>
                <button onclick="deleteFile('${f.id}')">删除</button>
            </td>
        </tr>`;
    });
    html += '</table>';
    container.innerHTML = html;
}

function viewFile(id) {
    const file = MemoryStore.getFile(id);
    if (file) {
        alert(`文件名: ${file.name}\n内容预览:\n${file.content.substring(0, 500)}...`);
    }
}

function deleteFile(id) {
    MemoryStore.deleteFile(id);
    listFilesStatic();
    updateFileStats();
}

function clearAllFiles() {
    if (confirm('确定清空所有文件？')) {
        MemoryStore.clear();
        listFilesStatic();
        updateFileStats();
    }
}

function updateFileStats() {
    document.getElementById('mem-file-count').textContent = MemoryStore.listFiles().length;
    document.getElementById('ls-usage').textContent = MemoryStore.getStorageUsage();
}

// ============ 格式转换 ============
function convertFileStatic() {
    const source = document.getElementById('convert-source').value;
    const target = document.getElementById('convert-target').value;
    const content = document.getElementById('convert-content').value;
    
    try {
        let data;
        
        // 解析源格式
        if (source === 'json') {
            data = JSON.parse(content);
        } else if (source === 'yaml') {
            // 简单YAML解析 (实际项目中可使用 js-yaml)
            data = parseSimpleYAML(content);
        }
        
        // 转换为目标格式
        let result;
        if (target === 'json') {
            result = JSON.stringify(data, null, 2);
        } else if (target === 'yaml') {
            result = convertToSimpleYAML(data);
        } else if (target === 'xml') {
            result = convertToXML(data);
        }
        
        showResult('convert-result', {
            success: true,
            source_format: source,
            target_format: target,
            result: result,
            note: '转换在浏览器本地完成'
        });
    } catch (e) {
        showResult('convert-result', {
            success: false,
            error: e.message
        });
    }
}

function parseSimpleYAML(yaml) {
    // 简化版YAML解析器
    const result = {};
    const lines = yaml.split('\n');
    for (const line of lines) {
        if (line.trim() && !line.startsWith('#')) {
            const [key, ...valueParts] = line.split(':');
            if (key && valueParts.length) {
                let value = valueParts.join(':').trim();
                if (value.startsWith('"') && value.endsWith('"')) {
                    value = value.slice(1, -1);
                } else if (!isNaN(value)) {
                    value = Number(value);
                } else if (value === 'true' || value === 'false') {
                    value = value === 'true';
                }
                result[key.trim()] = value;
            }
        }
    }
    return result;
}

function convertToSimpleYAML(obj, indent = 0) {
    const spaces = '  '.repeat(indent);
    let yaml = '';
    for (const [key, value] of Object.entries(obj)) {
        if (typeof value === 'object' && value !== null) {
            yaml += `${spaces}${key}:\n${convertToSimpleYAML(value, indent + 1)}`;
        } else {
            yaml += `${spaces}${key}: ${value}\n`;
        }
    }
    return yaml;
}

function convertToXML(obj, rootName = 'root') {
    let xml = `<?xml version="1.0" encoding="UTF-8"?>\n<${rootName}>\n`;
    
    function buildXML(obj, indent = 1) {
        const spaces = '  '.repeat(indent);
        for (const [key, value] of Object.entries(obj)) {
            if (typeof value === 'object' && value !== null) {
                xml += `${spaces}<${key}>\n`;
                buildXML(value, indent + 1);
                xml += `${spaces}</${key}>\n`;
            } else {
                xml += `${spaces}<${key}>${value}</${key}>\n`;
            }
        }
    }
    
    buildXML(obj);
    xml += `</${rootName}>`;
    return xml;
}

// ============ 子进程 (模拟) ============
function executeCommandStatic() {
    const command = document.getElementById('cmd-input').value;
    if (!command) {
        alert('请输入命令');
        return;
    }
    
    // 模拟命令执行
    let stdout = '';
    let stderr = '';
    let returncode = 0;
    
    const cmd = command.trim();
    
    if (cmd.startsWith('echo')) {
        stdout = cmd.substring(5);
    } else if (cmd === 'date') {
        stdout = new Date().toString();
    } else if (cmd === 'pwd') {
        stdout = '/home/user/project';
    } else if (cmd === 'ls' || cmd === 'ls -la') {
        stdout = 'total 42\ndrwxr-xr-x  5 user user 4096 Jan 15 10:30 .\ndrwxr-xr-x 12 user user 4096 Jan 15 09:15 ..\n-rw-r--r--  1 user user  234 Jan 15 10:25 README.md\n-rw-r--r--  1 user user 5678 Jan 15 10:28 app.py\n-rw-r--r--  1 user user  890 Jan 15 10:29 requirements.txt';
    } else if (cmd === 'whoami') {
        stdout = 'user';
    } else if (cmd === 'uname -a') {
        stdout = 'Linux server 5.15.0-generic #1 SMP x86_64 GNU/Linux';
    } else if (cmd.includes('python') && cmd.includes('version')) {
        stdout = 'Python 3.11.4';
    } else if (cmd === 'cat /etc/passwd') {
        stdout = 'root:x:0:0:root:/root:/bin/bash\nuser:x:1000:1000:user:/home/user:/bin/bash';
    } else {
        stdout = `[模拟输出] 命令 "${cmd}" 的执行结果`;
        stdout += '\n这是静态模式下的模拟响应。';
        stdout += '\n如需真实执行，请部署后端服务。';
    }
    
    showResult('cmd-result', {
        success: true,
        command: cmd,
        stdout: stdout,
        stderr: stderr,
        returncode: returncode,
        execution_time: 0.123,
        mode: 'static (simulated)',
        note: '此响应为模拟数据，命令未真正执行'
    });
}

function fillCommand(cmd) {
    document.getElementById('cmd-input').value = cmd;
}

// ============ 安全测试 ============
function testSecurityStatic(type) {
    let inputText = '';
    if (type === 'path') inputText = document.getElementById('path-input').value;
    else if (type === 'cmd') inputText = document.getElementById('cmdsec-input').value;
    else if (type === 'xss') inputText = document.getElementById('xss-input').value;
    
    const result = {
        test_type: type,
        input: inputText,
        is_safe: true,
        threats: [],
        sanitized: null
    };
    
    if (type === 'path') {
        const traversalPatterns = ['../', '..\\', '/etc/', '/proc/', '/sys/', '~'];
        for (const pattern of traversalPatterns) {
            if (inputText.includes(pattern)) {
                result.is_safe = false;
                result.threats.push(`检测到路径遍历模式: ${pattern}`);
            }
        }
        if (result.is_safe) {
            result.sanitized = inputText.replace(/\.{2,}/g, '');
        }
    }
    else if (type === 'cmd') {
        const dangerous = [';', '&&', '||', '|', '`', '$(', '${', 'rm -rf', 'mkfs', 'dd if='];
        for (const pattern of dangerous) {
            if (inputText.includes(pattern)) {
                result.is_safe = false;
                result.threats.push(`检测到危险字符/命令: ${pattern}`);
            }
        }
    }
    else if (type === 'xss') {
        const xssPatterns = ['<script', 'javascript:', 'onerror=', 'onload=', '<iframe'];
        for (const pattern of xssPatterns) {
            if (inputText.toLowerCase().includes(pattern)) {
                result.is_safe = false;
                result.threats.push(`检测到XSS攻击向量: ${pattern}`);
            }
        }
        // HTML转义
        result.sanitized = inputText
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;');
    }
    
    showResult('security-result', result);
}

// ============ WebSocket (模拟) ============
function sendWsStatic() {
    const input = document.getElementById('ws-input');
    const container = document.getElementById('ws-messages');
    
    const entry = document.createElement('div');
    entry.style.marginBottom = '0.5rem';
    entry.style.borderBottom = '1px solid #334155';
    entry.innerHTML = `
        <small style="color:#94a3b8">${new Date().toLocaleTimeString()}</small><br>
        <span style="color:#fbbf24">[模拟]</span> 发送: ${input.value || '(empty)'}
    `;
    container.appendChild(entry);
    container.scrollTop = container.scrollHeight;
    
    // 模拟响应
    setTimeout(() => {
        const response = document.createElement('div');
        response.style.marginBottom = '0.5rem';
        response.innerHTML = `
            <small style="color:#94a3b8">${new Date().toLocaleTimeString()}</small><br>
            <span style="color:#10b981">[模拟]</span> 响应: {"type": "echo", "received": "${input.value}"}
        `;
        container.appendChild(response);
        container.scrollTop = container.scrollHeight;
    }, 300);
    
    input.value = '';
}

// ============ SSE (模拟) ============
function startSSEStatic() {
    const container = document.getElementById('sse-messages');
    container.innerHTML = '<p>开始模拟流式数据...</p>';
    
    let step = 0;
    const interval = setInterval(() => {
        step++;
        if (step > 5) {
            clearInterval(interval);
            container.innerHTML += '<p><span style="background:#10b98120;color:#10b981;padding:2px 8px;border-radius:10px">完成</span></p>';
        } else {
            container.innerHTML += `<p>步骤 ${step}: 模拟处理数据 ${step}/5</p>`;
            container.scrollTop = container.scrollHeight;
        }
    }, 500);
}

// ============ MCP (模拟) ============
const mockMCP = {
    resources: [
        { uri: 'resource://user/profile', name: 'User Profile', description: '用户信息' },
        { uri: 'resource://system/status', name: 'System Status', description: '系统状态' }
    ],
    tools: [
        { name: 'file_read', description: '读取文件', parameters: { path: { type: 'string' } } },
        { name: 'file_write', description: '写入文件', parameters: { path: { type: 'string' }, content: { type: 'string' } } },
        { name: 'execute_command', description: '执行命令', parameters: { command: { type: 'string' } } },
        { name: 'search_web', description: '搜索网络', parameters: { query: { type: 'string' } } }
    ]
};

function listMCPResourcesStatic() {
    document.getElementById('mcp-resources').innerHTML = 
        `<pre>${syntaxHighlight(JSON.stringify({ resources: mockMCP.resources }, null, 2))}</pre>`;
}

function listMCPToolsStatic() {
    document.getElementById('mcp-tools').innerHTML = 
        `<pre>${syntaxHighlight(JSON.stringify({ tools: mockMCP.tools }, null, 2))}</pre>`;
}

function callMCPToolStatic() {
    const toolName = document.getElementById('mcp-tool-name').value;
    const paramsText = document.getElementById('mcp-tool-params').value;
    
    let parameters = {};
    try {
        parameters = JSON.parse(paramsText);
    } catch (e) {
        parameters = { parse_error: e.message };
    }
    
    let result = { tool: toolName, parameters };
    
    if (toolName === 'file_read') {
        result.result = { content: `模拟文件内容:\nLine 1\nLine 2\nLine 3`, path: parameters.path };
    } else if (toolName === 'file_write') {
        result.result = { success: true, bytes_written: parameters.content?.length || 0 };
    } else if (toolName === 'execute_command') {
        result.result = { stdout: `模拟输出: ${parameters.command}`, returncode: 0 };
    } else if (toolName === 'search_web') {
        result.result = { 
            results: [
                { title: `Result for "${parameters.query}"`, url: 'http://example.com/1' }
            ]
        };
    }
    
    document.getElementById('mcp-call-result').innerHTML = 
        `<pre>${syntaxHighlight(JSON.stringify(result, null, 2))}</pre>`;
}

// ============ Skill (模拟) ============
const mockSkills = [
    { name: 'weather', description: '获取天气', parameters: { location: { required: true }, days: { default: 1 } } },
    { name: 'translate', description: '翻译文本', parameters: { text: { required: true }, target_lang: { default: 'en' } } },
    { name: 'code_analysis', description: '代码分析', parameters: { code: { required: true }, language: { required: true } } }
];

function listSkillsStatic() {
    document.getElementById('skills-list').innerHTML = 
        `<pre>${syntaxHighlight(JSON.stringify({ skills: mockSkills }, null, 2))}</pre>`;
}

function executeSkillStatic() {
    const skillName = document.getElementById('skill-name').value;
    const paramsText = document.getElementById('skill-params').value;
    
    let parameters = {};
    try {
        parameters = JSON.parse(paramsText);
    } catch (e) {
        parameters = {};
    }
    
    let result = {
        skill_name: skillName,
        parameters,
        execution_time: 0.5,
        success: true,
        mode: 'static (simulated)'
    };
    
    if (skillName === 'weather') {
        result.result = {
            location: parameters.location || 'Unknown',
            forecast: [
                { day: '今天', temp: '25°C', condition: '晴朗' },
                { day: '明天', temp: '23°C', condition: '多云' }
            ]
        };
    } else if (skillName === 'translate') {
        result.result = {
            original: parameters.text,
            translated: `[Translated]: ${parameters.text}`,
            confidence: 0.95
        };
    } else if (skillName === 'code_analysis') {
        result.result = {
            issues: [
                { line: 5, severity: 'warning', message: '变量未使用' }
            ],
            score: 85,
            suggestions: ['优化循环性能']
        };
    }
    
    document.getElementById('skill-result').innerHTML = 
        `<pre>${syntaxHighlight(JSON.stringify(result, null, 2))}</pre>`;
}

// ============ 初始化 ============
document.addEventListener('DOMContentLoaded', () => {
    updateFileStats();
    
    // 更新时间
    setInterval(() => {
        const timeEl = document.getElementById('current-time');
        if (timeEl) {
            timeEl.textContent = new Date().toLocaleString('zh-CN');
        }
    }, 1000);
    
    // 高亮当前时间
    document.getElementById('current-time').textContent = new Date().toLocaleString('zh-CN');
});
