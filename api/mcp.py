"""Vercel serverless function for MCP server over HTTP"""
from http.server import BaseHTTPRequestHandler
import json
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.plaid_client import PlaidClient


class handler(BaseHTTPRequestHandler):
    """HTTP handler for MCP requests"""

    def do_POST(self):
        """Handle POST requests"""
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            request_data = json.loads(post_data.decode('utf-8'))

            response_data = self._handle_mcp_request(request_data)

            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response_data).encode())

        except Exception as e:
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            error_response = {"error": str(e)}
            self.wfile.write(json.dumps(error_response).encode())

    def _handle_mcp_request(self, request: dict) -> dict:
        """Handle MCP tool request"""
        tool_name = request.get("tool")
        arguments = request.get("arguments", {})

        client = PlaidClient()

        if tool_name == "get_accounts":
            result = client.get_accounts()

        elif tool_name == "get_account_details":
            result = client.get_account_details(arguments["account_id"])

        elif tool_name == "get_account_balance":
            result = client.get_account_balance(arguments["account_id"])

        elif tool_name == "get_account_transactions":
            result = client.get_account_transactions(
                arguments["account_id"],
                arguments.get("days", 30),
                arguments.get("limit", 100)
            )

        elif tool_name == "get_all_transactions":
            result = client.get_all_transactions(
                arguments.get("days", 30),
                arguments.get("limit", 100)
            )

        else:
            raise ValueError(f"Unknown tool: {tool_name}")

        return {"result": result}

    def do_GET(self):
        """Handle GET requests - return API info"""
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()

        info = {
            "name": "Plaid MCP Server",
            "version": "1.0.0",
            "description": "MCP server for Plaid banking APIs",
            "tools": [
                "get_accounts",
                "get_account_details",
                "get_account_balance",
                "get_account_transactions",
                "get_all_transactions"
            ]
        }
        self.wfile.write(json.dumps(info, indent=2).encode())
