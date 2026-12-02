"""
JARVIS GOAT — Companion App Server
WebSocket + REST API server for the Android companion app.
Allows phone to send voice/text commands and receive responses.

Usage:
    python server/jarvis_server.py
    Or auto-started by main JARVIS when companion mode is enabled.
"""

import asyncio
import json
import os
import sys
import time
from datetime import datetime
from typing import Optional

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from utils.logger import logger

try:
    from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.responses import JSONResponse
    import uvicorn
    _FASTAPI = True
except ImportError:
    _FASTAPI = False

# ── Server Config ────────────────────────────────────────────
DEFAULT_PORT = 8765
DEFAULT_HOST = "0.0.0.0"  # Accept connections from any device on LAN


class JarvisCompanionServer:
    """
    WebSocket + HTTP API server for JARVIS Android companion app.
    Bridges phone commands to the JARVIS engine running on PC.
    """

    def __init__(self, jarvis_engine=None, port: int = DEFAULT_PORT):
        self.jarvis = jarvis_engine  # Reference to JarvisAssistant
        self.port = port
        self.host = DEFAULT_HOST
        self._app: Optional[FastAPI] = None
        self._connected_clients: list = []
        self._command_history: list = []
        self._running = False

    def create_app(self) -> "FastAPI":
        """Create the FastAPI application with all routes."""
        if not _FASTAPI:
            raise ImportError(
                "FastAPI not installed. Run: pip install fastapi uvicorn[standard]"
            )

        app = FastAPI(
            title="JARVIS Companion API",
            description="API for JARVIS Android companion app",
            version="1.0.0",
        )

        # CORS — allow companion app from any origin
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

        # ── REST Endpoints ──────────────────────────────────
        @app.get("/")
        async def root():
            return {
                "status": "online",
                "name": "JARVIS GOAT",
                "version": "1.0.0",
                "timestamp": datetime.now().isoformat(),
            }

        @app.get("/api/status")
        async def get_status():
            """Get JARVIS system status."""
            status = {
                "online": True,
                "engine_connected": self.jarvis is not None,
                "connected_clients": len(self._connected_clients),
                "uptime": datetime.now().isoformat(),
            }

            # Add system info if available
            try:
                import psutil
                status["cpu_percent"] = psutil.cpu_percent()
                status["memory_percent"] = psutil.virtual_memory().percent
                status["battery"] = None
                bat = psutil.sensors_battery()
                if bat:
                    status["battery"] = {
                        "percent": bat.percent,
                        "charging": bat.power_plugged,
                    }
            except ImportError:
                pass

            return status

        @app.post("/api/command")
        async def send_command(data: dict):
            """Send a text command to JARVIS and get response."""
            command = data.get("command", "").strip()
            if not command:
                raise HTTPException(400, "Command is required")

            if not self.jarvis:
                raise HTTPException(503, "JARVIS engine not connected")

            try:
                # Process command through JARVIS engine
                response = await self._process_command(command)
                
                # Log to history
                self._command_history.append({
                    "command": command,
                    "response": response,
                    "source": "companion_app",
                    "timestamp": datetime.now().isoformat(),
                })

                return {
                    "success": True,
                    "command": command,
                    "response": response,
                    "timestamp": datetime.now().isoformat(),
                }
            except Exception as e:
                logger.error(f"Command error: {e}")
                return {
                    "success": False,
                    "error": str(e),
                }

        @app.get("/api/history")
        async def get_history():
            """Get recent command history."""
            return {
                "history": self._command_history[-50:],
                "total": len(self._command_history),
            }

        @app.post("/api/speak")
        async def speak_text(data: dict):
            """Make JARVIS speak text on the PC."""
            text = data.get("text", "").strip()
            if not text:
                raise HTTPException(400, "Text is required")

            if self.jarvis and hasattr(self.jarvis, '_speak'):
                asyncio.create_task(self.jarvis._speak(text))
                return {"success": True, "message": "Speaking on PC"}
            return {"success": False, "error": "TTS not available"}

        @app.get("/api/memory/recent")
        async def get_recent_memory():
            """Get recent conversation memory."""
            if self.jarvis and self.jarvis.memory:
                messages = self.jarvis.memory.get_recent_messages(20)
                return {"messages": messages}
            return {"messages": []}

        @app.get("/api/personality/mode")
        async def get_personality_mode():
            """Get current personality mode."""
            if self.jarvis and hasattr(self.jarvis, 'multimodal'):
                return {"mode": self.jarvis.multimodal.get_current_mode()}
            return {"mode": "Friendly JARVIS"}

        @app.post("/api/personality/mode")
        async def set_personality_mode(data: dict):
            """Set personality mode."""
            mode = data.get("mode", "friendly")
            if self.jarvis and hasattr(self.jarvis, 'multimodal'):
                result = self.jarvis.multimodal.set_personality_mode(mode)
                return {"success": True, "result": result}
            return {"success": False, "error": "Multimodal not available"}

        @app.get("/api/emotion/today")
        async def get_emotion_today():
            """Get today's emotion summary."""
            if self.jarvis and hasattr(self.jarvis, 'personality'):
                summary = await self.jarvis.personality.get_daily_emotion_summary()
                return {"summary": summary}
            return {"summary": "Emotion tracking not available"}

        # ── WebSocket for real-time communication ───────────
        @app.websocket("/ws")
        async def websocket_endpoint(websocket: WebSocket):
            await websocket.accept()
            self._connected_clients.append(websocket)
            logger.info(f"Companion app connected. Total: {len(self._connected_clients)}")

            # Send welcome message
            await websocket.send_json({
                "type": "welcome",
                "message": "JARVIS companion connected!",
                "timestamp": datetime.now().isoformat(),
            })

            try:
                while True:
                    # Receive message from companion app
                    data = await websocket.receive_json()
                    msg_type = data.get("type", "command")

                    if msg_type == "command":
                        command = data.get("text", "").strip()
                        if command:
                            # Process command
                            response = await self._process_command(command)
                            
                            # Send response back
                            await websocket.send_json({
                                "type": "response",
                                "command": command,
                                "response": response,
                                "timestamp": datetime.now().isoformat(),
                            })

                    elif msg_type == "ping":
                        await websocket.send_json({
                            "type": "pong",
                            "timestamp": datetime.now().isoformat(),
                        })

                    elif msg_type == "status":
                        status = {
                            "type": "status",
                            "online": True,
                            "mode": "Friendly JARVIS",
                        }
                        if self.jarvis and hasattr(self.jarvis, 'multimodal'):
                            status["mode"] = self.jarvis.multimodal.get_current_mode()
                        await websocket.send_json(status)

            except WebSocketDisconnect:
                self._connected_clients.remove(websocket)
                logger.info(f"Companion disconnected. Total: {len(self._connected_clients)}")
            except Exception as e:
                logger.error(f"WebSocket error: {e}")
                if websocket in self._connected_clients:
                    self._connected_clients.remove(websocket)

        self._app = app
        return app

    async def _process_command(self, command: str) -> str:
        """Process a command through the JARVIS engine."""
        if not self.jarvis:
            return "JARVIS engine not connected. Start JARVIS first."

        try:
            # Use the telegram command handler (text-based, returns string)
            if hasattr(self.jarvis, '_process_command_for_telegram'):
                return await self.jarvis._process_command_for_telegram(command)
            else:
                return "Command handler not available."
        except Exception as e:
            logger.error(f"Process command error: {e}")
            return f"Error processing command: {str(e)}"

    async def broadcast(self, message: dict):
        """Broadcast a message to all connected companion apps."""
        disconnected = []
        for client in self._connected_clients:
            try:
                await client.send_json(message)
            except Exception:
                disconnected.append(client)

        for client in disconnected:
            self._connected_clients.remove(client)

    async def start(self):
        """Start the companion server."""
        if not _FASTAPI:
            logger.warning("FastAPI not installed — companion server disabled")
            return

        # Check if port is already in use
        import socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            sock.bind(("0.0.0.0", self.port))
            sock.close()
        except OSError:
            logger.warning(f"Port {self.port} already in use — companion server skipped")
            return

        app = self.create_app()
        config = uvicorn.Config(
            app, host=self.host, port=self.port,
            log_level="warning",
        )
        server = uvicorn.Server(config)
        self._running = True

        # Get LAN IP for display
        ip = self._get_lan_ip()
        logger.info(f"Companion server starting on {ip}:{self.port}")
        print(f"\n📱 Companion App Server: http://{ip}:{self.port}")
        print(f"   WebSocket: ws://{ip}:{self.port}/ws\n")

        await server.serve()

    def _get_lan_ip(self) -> str:
        """Get the LAN IP address for companion app connection."""
        import socket
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except Exception:
            return "localhost"


def get_lan_ip() -> str:
    """Utility: get LAN IP."""
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "localhost"


# ── Standalone server for testing ────────────────────────────
if __name__ == "__main__":
    print("Starting JARVIS Companion Server (standalone mode)...")
    print("Note: Connect JARVIS engine for full functionality.\n")

    server = JarvisCompanionServer()
    app = server.create_app()

    ip = get_lan_ip()
    print(f"📱 Server: http://{ip}:{DEFAULT_PORT}")
    print(f"📱 WebSocket: ws://{ip}:{DEFAULT_PORT}/ws")
    print(f"📱 Docs: http://{ip}:{DEFAULT_PORT}/docs\n")

    uvicorn.run(app, host=DEFAULT_HOST, port=DEFAULT_PORT, log_level="info")
