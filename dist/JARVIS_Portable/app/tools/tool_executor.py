"""
JARVIS GOAT — Tool Executor
Bridges Ollama Brain tool calls to actual Desktop/System tools.
"""

import json
from typing import Dict, Any, Optional

from utils.logger import logger
from tools.desktop_control import DesktopControl


class ToolExecutor:
    """Executes tool calls returned by the Ollama Brain."""

    def __init__(self, config=None):
        self.config = config
        self.desktop = DesktopControl()
        self._registry: Dict[str, callable] = self._build_registry()
        logger.info(f"ToolExecutor initialized with {len(self._registry)} tools")

    def _build_registry(self) -> Dict[str, callable]:
        """Build mapping of tool names to handler functions."""
        return {
            "open_application": self._handle_open_app,
            "close_application": self._handle_close_app,
            "set_volume": self._handle_set_volume,
            "system_control": self._handle_system_control,
            "search_google": self._handle_search_google,
            "play_media": self._handle_play_media,
            "send_whatsapp": self._handle_send_whatsapp,
            "take_screenshot": self._handle_take_screenshot,
            "file_operation": self._handle_file_operation,
            "get_weather": self._handle_get_weather,
            "get_system_status": self._handle_system_status,
            "execute_code": self._handle_execute_code,
            "type_text": self._handle_type_text,
            "keyboard_shortcut": self._handle_keyboard_shortcut,
        }

    async def execute(self, tool_calls: list) -> list:
        """
        Execute a list of tool calls from the brain.

        Args:
            tool_calls: List of tool call dicts from Ollama

        Returns:
            List of results
        """
        results = []
        for call in tool_calls:
            try:
                # Extract function name and arguments
                func_info = call.get("function", call)
                name = func_info.get("name", "")
                args = func_info.get("arguments", {})

                # If arguments is a string, parse it
                if isinstance(args, str):
                    try:
                        args = json.loads(args)
                    except json.JSONDecodeError:
                        args = {}

                logger.info(f"Executing tool: {name}({json.dumps(args, default=str)[:100]})")

                handler = self._registry.get(name)
                if handler:
                    result = await handler(args)
                    results.append({"tool": name, "result": result, "success": True})
                else:
                    msg = f"Tool '{name}' registered nahi hai."
                    logger.warning(msg)
                    results.append({"tool": name, "result": msg, "success": False})

            except Exception as e:
                logger.error(f"Tool execution error: {e}")
                results.append({"tool": name, "result": f"Error: {e}", "success": False})

        return results

    # ── Tool Handlers ────────────────────────────────────────────

    async def _handle_open_app(self, args: dict) -> str:
        return await DesktopControl.open_application(args.get("app_name", ""))

    async def _handle_close_app(self, args: dict) -> str:
        return await DesktopControl.close_application(args.get("app_name", ""))

    async def _handle_set_volume(self, args: dict) -> str:
        return await DesktopControl.set_volume(int(args.get("level", 50)))

    async def _handle_system_control(self, args: dict) -> str:
        action = args.get("action", "")
        # Destructive actions need confirmation
        if action in ("shutdown", "restart"):
            return f"⚠️ CONFIRMATION NEEDED: Kya sach mein {action} karna hai, Boss? Bol do 'haan' ya 'yes'."
        return await DesktopControl.system_control(action)

    async def _handle_search_google(self, args: dict) -> str:
        return await DesktopControl.search_google(args.get("query", ""))

    async def _handle_play_media(self, args: dict) -> str:
        return await DesktopControl.play_media(
            args.get("query", ""),
            args.get("platform", "youtube"),
        )

    async def _handle_send_whatsapp(self, args: dict) -> str:
        contact = args.get("contact", "")
        message = args.get("message", "")
        return f"WhatsApp automation coming soon! Contact: {contact}, Message: {message}"

    async def _handle_take_screenshot(self, args: dict) -> str:
        return await DesktopControl.take_screenshot(args.get("save_path"))

    async def _handle_file_operation(self, args: dict) -> str:
        action = args.get("action", "")
        # Confirm destructive actions
        if action == "delete":
            path = args.get("path", "")
            return f"⚠️ CONFIRMATION NEEDED: '{path}' delete karna hai? Bol do 'haan' ya 'yes'."
        return await DesktopControl.file_operation(
            action,
            args.get("path", ""),
            args.get("content"),
        )

    async def _handle_get_weather(self, args: dict) -> str:
        api_key = self.config.WEATHER_API_KEY if self.config and hasattr(self.config, 'WEATHER_API_KEY') else None
        # Try config attribute names (dataclass style)
        if not api_key and self.config:
            api_key = getattr(self.config, 'weather_api_key', None) or getattr(self.config, 'WEATHER_API_KEY', '')
        return await DesktopControl.get_weather(
            args.get("city", "Delhi"),
            api_key=api_key if api_key else None,
        )

    async def _handle_system_status(self, args: dict) -> str:
        lang = "hinglish"
        if self.config:
            lang = getattr(self.config, 'language', getattr(self.config, 'PRIMARY_LANGUAGE', 'hinglish'))
        return DesktopControl.format_system_status(lang)

    async def _handle_execute_code(self, args: dict) -> str:
        code = args.get("code", "")
        if not code:
            return "Koi code nahi mila execute karne ke liye."

        # Safe execution with limited scope
        try:
            import io
            import contextlib

            output_buffer = io.StringIO()
            with contextlib.redirect_stdout(output_buffer):
                exec(code, {"__builtins__": __builtins__}, {})
            output = output_buffer.getvalue()
            return f"Code execute ho gaya!\nOutput:\n{output}" if output else "Code execute ho gaya! (no output)"
        except Exception as e:
            return f"Code mein error aaya: {e}"

    async def _handle_type_text(self, args: dict) -> str:
        return await DesktopControl.type_text(args.get("text", ""))

    async def _handle_keyboard_shortcut(self, args: dict) -> str:
        return await DesktopControl.keyboard_shortcut(args.get("keys", ""))
