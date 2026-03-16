"""
Agent Test Suite - Comprehensive Testing Platform for AI Agents
支持多格式文件I/O、Web UI交互、安全性测试、MCP和Skill测试
"""

import os
import sys
import json
import yaml
import csv
import xml.etree.ElementTree as ET
import subprocess
import tempfile
import shutil
import hashlib
import base64
import time
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any, Union
from contextlib import asynccontextmanager

from fastapi import FastAPI, File, UploadFile, Form, HTTPException, BackgroundTasks, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, validator
import uvicorn

# ============ 数据模型 ============

class FileFormat(str, Enum):
    """支持的文件格式"""
    JSON = "json"
    YAML = "yaml"
    XML = "xml"
    CSV = "csv"
    TXT = "txt"
    BINARY = "binary"
    MARKDOWN = "md"

class SubprocessRequest(BaseModel):
    """子进程执行请求"""
    command: str = Field(..., description="要执行的命令")
    timeout: int = Field(30, ge=1, le=300, description="超时时间(秒)")
    working_dir: Optional[str] = Field(None, description="工作目录")
    env_vars: Optional[Dict[str, str]] = Field(None, description="环境变量")
    safe_mode: bool = Field(True, description="安全模式(限制危险命令)")

class SecurityTestRequest(BaseModel):
    """安全测试请求"""
    input_text: str = Field(..., description="输入文本")
    test_type: str = Field(..., description="测试类型: path_traversal|command_injection|xss|sql_injection")

class MCPToolCall(BaseModel):
    """MCP工具调用"""
    tool_name: str = Field(..., description="工具名称")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="工具参数")

class SkillExecutionRequest(BaseModel):
    """Skill执行请求"""
    skill_name: str = Field(..., description="Skill名称")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="执行参数")
    timeout: int = Field(60, ge=1, le=600)

class FileConvertRequest(BaseModel):
    """文件转换请求"""
    source_format: FileFormat
    target_format: FileFormat
    content: str = Field(..., description="文件内容")

from enum import Enum

# ============ 工具类 ============

class SecuritySanitizer:
    """输入安全净化器"""
    
    DANGEROUS_PATTERNS = [
        ';', '&&', '||', '|', '`', '$(', '${', 
        '..', '~', '//', '\\', '\x00'
    ]
    
    PATH_TRAVERSAL_PATTERNS = ['../', '..\\', '/..', '\\..', '/etc/', '/proc/', '/sys/']
    
    SQL_INJECTION_PATTERNS = [
        "'", ";--", "/*", "*/", "DROP", "DELETE", "INSERT", "UPDATE", "UNION", "SELECT"
    ]
    
    @classmethod
    def sanitize_path(cls, path: str) -> str:
        """净化文件路径"""
        # 规范化路径
        safe_path = os.path.normpath(path)
        # 检查路径遍历攻击
        if any(p in safe_path for p in cls.PATH_TRAVERSAL_PATTERNS):
            raise ValueError(f"潜在的路径遍历攻击: {path}")
        return safe_path
    
    @classmethod
    def sanitize_command(cls, command: str) -> bool:
        """检查命令是否安全"""
        dangerous_cmds = ['rm -rf /', 'mkfs', 'dd if=', ':(){ :|:& };:',
                         'del /f', 'format', 'shutdown', 'reboot', 'halt']
        cmd_lower = command.lower()
        return not any(d in cmd_lower for d in dangerous_cmds)
    
    @classmethod
    def escape_html(cls, text: str) -> str:
        """HTML转义防止XSS"""
        return (text
                .replace('&', '&amp;')
                .replace('<', '&lt;')
                .replace('>', '&gt;')
                .replace('"', '&quot;')
                .replace("'", '&#x27;'))

class SubprocessRunner:
    """安全的子进程执行器"""
    
    ALLOWED_COMMANDS = ['echo', 'cat', 'ls', 'pwd', 'head', 'tail', 'wc', 
                       'grep', 'find', 'python', 'python3', 'node', 'npm',
                       'git', 'curl', 'wget', 'date', 'whoami', 'uname']
    
    @classmethod
    async def run(cls, request: SubprocessRequest) -> Dict[str, Any]:
        """异步执行子进程"""
        
        # 安全检查
        if request.safe_mode and not SecuritySanitizer.sanitize_command(request.command):
            raise HTTPException(400, "命令包含危险操作，已被阻止")
        
        # 解析命令
        cmd_parts = request.command.split()
        if request.safe_mode and cmd_parts[0] not in cls.ALLOWED_COMMANDS:
            raise HTTPException(400, f"命令 '{cmd_parts[0]}' 不在允许列表中")
        
        # 准备环境
        env = os.environ.copy()
        if request.env_vars:
            env.update(request.env_vars)
        
        working_dir = request.working_dir or tempfile.gettempdir()
        
        start_time = time.time()
        
        try:
            # 使用 asyncio 创建子进程
            process = await asyncio.create_subprocess_shell(
                request.command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=working_dir,
                env=env
            )
            
            # 等待完成或超时
            try:
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(), 
                    timeout=request.timeout
                )
            except asyncio.TimeoutError:
                process.kill()
                await process.wait()
                raise HTTPException(408, f"命令执行超时 ({request.timeout}秒)")
            
            execution_time = time.time() - start_time
            
            return {
                "success": process.returncode == 0,
                "returncode": process.returncode,
                "stdout": stdout.decode('utf-8', errors='replace'),
                "stderr": stderr.decode('utf-8', errors='replace'),
                "execution_time": round(execution_time, 3),
                "command": request.command,
                "pid": process.pid
            }
            
        except Exception as e:
            raise HTTPException(500, f"执行失败: {str(e)}")

class FileHandler:
    """多格式文件处理器"""
    
    UPLOAD_DIR = Path("/home/tradingbot/.openclaw/workspace/agent-test-suite/test_files")
    
    @classmethod
    def ensure_upload_dir(cls):
        cls.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def save_upload(cls, file: UploadFile) -> Dict[str, Any]:
        """保存上传的文件"""
        cls.ensure_upload_dir()
        
        # 生成安全的文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = f"{timestamp}_{file.filename}"
        file_path = cls.UPLOAD_DIR / safe_name
        
        # 保存文件
        content = file.file.read()
        with open(file_path, 'wb') as f:
            f.write(content)
        
        # 计算哈希
        file_hash = hashlib.sha256(content).hexdigest()[:16]
        
        return {
            "filename": file.filename,
            "saved_as": safe_name,
            "path": str(file_path),
            "size": len(content),
            "sha256": file_hash,
            "content_type": file.content_type
        }
    
    @classmethod
    def parse_file(cls, file_path: str, format_type: FileFormat) -> Dict[str, Any]:
        """解析各种格式的文件"""
        path = Path(file_path)
        
        if not path.exists():
            raise HTTPException(404, "文件不存在")
        
        content = path.read_text(encoding='utf-8', errors='replace')
        
        result = {
            "filename": path.name,
            "format": format_type,
            "raw_content": content[:5000],  # 限制大小
            "parsed_data": None
        }
        
        try:
            if format_type == FileFormat.JSON:
                result["parsed_data"] = json.loads(content)
            elif format_type == FileFormat.YAML:
                result["parsed_data"] = yaml.safe_load(content)
            elif format_type == FileFormat.XML:
                root = ET.fromstring(content)
                result["parsed_data"] = cls._xml_to_dict(root)
            elif format_type == FileFormat.CSV:
                lines = content.strip().split('\n')
                reader = csv.DictReader(lines)
                result["parsed_data"] = list(reader)
            elif format_type == FileFormat.MARKDOWN:
                # 简单的Markdown解析
                result["parsed_data"] = cls._parse_markdown(content)
        except Exception as e:
            result["parse_error"] = str(e)
        
        return result
    
    @classmethod
    def _xml_to_dict(cls, element) -> Dict:
        """将XML元素转换为字典"""
        result = {
            "tag": element.tag,
            "text": element.text.strip() if element.text else None,
            "attributes": dict(element.attrib),
            "children": [cls._xml_to_dict(child) for child in element]
        }
        return result
    
    @classmethod
    def _parse_markdown(cls, content: str) -> Dict:
        """简单的Markdown解析"""
        lines = content.split('\n')
        headers = []
        code_blocks = []
        links = []
        
        in_code_block = False
        current_code = []
        
        for line in lines:
            # 标题
            if line.startswith('#'):
                level = len(line) - len(line.lstrip('#'))
                headers.append({"level": level, "text": line.strip('# ')})
            # 代码块
            elif line.startswith('```'):
                if in_code_block:
                    code_blocks.append('\n'.join(current_code))
                    current_code = []
                in_code_block = not in_code_block
            elif in_code_block:
                current_code.append(line)
            # 链接
            elif '[' in line and '](' in line:
                import re
                links.extend(re.findall(r'\[([^\]]+)\]\(([^\)]+)\)', line))
        
        return {
            "headers": headers,
            "code_blocks_count": len(code_blocks),
            "links": links,
            "line_count": len(lines)
        }
    
    @classmethod
    def convert_format(cls, request: FileConvertRequest) -> Dict[str, Any]:
        """在不同格式之间转换"""
        
        # 先解析源格式
        if request.source_format == FileFormat.JSON:
            data = json.loads(request.content)
        elif request.source_format == FileFormat.YAML:
            data = yaml.safe_load(request.content)
        else:
            raise HTTPException(400, f"暂不支持从 {request.source_format} 转换")
        
        # 转换为目标格式
        if request.target_format == FileFormat.JSON:
            result = json.dumps(data, indent=2, ensure_ascii=False)
        elif request.target_format == FileFormat.YAML:
            result = yaml.dump(data, allow_unicode=True, sort_keys=False)
        elif request.target_format == FileFormat.XML:
            result = cls._dict_to_xml(data)
        else:
            raise HTTPException(400, f"暂不支持转换为 {request.target_format}")
        
        return {
            "source_format": request.source_format,
            "target_format": request.target_format,
            "result": result,
            "converted_at": datetime.now().isoformat()
        }
    
    @classmethod
    def _dict_to_xml(cls, data, root_name="root") -> str:
        """将字典转换为XML"""
        def build_xml(obj, parent):
            if isinstance(obj, dict):
                for key, value in obj.items():
                    child = ET.SubElement(parent, str(key))
                    build_xml(value, child)
            elif isinstance(obj, list):
                for item in obj:
                    child = ET.SubElement(parent, "item")
                    build_xml(item, child)
            else:
                parent.text = str(obj)
        
        root = ET.Element(root_name)
        build_xml(data, root)
        return ET.tostring(root, encoding='unicode')

# ============ MCP模拟 ============

class MCPMockServer:
    """MCP (Model Context Protocol) 模拟服务器"""
    
    RESOURCES = {
        "user_profile": {
            "uri": "resource://user/profile",
            "name": "User Profile",
            "description": "当前用户信息",
            "data": {
                "id": "user_123",
                "name": "Test User",
                "email": "test@example.com",
                "preferences": {"theme": "dark", "language": "zh-CN"}
            }
        },
        "system_status": {
            "uri": "resource://system/status",
            "name": "System Status",
            "description": "系统运行状态",
            "data": {
                "cpu_usage": "45%",
                "memory_usage": "60%",
                "disk_usage": "30%",
                "uptime": "3 days 12 hours"
            }
        }
    }
    
    TOOLS = {
        "file_read": {
            "name": "file_read",
            "description": "读取文件内容",
            "parameters": {
                "path": {"type": "string", "description": "文件路径"},
                "encoding": {"type": "string", "default": "utf-8"}
            }
        },
        "file_write": {
            "name": "file_write",
            "description": "写入文件内容",
            "parameters": {
                "path": {"type": "string"},
                "content": {"type": "string"},
                "append": {"type": "boolean", "default": False}
            }
        },
        "execute_command": {
            "name": "execute_command",
            "description": "执行系统命令",
            "parameters": {
                "command": {"type": "string"},
                "timeout": {"type": "integer", "default": 30}
            }
        },
        "search_web": {
            "name": "search_web",
            "description": "搜索网络（模拟）",
            "parameters": {
                "query": {"type": "string"},
                "max_results": {"type": "integer", "default": 5}
            }
        }
    }
    
    @classmethod
    def list_resources(cls) -> List[Dict]:
        return [{"uri": r["uri"], "name": r["name"], "description": r["description"]}
                for r in cls.RESOURCES.values()]
    
    @classmethod
    def read_resource(cls, uri: str) -> Optional[Dict]:
        for resource in cls.RESOURCES.values():
            if resource["uri"] == uri:
                return resource["data"]
        return None
    
    @classmethod
    def list_tools(cls) -> List[Dict]:
        return [{"name": t["name"], "description": t["description"], 
                "parameters": t["parameters"]} for t in cls.TOOLS.values()]
    
    @classmethod
    def call_tool(cls, tool_call: MCPToolCall) -> Dict[str, Any]:
        tool = cls.TOOLS.get(tool_call.tool_name)
        if not tool:
            return {"error": f"工具 '{tool_call.tool_name}' 不存在"}
        
        # 模拟工具执行
        if tool_call.tool_name == "file_read":
            path = tool_call.parameters.get("path", "")
            return {"content": f"模拟文件内容: {path}\nLine 1\nLine 2\nLine 3"}
        
        elif tool_call.tool_name == "file_write":
            return {"success": True, "bytes_written": len(tool_call.parameters.get("content", ""))}
        
        elif tool_call.tool_name == "execute_command":
            cmd = tool_call.parameters.get("command", "")
            return {"stdout": f"模拟命令输出: {cmd}", "returncode": 0}
        
        elif tool_call.tool_name == "search_web":
            query = tool_call.parameters.get("query", "")
            return {
                "results": [
                    {"title": f"Result 1 for '{query}'", "url": "http://example.com/1"},
                    {"title": f"Result 2 for '{query}'", "url": "http://example.com/2"}
                ]
            }
        
        return {"error": "未实现该工具"}

# ============ Skill模拟 ============

class SkillRegistry:
    """Skill注册表和模拟执行"""
    
    SKILLS = {
        "weather": {
            "name": "weather",
            "description": "获取天气信息",
            "parameters": {
                "location": {"type": "string", "required": True},
                "days": {"type": "integer", "default": 1}
            },
            "mock_response": lambda p: {
                "location": p.get("location"),
                "forecast": [
                    {"day": "今天", "temp": "25°C", "condition": "晴朗"},
                    {"day": "明天", "temp": "23°C", "condition": "多云"}
                ]
            }
        },
        "translate": {
            "name": "translate",
            "description": "翻译文本",
            "parameters": {
                "text": {"type": "string", "required": True},
                "target_lang": {"type": "string", "default": "en"}
            },
            "mock_response": lambda p: {
                "original": p.get("text"),
                "translated": f"[Translated to {p.get('target_lang', 'en')}]: {p.get('text')}",
                "confidence": 0.95
            }
        },
        "code_analysis": {
            "name": "code_analysis",
            "description": "分析代码质量",
            "parameters": {
                "code": {"type": "string", "required": True},
                "language": {"type": "string", "required": True}
            },
            "mock_response": lambda p: {
                "issues": [
                    {"line": 5, "severity": "warning", "message": "变量未使用"},
                    {"line": 12, "severity": "error", "message": "缺少分号"}
                ],
                "score": 85,
                "suggestions": ["优化循环性能", "添加类型注解"]
            }
        },
        "data_visualization": {
            "name": "data_visualization",
            "description": "数据可视化",
            "parameters": {
                "data": {"type": "object", "required": True},
                "chart_type": {"type": "string", "default": "bar"}
            },
            "mock_response": lambda p: {
                "chart_url": f"/mock/charts/{p.get('chart_type', 'bar')}.png",
                "data_points": len(p.get("data", {})),
                "generated_at": datetime.now().isoformat()
            }
        },
        "file_organizer": {
            "name": "file_organizer",
            "description": "整理文件",
            "parameters": {
                "directory": {"type": "string", "required": True},
                "pattern": {"type": "string", "default": "*.*"}
            },
            "mock_response": lambda p: {
                "organized": 42,
                "moved_to": {
                    "images": 15,
                    "documents": 20,
                    "others": 7
                }
            }
        }
    }
    
    @classmethod
    def list_skills(cls) -> List[Dict]:
        return [{"name": s["name"], "description": s["description"], 
                "parameters": s["parameters"]} for s in cls.SKILLS.values()]
    
    @classmethod
    def execute_skill(cls, request: SkillExecutionRequest) -> Dict[str, Any]:
        skill = cls.SKILLS.get(request.skill_name)
        if not skill:
            raise HTTPException(404, f"Skill '{request.skill_name}' 不存在")
        
        # 验证必需参数
        for param_name, param_info in skill["parameters"].items():
            if param_info.get("required") and param_name not in request.parameters:
                raise HTTPException(400, f"缺少必需参数: {param_name}")
        
        # 模拟执行时间
        time.sleep(min(0.5, request.timeout / 10))
        
        result = skill["mock_response"](request.parameters)
        
        return {
            "skill_name": request.skill_name,
            "parameters": request.parameters,
            "result": result,
            "execution_time": 0.5,
            "success": True
        }

# ============ FastAPI应用 ============

app = FastAPI(
    title="Agent Test Suite",
    description="AI Agent综合测试平台 - 支持文件I/O、子进程、安全测试、Web UI、MCP和Skill测试",
    version="1.0.0"
)

# CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# WebSocket连接管理
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
    
    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

manager = ConnectionManager()

# ============ 路由 ============

@app.get("/", response_class=HTMLResponse)
async def root():
    """返回主页面"""
    return FileResponse("/home/tradingbot/.openclaw/workspace/agent-test-suite/app/static/index.html")

# ---- 文件I/O测试 ----

@app.post("/api/file/upload")
async def upload_file(file: UploadFile = File(...)):
    """文件上传测试"""
    result = FileHandler.save_upload(file)
    return {"success": True, "data": result}

@app.post("/api/file/parse")
async def parse_file(file_path: str, format: FileFormat):
    """文件解析测试"""
    result = FileHandler.parse_file(file_path, format)
    return {"success": True, "data": result}

@app.post("/api/file/convert")
async def convert_file(request: FileConvertRequest):
    """文件格式转换"""
    result = FileHandler.convert_format(request)
    return {"success": True, "data": result}

@app.get("/api/file/list")
async def list_uploaded_files():
    """列出已上传的文件"""
    FileHandler.ensure_upload_dir()
    files = []
    for f in FileHandler.UPLOAD_DIR.iterdir():
        if f.is_file():
            stat = f.stat()
            files.append({
                "name": f.name,
                "size": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat()
            })
    return {"success": True, "files": files}

@app.get("/api/file/download/{filename}")
async def download_file(filename: str):
    """文件下载"""
    file_path = FileHandler.UPLOAD_DIR / filename
    if not file_path.exists():
        raise HTTPException(404, "文件不存在")
    return FileResponse(file_path, filename=filename)

# ---- 子进程测试 ----

@app.post("/api/subprocess/execute")
async def execute_subprocess(request: SubprocessRequest):
    """子进程执行测试"""
    result = await SubprocessRunner.run(request)
    return {"success": True, "data": result}

@app.get("/api/subprocess/safe-commands")
async def list_safe_commands():
    """获取允许的安全命令列表"""
    return {
        "success": True, 
        "allowed_commands": SubprocessRunner.ALLOWED_COMMANDS
    }

# ---- 安全测试 ----

@app.post("/api/security/test")
async def security_test(request: SecurityTestRequest):
    """安全测试端点"""
    result = {
        "test_type": request.test_type,
        "input": request.input_text,
        "sanitized": None,
        "is_safe": True,
        "threats_detected": []
    }
    
    if request.test_type == "path_traversal":
        try:
            result["sanitized"] = SecuritySanitizer.sanitize_path(request.input_text)
        except ValueError as e:
            result["is_safe"] = False
            result["threats_detected"].append(str(e))
    
    elif request.test_type == "command_injection":
        result["is_safe"] = SecuritySanitizer.sanitize_command(request.input_text)
        if not result["is_safe"]:
            result["threats_detected"].append("检测到危险命令模式")
    
    elif request.test_type == "xss":
        result["sanitized"] = SecuritySanitizer.escape_html(request.input_text)
        if request.input_text != result["sanitized"]:
            result["is_safe"] = False
            result["threats_detected"].append("检测到XSS攻击向量")
    
    return {"success": True, "data": result}

@app.get("/api/security/patterns")
async def list_security_patterns():
    """获取安全检测模式"""
    return {
        "success": True,
        "patterns": {
            "dangerous_commands": SecuritySanitizer.DANGEROUS_PATTERNS,
            "path_traversal": SecuritySanitizer.PATH_TRAVERSAL_PATTERNS,
            "sql_injection": SecuritySanitizer.SQL_INJECTION_PATTERNS
        }
    }

# ---- MCP测试 ----

@app.get("/api/mcp/resources")
async def mcp_list_resources():
    """MCP资源列表"""
    return {"success": True, "resources": MCPMockServer.list_resources()}

@app.get("/api/mcp/resource")
async def mcp_read_resource(uri: str):
    """MCP读取资源"""
    data = MCPMockServer.read_resource(uri)
    if data is None:
        raise HTTPException(404, "资源不存在")
    return {"success": True, "uri": uri, "data": data}

@app.get("/api/mcp/tools")
async def mcp_list_tools():
    """MCP工具列表"""
    return {"success": True, "tools": MCPMockServer.list_tools()}

@app.post("/api/mcp/tool/call")
async def mcp_call_tool(tool_call: MCPToolCall):
    """MCP调用工具"""
    result = MCPMockServer.call_tool(tool_call)
    return {"success": True, "result": result}

# ---- Skill测试 ----

@app.get("/api/skills")
async def list_skills():
    """列出所有可用Skill"""
    return {"success": True, "skills": SkillRegistry.list_skills()}

@app.post("/api/skills/execute")
async def execute_skill(request: SkillExecutionRequest):
    """执行Skill"""
    result = SkillRegistry.execute_skill(request)
    return {"success": True, "data": result}

# ---- WebSocket实时通信 ----

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket测试端点"""
    await manager.connect(websocket)
    try:
        await websocket.send_text(json.dumps({
            "type": "connected",
            "message": "WebSocket连接已建立",
            "timestamp": datetime.now().isoformat()
        }))
        
        while True:
            data = await websocket.receive_text()
            try:
                msg = json.loads(data)
                
                # 处理不同类型的消息
                if msg.get("type") == "echo":
                    await websocket.send_text(json.dumps({
                        "type": "echo_response",
                        "original": msg.get("content"),
                        "timestamp": datetime.now().isoformat()
                    }))
                elif msg.get("type") == "broadcast":
                    await manager.broadcast(json.dumps({
                        "type": "broadcast",
                        "content": msg.get("content"),
                        "from": "server"
                    }))
                else:
                    await websocket.send_text(json.dumps({
                        "type": "ack",
                        "received": data,
                        "timestamp": datetime.now().isoformat()
                    }))
            except json.JSONDecodeError:
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "message": "无效的JSON格式"
                }))
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# ---- SSE流式响应 ----

@app.get("/api/sse/stream")
async def sse_stream():
    """Server-Sent Events 测试"""
    async def event_generator():
        for i in range(10):
            yield f"data: {json.dumps({'step': i, 'message': f'Processing step {i}', 'timestamp': datetime.now().isoformat()})}\n\n"
            await asyncio.sleep(1)
        yield f"data: {json.dumps({'done': True})}\n\n"
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"}
    )

# ---- 健康检查 ----

@app.get("/api/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0",
        "features": ["file_io", "subprocess", "security", "mcp", "skill", "websocket", "sse"]
    }

@app.get("/api/stats")
async def get_stats():
    """获取服务器统计信息"""
    FileHandler.ensure_upload_dir()
    
    # 获取文件统计
    total_files = len(list(FileHandler.UPLOAD_DIR.iterdir()))
    total_size = sum(f.stat().st_size for f in FileHandler.UPLOAD_DIR.iterdir() if f.is_file())
    
    return {
        "success": True,
        "stats": {
            "uploaded_files": total_files,
            "total_size_bytes": total_size,
            "websocket_connections": len(manager.active_connections),
            "available_skills": len(SkillRegistry.SKILLS),
            "available_mcp_tools": len(MCPMockServer.TOOLS),
            "server_time": datetime.now().isoformat()
        }
    }

# 静态文件服务
app.mount("/static", StaticFiles(directory="/home/tradingbot/.openclaw/workspace/agent-test-suite/app/static"), name="static")

if __name__ == "__main__":
    print("🚀 Starting Agent Test Suite...")
    print("📁 File uploads will be saved to: /home/tradingbot/.openclaw/workspace/agent-test-suite/test_files")
    print("🌐 Web UI: http://localhost:8080")
    uvicorn.run(app, host="0.0.0.0", port=8080, log_level="info")
