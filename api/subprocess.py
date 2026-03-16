# Vercel Serverless API 适配

from http.server import BaseHTTPRequestHandler
import json
import subprocess
import os
import sys

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class Handler(BaseHTTPRequestHandler):
    def _set_headers(self, status=200, content_type='application/json'):
        self.send_response(status)
        self.send_header('Content-type', content_type)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def do_OPTIONS(self):
        self._set_headers()
    
    def do_GET(self):
        self._set_headers(200)
        self.wfile.write(json.dumps({
            'status': 'ok',
            'service': 'Agent Test Suite API',
            'mode': 'serverless'
        }).encode())
    
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        if content_length == 0:
            self._set_headers(400)
            self.wfile.write(json.dumps({'error': 'No data provided'}).encode())
            return
        
        post_data = self.rfile.read(content_length)
        
        try:
            data = json.loads(post_data)
        except json.JSONDecodeError:
            self._set_headers(400)
            self.wfile.write(json.dumps({'error': 'Invalid JSON'}).encode())
            return
        
        # 安全命令白名单
        allowed = os.getenv('ALLOWED_COMMANDS', 'echo,cat,ls,pwd').split(',')
        
        cmd = data.get('command', '')
        timeout = min(data.get('timeout', 30), 60)  # 最大60秒
        
        # 安全检查
        cmd_base = cmd.split()[0] if cmd else ''
        if cmd_base not in allowed:
            self._set_headers(403)
            self.wfile.write(json.dumps({
                'error': f'Command "{cmd_base}" not allowed',
                'allowed': allowed
            }).encode())
            return
        
        # 危险模式检查
        dangerous = ['rm -rf /', 'mkfs', 'dd if=/dev/zero', ':(){ :|:& };:']
        if any(d in cmd.lower() for d in dangerous):
            self._set_headers(403)
            self.wfile.write(json.dumps({
                'error': 'Dangerous command detected'
            }).encode())
            return
        
        try:
            result = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            response = {
                'success': result.returncode == 0,
                'stdout': result.stdout,
                'stderr': result.stderr,
                'returncode': result.returncode,
                'command': cmd,
                'mode': 'serverless'
            }
            
            self._set_headers(200)
            self.wfile.write(json.dumps(response).encode())
            
        except subprocess.TimeoutExpired:
            self._set_headers(408)
            self.wfile.write(json.dumps({
                'error': f'Command timed out after {timeout}s'
            }).encode())
        except Exception as e:
            self._set_headers(500)
            self.wfile.write(json.dumps({
                'error': str(e)
            }).encode())

# Vercel handler
handler = Handler
