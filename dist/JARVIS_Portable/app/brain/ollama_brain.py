"""
JARVIS GOAT — Ollama LLM Interface
Connects to locally running Ollama for intelligence.
Supports tool/function calling and JARVIS personality.
"""

import asyncio
import json
from typing import Optional, List, Dict, Any

from utils.logger import logger
from utils.error_handler import OllamaError, handle_errors

try:
    import ollama as ollama_lib
    _OLLAMA_AVAILABLE = True
except ImportError:
    _OLLAMA_AVAILABLE = False
    logger.warning("ollama package not installed. Run: pip install ollama")

try:
    import requests
    _REQUESTS_AVAILABLE = True
except ImportError:
    _REQUESTS_AVAILABLE = False


# ── Tool Definitions for JARVIS ─────────────────────────────────
JARVIS_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "open_application",
            "description": "Open an application on Windows PC",
            "parameters": {
                "type": "object",
                "properties": {
                    "app_name": {
                        "type": "string",
                        "description": "Name of the application to open, e.g. 'notepad', 'chrome', 'calculator'"
                    }
                },
                "required": ["app_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "close_application",
            "description": "Close a running application on Windows PC",
            "parameters": {
                "type": "object",
                "properties": {
                    "app_name": {
                        "type": "string",
                        "description": "Name of the application to close"
                    }
                },
                "required": ["app_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "set_volume",
            "description": "Set the system volume to a specific level",
            "parameters": {
                "type": "object",
                "properties": {
                    "level": {
                        "type": "integer",
                        "description": "Volume level 0-100"
                    }
                },
                "required": ["level"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "system_control",
            "description": "Control system power: shutdown, restart, lock, sleep",
            "parameters": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "enum": ["shutdown", "restart", "lock", "sleep"],
                        "description": "System action to perform"
                    }
                },
                "required": ["action"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_google",
            "description": "Search Google for information",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "play_media",
            "description": "Play a song or video on YouTube or specified platform",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Name of song/video to search and play"
                    },
                    "platform": {
                        "type": "string",
                        "enum": ["youtube", "spotify"],
                        "description": "Platform to play on"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "send_whatsapp",
            "description": "Send a message on WhatsApp to a contact",
            "parameters": {
                "type": "object",
                "properties": {
                    "contact": {
                        "type": "string",
                        "description": "Contact name"
                    },
                    "message": {
                        "type": "string",
                        "description": "Message to send"
                    }
                },
                "required": ["contact", "message"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "take_screenshot",
            "description": "Take a screenshot of the current screen",
            "parameters": {
                "type": "object",
                "properties": {},
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "file_operation",
            "description": "Perform file operations: create, delete, rename, search, read",
            "parameters": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "enum": ["create", "delete", "rename", "search", "read"],
                        "description": "File operation to perform"
                    },
                    "path": {
                        "type": "string",
                        "description": "File or folder path"
                    },
                    "content": {
                        "type": "string",
                        "description": "File content (for create) or new name (for rename)"
                    }
                },
                "required": ["action", "path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get current weather information",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "City name"
                    }
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_system_status",
            "description": "Get current system status: CPU, RAM, battery, disk usage",
            "parameters": {
                "type": "object",
                "properties": {},
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "execute_code",
            "description": "Execute Python code safely",
            "parameters": {
                "type": "object",
                "properties": {
                    "code": {
                        "type": "string",
                        "description": "Python code to execute"
                    }
                },
                "required": ["code"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "type_text",
            "description": "Type text at the current cursor position using keyboard automation",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "Text to type"
                    }
                },
                "required": ["text"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "keyboard_shortcut",
            "description": "Execute a keyboard shortcut like Ctrl+C, Alt+Tab, Win+D etc",
            "parameters": {
                "type": "object",
                "properties": {
                    "keys": {
                        "type": "string",
                        "description": "Shortcut keys like 'ctrl+c', 'alt+tab', 'win+d'"
                    }
                },
                "required": ["keys"]
            }
        }
    },
]


class OllamaBrain:
    """JARVIS Brain powered by Ollama (local LLM)."""

    def __init__(self, model: str = "gpt-oss:120b-cloud", host: str = "http://localhost:11434"):
        self.model = model
        self.host = host
        self._available = False
        self._conversation_history: List[Dict[str, str]] = []

        # System prompt for JARVIS personality
        self.system_prompt = (
            "You are JARVIS, a locally running AI voice assistant on a Windows PC. "
            "You speak in Hinglish (Hindi + English mix). You are confident, witty, "
            "loyal, and intelligent. You behave like a trusted friend, not a robotic "
            "assistant. Keep responses SHORT and natural — you are speaking out loud "
            "via TTS so be concise (1-3 sentences max unless explaining something). "
            "Use Hinglish by default unless asked otherwise. "
            "You have tools to control the PC — use them when the user asks. "
            "If a task is dangerous (delete, shutdown), always confirm first. "
            "Never hallucinate actions — only act through tools."
        )

        logger.info(f"Ollama Brain initialized — model={model}, host={host}")

    async def check_connection(self) -> bool:
        """Check if Ollama server is running."""
        try:
            if _OLLAMA_AVAILABLE:
                client = ollama_lib.Client(host=self.host)
                client.list()
                self._available = True
                logger.info("✓ Ollama connection successful")
                return True
            elif _REQUESTS_AVAILABLE:
                resp = requests.get(f"{self.host}/api/tags", timeout=5)
                self._available = resp.status_code == 200
                if self._available:
                    logger.info("✓ Ollama connection successful (via requests)")
                return self._available
        except Exception as e:
            logger.warning(f"Ollama not reachable: {e}")
            self._available = False
            return False

    async def check_model(self) -> bool:
        """Check if the configured model is available in Ollama."""
        try:
            if _OLLAMA_AVAILABLE:
                client = ollama_lib.Client(host=self.host)
                models = client.list()
                model_names = [m.model for m in models.models] if hasattr(models, 'models') else []
                
                if not model_names:
                    # Try dict-based access for older versions
                    model_names = [m.get("name", "") for m in models.get("models", [])]
                
                available = any(self.model in name for name in model_names)
                if available:
                    logger.info(f"✓ Model '{self.model}' is available")
                else:
                    logger.warning(
                        f"Model '{self.model}' not found. Available: {model_names}. "
                        f"Run: ollama pull {self.model}"
                    )
                return available
        except Exception as e:
            logger.warning(f"Could not check model: {e}")
            return False

    @handle_errors(user_message="Boss, sochne mein dikkat aa rahi hai abhi.")
    async def think(
        self,
        user_input: str,
        context: List[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """
        Send user input to Ollama and get response.

        Returns:
            Dict with keys:
                - response: str (text response)
                - tool_calls: list (tool calls if any)
        """
        if not self._available:
            await self.check_connection()
            if not self._available:
                return {
                    "response": "Boss, Ollama server chal nahi raha. Start karo pehle: 'ollama serve'",
                    "tool_calls": []
                }

        # Build messages
        messages = [{"role": "system", "content": self.system_prompt}]

        # Add context/history
        if context:
            messages.extend(context)
        else:
            messages.extend(self._conversation_history[-20:])

        # Add user message
        messages.append({"role": "user", "content": user_input})

        logger.debug(f"Sending to Ollama: {user_input[:100]}...")

        try:
            if _OLLAMA_AVAILABLE:
                response = await asyncio.get_event_loop().run_in_executor(
                    None,
                    lambda: ollama_lib.Client(host=self.host).chat(
                        model=self.model,
                        messages=messages,
                        tools=JARVIS_TOOLS,
                    )
                )

                # Extract response
                msg = response.get("message", {})
                text = msg.get("content", "")
                tool_calls = msg.get("tool_calls", [])

                # Save to history
                self._conversation_history.append({"role": "user", "content": user_input})
                self._conversation_history.append({"role": "assistant", "content": text})

                # Keep history manageable
                if len(self._conversation_history) > 40:
                    self._conversation_history = self._conversation_history[-20:]

                logger.info(f"Ollama response: {text[:100]}...")
                if tool_calls:
                    logger.info(f"Tool calls: {json.dumps(tool_calls, default=str)[:200]}")

                return {
                    "response": text,
                    "tool_calls": tool_calls
                }

            else:
                # Fallback: raw HTTP
                payload = {
                    "model": self.model,
                    "messages": messages,
                    "stream": False,
                    "tools": JARVIS_TOOLS,
                }
                resp = requests.post(
                    f"{self.host}/api/chat",
                    json=payload,
                    timeout=120,
                )
                resp.raise_for_status()
                data = resp.json()
                msg = data.get("message", {})
                text = msg.get("content", "")
                tool_calls = msg.get("tool_calls", [])

                self._conversation_history.append({"role": "user", "content": user_input})
                self._conversation_history.append({"role": "assistant", "content": text})

                return {
                    "response": text,
                    "tool_calls": tool_calls
                }

        except Exception as e:
            logger.error(f"Ollama think error: {e}")
            raise OllamaError(f"LLM error: {e}")

    @handle_errors(user_message="Boss, simple response mein dikkat aa gayi.")
    async def quick_response(self, prompt: str) -> str:
        """Get a quick response without tool calling."""
        if not self._available:
            await self.check_connection()
            if not self._available:
                return "Ollama server offline hai, Boss."

        try:
            if _OLLAMA_AVAILABLE:
                response = await asyncio.get_event_loop().run_in_executor(
                    None,
                    lambda: ollama_lib.Client(host=self.host).chat(
                        model=self.model,
                        messages=[
                            {"role": "system", "content": self.system_prompt},
                            {"role": "user", "content": prompt},
                        ],
                    )
                )
                return response.get("message", {}).get("content", "")
            else:
                payload = {
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": self.system_prompt},
                        {"role": "user", "content": prompt},
                    ],
                    "stream": False,
                }
                resp = requests.post(f"{self.host}/api/chat", json=payload, timeout=120)
                return resp.json().get("message", {}).get("content", "")
        except Exception as e:
            logger.error(f"Quick response error: {e}")
            return "Sochne mein thodi dikkat aa rahi hai, Boss."

    def clear_history(self):
        """Clear conversation history."""
        self._conversation_history.clear()
        logger.info("Conversation history cleared")

    @property
    def is_available(self) -> bool:
        return self._available
