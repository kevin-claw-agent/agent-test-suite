# MCP API - Vercel Serverless

from http.server import BaseHTTPRequestHandler
import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# MCP 数据
RESOURCES = {
    'user/profile': {
        'uri': 'resource://user/profile',
        'name': 'User Profile',
        'data': {
            'id': 'user_123',
            'name': 'Test User',
            'email': 'test@example.com',
            'preferences': {'theme': 'dark', 'language': 'zh-CN'}
        }
    },
    'system/status': {
        'uri': 'resource://system/status',
        'name': 'System Status',
        'data': {
            'cpu_usage': '45%',
            'memory_usage': '60%',
            'disk_usage': '30%',
            'uptime': 'Serverless',
            'requests_today': 1234
        }
    }
}

TOOLS = {
    'file_read': {
        'name': 'file_read',
        'description': 'Read file contents',
        'parameters': {
            'path': {'type': 'string', 'required': True},
            'encoding': {'type': 'string', 'default': 'utf-8'}
        }
    },
    'file_write': {
        'name': 'file_write',
        'description': 'Write content to file',
        'parameters': {
            'path': {'type': 'string', 'required': True},
            'content': {'type': 'string', 'required': True}
        }
    },
    'execute_command': {
        'name': 'execute_command',
        'description': 'Execute system command',
        'parameters': {
            'command': {'type': 'string', 'required': True},
            'timeout': {'type': 'integer', 'default': 30}
        }
    },
    'search_web': {
        'name': 'search_web',
        'description': 'Search web (mock)',
        'parameters': {
            'query': {'type': 'string', 'required': True},
            'max_results': {'type': 'integer', 'default': 5}
        }
    }
}

class Handler(BaseHTTPRequestHandler):
    def _set_headers(self, status=200):
        self.send_response(status)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def do_OPTIONS(self):
        self._set_headers()
    
    def do_GET(self):
        path = self.path.split('?')[0].replace('/api/mcp/', '')
        
        if path == 'resources':
            self._set_headers()
            self.wfile.write(json.dumps({
                'resources': [{'uri': r['uri'], 'name': r['name']} for r in RESOURCES.values()]
            }).encode())
        
        elif path.startswith('resource/'):
            resource_id = path.replace('resource/', '')
            resource = RESOURCES.get(resource_id)
            if resource:
                self._set_headers()
                self.wfile.write(json.dumps({
                    'uri': resource['uri'],
                    'data': resource['data']
                }).encode())
            else:
                self._set_headers(404)
                self.wfile.write(json.dumps({'error': 'Resource not found'}).encode())
        
        elif path == 'tools':
            self._set_headers()
            self.wfile.write(json.dumps({
                'tools': list(TOOLS.values())
            }).encode())
        
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({'error': 'Invalid path'}).encode())
    
    def do_POST(self):
        path = self.path.split('?')[0].replace('/api/mcp/', '')
        
        if path == 'tool/call':
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length == 0:
                self._set_headers(400)
                self.wfile.write(json.dumps({'error': 'No data'}).encode())
                return
            
            data = json.loads(self.rfile.read(content_length))
            tool_name = data.get('tool_name')
            parameters = data.get('parameters', {})
            
            result = self._call_tool(tool_name, parameters)
            
            self._set_headers()
            self.wfile.write(json.dumps(result).encode())
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({'error': 'Invalid path'}).encode())
    
    def _call_tool(self, tool_name, parameters):
        tool = TOOLS.get(tool_name)
        if not tool:
            return {'error': f'Tool "{tool_name}" not found'}
        
        # 验证必需参数
        for param_name, param_info in tool['parameters'].items():
            if param_info.get('required') and param_name not in parameters:
                return {'error': f'Missing required parameter: {param_name}'}
        
        # 模拟工具执行
        if tool_name == 'file_read':
            return {
                'content': f'Mock content of {parameters.get("path", "unknown")}:\nLine 1\nLine 2\nLine 3',
                'size': 42
            }
        elif tool_name == 'file_write':
            return {
                'success': True,
                'bytes_written': len(parameters.get('content', ''))
            }
        elif tool_name == 'execute_command':
            return {
                'stdout': f'Mock output for: {parameters.get("command")}',
                'stderr': '',
                'returncode': 0
            }
        elif tool_name == 'search_web':
            query = parameters.get('query', '')
            return {
                'results': [
                    {'title': f'Result 1 for "{query}"', 'url': 'https://example.com/1'},
                    {'title': f'Result 2 for "{query}"', 'url': 'https://example.com/2'}
                ]
            }
        
        return {'error': 'Tool not implemented'}

handler = Handler
