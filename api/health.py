# Health Check API - Vercel Serverless

from http.server import BaseHTTPRequestHandler
import json
import os
import sys

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        
        response = {
            'status': 'healthy',
            'service': 'Agent Test Suite',
            'mode': 'serverless',
            'platform': 'vercel',
            'version': '1.0.0',
            'features': [
                'subprocess',
                'mcp',
                'skills',
                'security'
            ],
            'limits': {
                'max_execution_time': '60s',
                'max_memory': '1024MB',
                'max_request_size': '4.5MB'
            }
        }
        
        self.wfile.write(json.dumps(response).encode())
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

handler = Handler
