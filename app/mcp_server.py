"""MCP Server implementation"""
import json
import sys
from typing import Any, Dict, Optional
from app.storage import Storage


class MCPServer:
    def __init__(self, storage: Storage):
        self.storage = storage
        self.tools = {
            "list_sources": self.list_sources,
            "get_unread": self.get_unread,
            "get_context": self.get_context,
            "mark_read": self.mark_read,
        }
    
    def list_sources(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """List sources tool"""
        enabled_only = input_data.get("enabled_only", False)
        sources = self.storage.get_sources(enabled_only=enabled_only)
        return {"sources": sources}
    
    def get_unread(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get unread messages tool"""
        source_ids = input_data.get("source_ids")
        limit = input_data.get("limit", 500)
        since = input_data.get("since")
        
        messages = self.storage.get_unread_messages(
            source_ids=source_ids,
            limit=limit,
            since=since
        )
        
        return {"messages": messages}
    
    def get_context(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get context messages tool"""
        source_id = input_data["source_id"]
        tg_message_id = input_data["tg_message_id"]
        before = input_data.get("before", 2)
        after = input_data.get("after", 1)
        
        messages = self.storage.get_context_messages(
            source_id=source_id,
            tg_message_id=tg_message_id,
            before=before,
            after=after
        )
        
        return {"messages": messages}
    
    def mark_read(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Mark messages as read tool"""
        source_ids = input_data.get("source_ids")
        until = input_data.get("until")
        
        updated = self.storage.mark_read(
            source_ids=source_ids,
            until=until
        )
        
        return {"updated": updated}
    
    def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle MCP tool request"""
        try:
            method = request.get("method")
            params = request.get("params", {})
            request_id = request.get("id")
            
            if method == "tools/list":
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {
                        "tools": [
                            {
                                "name": "list_sources",
                                "description": "Список источников Telegram",
                                "inputSchema": {
                                    "type": "object",
                                    "properties": {
                                        "enabled_only": {"type": "boolean"}
                                    }
                                }
                            },
                            {
                                "name": "get_unread",
                                "description": "Получить непрочитанные сообщения",
                                "inputSchema": {
                                    "type": "object",
                                    "properties": {
                                        "source_ids": {"type": "array", "items": {"type": "integer"}},
                                        "limit": {"type": "integer"},
                                        "since": {"type": "string"}
                                    }
                                }
                            },
                            {
                                "name": "get_context",
                                "description": "Получить контекст сообщения",
                                "inputSchema": {
                                    "type": "object",
                                    "properties": {
                                        "source_id": {"type": "integer"},
                                        "tg_message_id": {"type": "integer"},
                                        "before": {"type": "integer"},
                                        "after": {"type": "integer"}
                                    },
                                    "required": ["source_id", "tg_message_id"]
                                }
                            },
                            {
                                "name": "mark_read",
                                "description": "Пометить сообщения как прочитанные",
                                "inputSchema": {
                                    "type": "object",
                                    "properties": {
                                        "source_ids": {"type": "array", "items": {"type": "integer"}},
                                        "until": {"type": "string"}
                                    }
                                }
                            }
                        ]
                    }
                }
            
            elif method == "tools/call":
                tool_name = params.get("name")
                tool_input = params.get("arguments", {})
                
                if tool_name in self.tools:
                    result = self.tools[tool_name](tool_input)
                    return {
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "result": {
                            "content": [
                                {
                                    "type": "text",
                                    "text": json.dumps(result, ensure_ascii=False)
                                }
                            ]
                        }
                    }
                else:
                    return {
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "error": {
                            "code": -32601,
                            "message": f"Tool not found: {tool_name}"
                        }
                    }
            
            elif method == "initialize":
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {
                            "tools": {}
                        },
                        "serverInfo": {
                            "name": "telegram-digest-mcp",
                            "version": "1.0.0"
                        }
                    }
                }
            
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {
                        "code": -32601,
                        "message": f"Method not found: {method}"
                    }
                }
        
        except Exception as e:
            return {
                "jsonrpc": "2.0",
                "id": request.get("id"),
                "error": {
                    "code": -32603,
                    "message": str(e)
                }
            }
    
    def run(self):
        """Run MCP server on stdio"""
        print("MCP Server запущен (stdio mode)", file=sys.stderr)
        
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            
            try:
                request = json.loads(line)
                response = self.handle_request(request)
                print(json.dumps(response, ensure_ascii=False), flush=True)
            except json.JSONDecodeError as e:
                error_response = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {
                        "code": -32700,
                        "message": f"Parse error: {e}"
                    }
                }
                print(json.dumps(error_response), flush=True)
            except Exception as e:
                error_response = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {
                        "code": -32603,
                        "message": f"Internal error: {e}"
                    }
                }
                print(json.dumps(error_response), flush=True)


def serve():
    """Start MCP server"""
    storage = Storage()
    server = MCPServer(storage)
    server.run()
