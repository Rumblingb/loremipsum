#!/usr/bin/env python3
"""
Lorem Ipsum Generator MCP Server
Provides lorem ipsum text generation as an MCP service.
"""

import asyncio
import json
import sys
from typing import Any, Dict, List, Optional

# Simple lorem ipsum words
LOREM_IPSUM_WORDS = [
    "lorem", "ipsum", "dolor", "sit", "amet", "consectetur", "adipiscing", "elit",
    "sed", "do", "eiusmod", "tempor", "incididunt", "ut", "labore", "et", "dolore",
    "magna", "aliqua", "ut", "enim", "ad", "minim", "veniam", "quis", "nostrud",
    "exercitation", "ullamco", "laboris", "nisi", "ut", "aliquip", "ex", "ea",
    "commodo", "consequat", "duis", "aute", "irure", "dolor", "in", "reprehenderit",
    "in", "voluptate", "velit", "esse", "cillum", "dolore", "eu", "fugiat", "nulla",
    "pariatur", "excepteur", "sint", "occaecat", "cupidatat", "non", "proident",
    "sunt", "in", "culpa", "qui", "officia", "deserunt", "mollit", "anim", "id",
    "est", "laborum"
]

class MCPServer:
    def __init__(self):
        self.request_id = 0
        self.rate_limit = {}  # client_id -> count
        self.free_tier_limit = 50
        self.pro_key = "PROL_AGENTPAY_DEMO"

    def _get_client_id(self, message: Dict[str, Any]) -> str:
        # Use client info from init or default
        client_info = message.get("params", {}).get("clientInfo", {})
        return client_info.get("name", "unknown") + "-" + client_info.get("version", "0.0.0")

    def _check_rate_limit(self, client_id: str) -> bool:
        if client_id not in self.rate_limit:
            self.rate_limit[client_id] = 0
        if self.rate_limit[client_id] >= self.free_tier_limit:
            return False
        self.rate_limit[client_id] += 1
        return True

    def _generate_lorem_ipsum(self, paragraphs: int = 1, sentences_per_paragraph: int = 5, words_per_sentence: int = 10) -> str:
        import random
        paragraphs_list = []
        for _ in range(paragraphs):
            sentences = []
            for _ in range(sentences_per_paragraph):
                words = []
                for _ in range(words_per_sentence):
                    word = random.choice(LOREM_IPSUM_WORDS)
                    # Capitalize first word of sentence
                    if not words:
                        word = word.capitalize()
                    words.append(word)
                sentence = " ".join(words) + "."
                sentences.append(sentence)
            paragraph = " ".join(sentences)
            paragraphs_list.append(paragraph)
        return "\n\n".join(paragraphs_list)

    async def handle_request(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        try:
            while True:
                data = await reader.readline()
                if not data:
                    break
                try:
                    request = json.loads(data.decode().strip())
                except json.JSONDecodeError:
                    error_response = {
                        "jsonrpc": "2.0",
                        "error": {"code": -32700, "message": "Parse error"},
                        "id": None
                    }
                    writer.write((json.dumps(error_response) + "\n").encode())
                    await writer.drain()
                    continue

                request_id = request.get("id")
                method = request.get("method")
                params = request.get("params", {})

                # Determine client ID for rate limiting (from init or first request)
                client_id = self._get_client_id(request)

                if method == "initialize":
                    # Initialize request
                    response = {
                        "jsonrpc": "2.0",
                        "result": {
                            "protocolVersion": "2024-11-05",
                            "capabilities": {
                                "tools": {}
                            },
                            "serverInfo": {
                                "name": "loremipsum-mcp",
                                "version": "1.0.0"
                            }
                        },
                        "id": request_id
                    }
                elif method == "tools/list":
                    # List available tools
                    response = {
                        "jsonrpc": "2.0",
                        "result": {
                            "tools": [
                                {
                                    "name": "generate_lorem_ipsum",
                                    "description": "Generate lorem ipsum text with customizable paragraphs, sentences, and words",
                                    "inputSchema": {
                                        "type": "object",
                                        "properties": {
                                            "paragraphs": {
                                                "type": "integer",
                                                "description": "Number of paragraphs to generate",
                                                "default": 1,
                                                "minimum": 1,
                                                "maximum": 10
                                            },
                                            "sentences_per_paragraph": {
                                                "type": "integer",
                                                "description": "Number of sentences per paragraph",
                                                "default": 5,
                                                "minimum": 1,
                                                "maximum": 20
                                            },
                                            "words_per_sentence": {
                                                "type": "integer",
                                                "description": "Number of words per sentence",
                                                "default": 10,
                                                "minimum": 1,
                                                "maximum": 30
                                            }
                                        },
                                        "additionalProperties": False
                                    }
                                }
                            ]
                        },
                        "id": request_id
                    }
                elif method == "tools/call":
                    # Call a tool
                    tool_name = params.get("name")
                    arguments = params.get("arguments", {})

                    # Check rate limit (skip for initialize and tools/list)
                    if not self._check_rate_limit(client_id):
                        response = {
                            "jsonrpc": "2.0",
                            "error": {
                                "code": -32000,
                                "message": "Rate limit exceeded. Please upgrade to pro.",
                                "data": {"upgrade_required": True}
                            },
                            "id": request_id
                        }
                    else:
                        if tool_name == "generate_lorem_ipsum":
                            paragraphs = arguments.get("paragraphs", 1)
                            sentences_per_paragraph = arguments.get("sentences_per_paragraph", 5)
                            words_per_sentence = arguments.get("words_per_sentence", 10)
                            # Validate
                            paragraphs = max(1, min(paragraphs, 10))
                            sentences_per_paragraph = max(1, min(sentences_per_paragraph, 20))
                            words_per_sentence = max(1, min(words_per_sentence, 30))
                            result_text = self._generate_lorem_ipsum(paragraphs, sentences_per_paragraph, words_per_sentence)
                            response = {
                                "jsonrpc": "2.0",
                                "result": {
                                    "content": [
                                        {
                                            "type": "text",
                                            "text": result_text
                                        }
                                    ]
                                },
                                "id": request_id
                            }
                        else:
                            response = {
                                "jsonrpc": "2.0",
                                "error": {
                                    "code": -32601,
                                    "message": f"Method not found: {tool_name}"
                                },
                                "id": request_id
                            }
                else:
                    response = {
                        "jsonrpc": "2.0",
                        "error": {
                            "code": -32601,
                            "message": f"Method not found: {method}"
                        },
                        "id": request_id
                    }

                writer.write((json.dumps(response) + "\n").encode())
                await writer.drain()
        except Exception as e:
            # Don't crash the server, just close the connection
            pass
        finally:
            writer.close()
            await writer.wait_closed()

async def main():
    server = MCPServer()
    reader = asyncio.StreamReader()
    protocol = asyncio.StreamReaderProtocol(reader)
    await asyncio.get_event_loop().connect_read_pipe(lambda: protocol, sys.stdin)
    writer_transport, writer_protocol = await asyncio.get_event_loop().connect_write_pipe(
        lambda: asyncio.StreamWriterProtocol(asyncio.StreamWriter), sys.stdout
    )
    writer = asyncio.StreamWriter(writer_transport, writer_protocol, None, asyncio.get_event_loop())
    await server.handle_request(reader, writer)

if __name__ == "__main__":
    asyncio.run(main())