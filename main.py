#!/usr/bin/env python3
"""Main entry point for running MCP server locally via stdio"""
import asyncio
from src.server import PlaidMCPServer


def main():
    """Run the MCP server"""
    server = PlaidMCPServer()
    asyncio.run(server.run())


if __name__ == "__main__":
    main()
