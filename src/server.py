"""MCP Server for Plaid Banking APIs"""
from typing import Any
from mcp.server import Server
from mcp.types import Tool, TextContent
import json

from .plaid_client import PlaidClient


class PlaidMCPServer:
    """MCP Server for Plaid banking operations"""

    def __init__(self):
        self.server = Server("plaid-banking")
        self.plaid = PlaidClient()
        self._setup_handlers()

    def _setup_handlers(self):
        """Setup MCP server handlers"""

        @self.server.list_tools()
        async def list_tools() -> list[Tool]:
            """List available MCP tools"""
            return [
                Tool(
                    name="get_accounts",
                    description="Retrieve a list of all bank accounts from Plaid",
                    inputSchema={
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                ),
                Tool(
                    name="get_account_details",
                    description="Get detailed information about a specific account",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "account_id": {
                                "type": "string",
                                "description": "The unique identifier of the account"
                            }
                        },
                        "required": ["account_id"]
                    }
                ),
                Tool(
                    name="get_account_balance",
                    description="Get the current balance of a specific account",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "account_id": {
                                "type": "string",
                                "description": "The unique identifier of the account"
                            }
                        },
                        "required": ["account_id"]
                    }
                ),
                Tool(
                    name="get_account_transactions",
                    description="Retrieve transactions for a specific account",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "account_id": {
                                "type": "string",
                                "description": "The unique identifier of the account"
                            },
                            "days": {
                                "type": "integer",
                                "description": "Number of days of history to retrieve (default: 30)",
                                "default": 30
                            },
                            "limit": {
                                "type": "integer",
                                "description": "Maximum number of transactions to return (default: 100)",
                                "default": 100
                            }
                        },
                        "required": ["account_id"]
                    }
                ),
                Tool(
                    name="get_all_transactions",
                    description="Retrieve all recent transactions across all accounts",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "days": {
                                "type": "integer",
                                "description": "Number of days of history to retrieve (default: 30)",
                                "default": 30
                            },
                            "limit": {
                                "type": "integer",
                                "description": "Maximum number of transactions to return (default: 100)",
                                "default": 100
                            }
                        },
                        "required": []
                    }
                )
            ]

        @self.server.call_tool()
        async def call_tool(name: str, arguments: Any) -> list[TextContent]:
            """Handle tool calls"""
            try:
                if name == "get_accounts":
                    result = self.plaid.get_accounts()

                elif name == "get_account_details":
                    account_id = arguments["account_id"]
                    result = self.plaid.get_account_details(account_id)

                elif name == "get_account_balance":
                    account_id = arguments["account_id"]
                    result = self.plaid.get_account_balance(account_id)

                elif name == "get_account_transactions":
                    account_id = arguments["account_id"]
                    days = arguments.get("days", 30)
                    limit = arguments.get("limit", 100)
                    result = self.plaid.get_account_transactions(
                        account_id, days, limit
                    )

                elif name == "get_all_transactions":
                    days = arguments.get("days", 30)
                    limit = arguments.get("limit", 100)
                    result = self.plaid.get_all_transactions(days, limit)

                else:
                    raise ValueError(f"Unknown tool: {name}")

                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2)
                )]

            except Exception as e:
                return [TextContent(
                    type="text",
                    text=f"Error: {str(e)}"
                )]

    async def run(self):
        """Run the MCP server"""
        from mcp.server.stdio import stdio_server

        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                self.server.create_initialization_options()
            )
