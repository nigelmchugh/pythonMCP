"""Simple index endpoint to verify deployment"""
from http.server import BaseHTTPRequestHandler


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()

        response = {
            "message": "Plaid MCP Server is running!",
            "endpoints": {
                "info": "/api/mcp (GET)",
                "execute": "/api/mcp (POST)"
            }
        }

        self.wfile.write(str(response).encode())
        return
