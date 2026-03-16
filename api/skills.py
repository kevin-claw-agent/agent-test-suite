# Skills API - Vercel Serverless

from http.server import BaseHTTPRequestHandler
import json
import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

SKILLS = {
    'weather': {
        'name': 'weather',
        'description': 'Get weather information',
        'parameters': {
            'location': {'type': 'string', 'required': True},
            'days': {'type': 'integer', 'default': 1}
        }
    },
    'translate': {
        'name': 'translate',
        'description': 'Translate text',
        'parameters': {
            'text': {'type': 'string', 'required': True},
            'target_lang': {'type': 'string', 'default': 'en'}
        }
    },
    'code_analysis': {
        'name': 'code_analysis',
        'description': 'Analyze code quality',
        'parameters': {
            'code': {'type': 'string', 'required': True},
            'language': {'type': 'string', 'required': True}
        }
    },
    'data_visualization': {
        'name': 'data_visualization',
        'description': 'Create data visualization',
        'parameters': {
            'data': {'type': 'object', 'required': True},
            'chart_type': {'type': 'string', 'default': 'bar'}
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
        path = self.path.split('?')[0].replace('/api/skills/', '')
        
        if path == '' or path == '/':
            self._set_headers()
            self.wfile.write(json.dumps({
                'skills': list(SKILLS.values())
            }).encode())
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({'error': 'Not found'}).encode())
    
    def do_POST(self):
        path = self.path.split('?')[0].replace('/api/skills/', '')
        
        if path == 'execute':
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length == 0:
                self._set_headers(400)
                self.wfile.write(json.dumps({'error': 'No data'}).encode())
                return
            
            data = json.loads(self.rfile.read(content_length))
            skill_name = data.get('skill_name')
            parameters = data.get('parameters', {})
            
            result = self._execute_skill(skill_name, parameters)
            
            self._set_headers()
            self.wfile.write(json.dumps(result).encode())
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({'error': 'Invalid path'}).encode())
    
    def _execute_skill(self, skill_name, parameters):
        skill = SKILLS.get(skill_name)
        if not skill:
            return {'error': f'Skill "{skill_name}" not found'}
        
        # 验证参数
        for param_name, param_info in skill['parameters'].items():
            if param_info.get('required') and param_name not in parameters:
                return {'error': f'Missing required parameter: {param_name}'}
        
        start_time = time.time()
        
        # 模拟执行
        if skill_name == 'weather':
            result = {
                'skill_name': skill_name,
                'parameters': parameters,
                'result': {
                    'location': parameters.get('location', 'Unknown'),
                    'forecast': [
                        {'day': 'Today', 'temp': '25°C', 'condition': 'Sunny'},
                        {'day': 'Tomorrow', 'temp': '23°C', 'condition': 'Cloudy'}
                    ]
                },
                'execution_time': time.time() - start_time,
                'success': True
            }
        elif skill_name == 'translate':
            text = parameters.get('text', '')
            target = parameters.get('target_lang', 'en')
            result = {
                'skill_name': skill_name,
                'parameters': parameters,
                'result': {
                    'original': text,
                    'translated': f'[Translated to {target}]: {text}',
                    'confidence': 0.95
                },
                'execution_time': time.time() - start_time,
                'success': True
            }
        elif skill_name == 'code_analysis':
            result = {
                'skill_name': skill_name,
                'parameters': parameters,
                'result': {
                    'issues': [
                        {'line': 5, 'severity': 'warning', 'message': 'Unused variable'},
                        {'line': 12, 'severity': 'error', 'message': 'Missing semicolon'}
                    ],
                    'score': 85,
                    'suggestions': ['Optimize loop performance', 'Add type hints']
                },
                'execution_time': time.time() - start_time,
                'success': True
            }
        elif skill_name == 'data_visualization':
            result = {
                'skill_name': skill_name,
                'parameters': parameters,
                'result': {
                    'chart_url': f'/mock/chart_{parameters.get("chart_type", "bar")}.png',
                    'data_points': len(parameters.get('data', {})),
                    'generated_at': time.strftime('%Y-%m-%dT%H:%M:%SZ')
                },
                'execution_time': time.time() - start_time,
                'success': True
            }
        else:
            result = {'error': 'Skill execution not implemented'}
        
        return result

handler = Handler
