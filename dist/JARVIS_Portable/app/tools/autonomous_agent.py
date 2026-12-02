"""
JARVIS GOAT — Phase 8: Autonomous Agent Mode
Full agentic AI that can break down ANY task into steps,
execute them autonomously, chain operations, and self-correct.
"""

import asyncio
import json
import os
import subprocess
import time
import traceback
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Callable

from utils.logger import logger

try:
    import pyautogui
    pyautogui.FAILSAFE = True
    _PYAUTOGUI = True
except ImportError:
    _PYAUTOGUI = False

try:
    import pyperclip
    _PYPERCLIP = True
except ImportError:
    _PYPERCLIP = False

DATA_DIR = Path(__file__).parent.parent / "data"
AGENT_DIR = DATA_DIR / "agent"
TASKS_LOG = AGENT_DIR / "tasks_log.json"
PIPELINES_FILE = AGENT_DIR / "pipelines.json"

AGENT_DIR.mkdir(parents=True, exist_ok=True)


class AutonomousAgent:
    """
    Autonomous agent that can:
    1. Break ANY task into executable steps via LLM
    2. Execute steps sequentially with error handling
    3. Self-correct when a step fails
    4. Chain operations: web → file → app → communicate
    5. Create reusable automation pipelines
    6. Learn from past task executions
    """

    def __init__(self):
        self._ollama = None
        self._execute_action = None  # Callback to main.py's _execute_action
        self._speak = None           # Callback to TTS
        self._running_task = False
        self._current_task = None
        self._task_history = self._load_tasks()
        self._pipelines = self._load_pipelines()
        self._max_steps = 15         # Max steps per task for safety
        self._max_retries = 2        # Max retries per step
        logger.info("Autonomous Agent initialized")

    def set_ollama(self, ollama):
        self._ollama = ollama

    def set_action_callback(self, execute_action_fn):
        """Set the callback to JARVIS's _execute_action method."""
        self._execute_action = execute_action_fn

    def set_speak_callback(self, speak_fn):
        self._speak = speak_fn

    def _load_tasks(self) -> list:
        if TASKS_LOG.exists():
            try:
                with open(TASKS_LOG, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
        return []

    def _save_tasks(self):
        try:
            with open(TASKS_LOG, 'w', encoding='utf-8') as f:
                json.dump(self._task_history[-100:], f, indent=2, default=str)
        except Exception:
            pass

    def _load_pipelines(self) -> dict:
        if PIPELINES_FILE.exists():
            try:
                with open(PIPELINES_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
        return {}

    def _save_pipelines(self):
        try:
            with open(PIPELINES_FILE, 'w', encoding='utf-8') as f:
                json.dump(self._pipelines, f, indent=2, default=str)
        except Exception:
            pass

    # ══════════════════════════════════════════════════════════
    # ── CORE: AUTONOMOUS TASK EXECUTION ──
    # ══════════════════════════════════════════════════════════
    async def execute_task(self, task_description: str) -> str:
        """
        Main entry point: Takes ANY task description, breaks it into
        steps using LLM, and executes each step autonomously.
        """
        if not self._ollama:
            return "LLM not available for autonomous mode."
        if not self._execute_action:
            return "Action executor not connected."
        if self._running_task:
            return f"Ek task chal raha hai: '{self._current_task}'. Pehle wo complete hone do."

        self._running_task = True
        self._current_task = task_description
        start_time = time.time()

        task_record = {
            "task": task_description,
            "started": datetime.now().isoformat(),
            "steps": [],
            "status": "running",
        }

        try:
            if self._speak:
                await self._speak(f"Task samajh gaya Boss. '{task_description}' pe kaam shuru karta hoon.")

            # Step 1: Break task into executable steps via LLM
            steps = await self._plan_task(task_description)
            if not steps:
                self._running_task = False
                return "Task ke steps plan nahi ho paaye."

            task_record["planned_steps"] = len(steps)
            results = []

            # Step 2: Execute each step
            for i, step in enumerate(steps):
                step_num = i + 1
                logger.info(f"Agent step {step_num}/{len(steps)}: {step.get('action', 'unknown')}")

                if self._speak:
                    await self._speak(f"Step {step_num}: {step.get('description', '')}")

                step_result = await self._execute_step(step, step_num, len(steps))

                step_record = {
                    "step": step_num,
                    "action": step.get("action", ""),
                    "params": step.get("params", {}),
                    "description": step.get("description", ""),
                    "result": str(step_result)[:500],
                    "success": step_result is not None and "error" not in str(step_result).lower(),
                }
                task_record["steps"].append(step_record)
                results.append(f"Step {step_num}: {step_result}")

                # If step failed, try to self-correct
                if not step_record["success"]:
                    corrected = await self._self_correct(step, step_result, task_description)
                    if corrected:
                        step_record["corrected"] = True
                        step_record["correction_result"] = str(corrected)[:500]
                        results[-1] = f"Step {step_num} (corrected): {corrected}"

            # Complete
            elapsed = int(time.time() - start_time)
            task_record["status"] = "completed"
            task_record["elapsed_seconds"] = elapsed
            task_record["completed"] = datetime.now().isoformat()

            self._task_history.append(task_record)
            self._save_tasks()

            summary = (
                f"✅ Task Complete: '{task_description}'\n"
                f"  Steps: {len(steps)} | Time: {elapsed}s\n\n"
                + "\n".join(results)
            )

            if self._speak:
                speak_summary = f"Task complete ho gaya Boss! {len(steps)} steps mein {elapsed} seconds lage."
                await self._speak(speak_summary)

            return summary

        except Exception as e:
            task_record["status"] = "failed"
            task_record["error"] = str(e)
            self._task_history.append(task_record)
            self._save_tasks()
            logger.error(f"Agent task failed: {e}\n{traceback.format_exc()}")
            return f"Task mein error aaya: {e}"
        finally:
            self._running_task = False
            self._current_task = None

    async def _plan_task(self, task: str) -> list:
        """Use LLM to break a task into executable steps."""
        plan_prompt = f"""You are JARVIS, an autonomous AI agent. Break down this task into executable steps.

TASK: {task}

You have access to these actions (use ONLY these action names):
- open_app: Open an app. params: {{"app_name": "chrome"}}
- close_app: Close an app. params: {{"app_name": "chrome"}}
- open_chrome_tabs: Open tabs in Chrome. params: {{"count": 3}} or {{"urls": ["url1", "url2"]}}
- type_text: Type text at cursor. params: {{"text": "hello"}}
- type_in_notepad: Open notepad and type. params: {{"text": "content"}}
- search_web: Search web for info. params: {{"query": "topic"}}
- take_screenshot: Take screenshot. params: {{}}
- system_status: Get system info. params: {{}}
- mouse_move: Move mouse. params: {{"x": 500, "y": 300}}
- mouse_click: Click mouse. params: {{"button": "left"}}
- mouse_scroll: Scroll. params: {{"direction": "down", "amount": 3}}
- send_email: Send email. params: {{"to_email": "...", "subject": "...", "body": "..."}}
- whatsapp_message: Send WhatsApp. params: {{"contact": "name", "message": "text"}}
- create_reel: Create Instagram reel. params: {{"topic": "...", "style": "tech"}}
- create_thumbnail: Create thumbnail. params: {{"title": "...", "style": "youtube"}}
- add_expense: Log expense. params: {{"amount": 100, "description": "chai", "category": "food"}}
- keyboard_shortcut: Press keyboard shortcut. params: {{"keys": "ctrl+c"}}
- run_command: Run a shell command. params: {{"command": "dir"}}
- open_url: Open a URL. params: {{"url": "https://..."}}
- conversation: Just respond with text. params: {{"response": "..."}}

Output a JSON array of steps. Each step must have:
- "action": action name from above
- "params": parameters dict
- "description": brief description of what this step does

IMPORTANT:
- Maximum {self._max_steps} steps
- Use ONLY action names from the list above
- Output ONLY valid JSON array, nothing else
- Think step by step, in logical order

JSON output:"""

        try:
            response = await self._ollama.chat(
                messages=[{"role": "user", "content": plan_prompt}],
                system_prompt="You are a precise task planning AI. Output ONLY valid JSON arrays.",
            )

            if not response:
                return None

            # Extract JSON from response
            steps = self._parse_json_steps(response)
            if steps and len(steps) > 0:
                logger.info(f"Agent planned {len(steps)} steps for: {task}")
                return steps[:self._max_steps]

            return None
        except Exception as e:
            logger.error(f"Task planning error: {e}")
            return None

    def _parse_json_steps(self, response: str) -> list:
        """Extract JSON array from LLM response."""
        import re

        # Try direct parse
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            pass

        # Try extracting JSON from markdown code blocks
        patterns = [
            r'```json\s*([\s\S]*?)\s*```',
            r'```\s*([\s\S]*?)\s*```',
            r'(\[[\s\S]*\])',
        ]
        for pattern in patterns:
            match = re.search(pattern, response)
            if match:
                try:
                    return json.loads(match.group(1))
                except json.JSONDecodeError:
                    continue

        return None

    async def _execute_step(self, step: dict, step_num: int, total: int) -> str:
        """Execute a single step using JARVIS's action system."""
        action = step.get("action", "")
        params = step.get("params", {})

        if not action:
            return "No action specified"

        try:
            # Special handling for some actions
            if action == "keyboard_shortcut":
                return self._execute_keyboard_shortcut(params.get("keys", ""))

            elif action == "run_command":
                return self._execute_shell_command(params.get("command", ""))

            elif action == "open_url":
                return self._open_url(params.get("url", ""))

            elif action == "wait":
                seconds = int(params.get("seconds", 2))
                await asyncio.sleep(min(seconds, 10))
                return f"Waited {seconds} seconds"

            else:
                # Use JARVIS's main action handler
                result = await self._execute_action(action, params)
                return result or "Done"

        except Exception as e:
            logger.error(f"Step {step_num} error: {e}")
            return f"Error: {e}"

    async def _self_correct(self, failed_step: dict, error: str, task: str) -> Optional[str]:
        """Try to fix a failed step using LLM."""
        if not self._ollama:
            return None

        correct_prompt = f"""A step in my task failed. Help me fix it.

Task: {task}
Failed step: {json.dumps(failed_step)}
Error: {error}

Suggest an alternative approach. Output ONLY a JSON object with:
- "action": alternative action name
- "params": parameters
- "description": what this does

JSON output:"""

        try:
            response = await self._ollama.chat(
                messages=[{"role": "user", "content": correct_prompt}],
                system_prompt="You are a debugging AI. Output ONLY valid JSON.",
            )

            if response:
                # Parse the correction
                import re
                match = re.search(r'\{[\s\S]*\}', response)
                if match:
                    correction = json.loads(match.group())
                    result = await self._execute_step(correction, 0, 1)
                    return result
        except Exception as e:
            logger.warning(f"Self-correction failed: {e}")

        return None

    def _execute_keyboard_shortcut(self, keys: str) -> str:
        """Execute a keyboard shortcut."""
        if not _PYAUTOGUI:
            return "pyautogui not installed"

        keys = keys.lower().strip()
        key_list = [k.strip() for k in keys.replace("+", ",").split(",")]
        try:
            pyautogui.hotkey(*key_list)
            return f"Pressed: {keys}"
        except Exception as e:
            return f"Shortcut error: {e}"

    def _execute_shell_command(self, command: str) -> str:
        """Execute a shell command safely."""
        if not command:
            return "No command provided"

        # Safety: block dangerous commands
        dangerous = ["format", "del /s", "rm -rf", "rmdir /s", "shutdown", "rd /s"]
        if any(d in command.lower() for d in dangerous):
            return "Dangerous command blocked for safety."

        try:
            result = subprocess.run(
                command, shell=True, capture_output=True, text=True,
                timeout=30, cwd=str(Path.home() / "Desktop"),
                creationflags=0x08000000,
            )
            output = result.stdout[:500] if result.stdout else ""
            error = result.stderr[:200] if result.stderr else ""
            return output or error or "Command executed"
        except subprocess.TimeoutExpired:
            return "Command timed out (30s limit)"
        except Exception as e:
            return f"Command error: {e}"

    def _open_url(self, url: str) -> str:
        """Open a URL in the default browser."""
        if not url:
            return "No URL provided"
        try:
            import webbrowser
            webbrowser.open(url)
            return f"Opened: {url}"
        except Exception as e:
            return f"URL open error: {e}"

    # ══════════════════════════════════════════════════════════
    # ── AUTOMATION PIPELINES ──
    # ══════════════════════════════════════════════════════════
    def create_pipeline(self, name: str, description: str, steps: list) -> str:
        """
        Create a reusable automation pipeline.
        Steps are saved and can be replayed anytime.
        """
        self._pipelines[name.lower()] = {
            "name": name,
            "description": description,
            "steps": steps,
            "created": datetime.now().isoformat(),
            "run_count": 0,
        }
        self._save_pipelines()
        return (
            f"📋 Pipeline '{name}' created!\n"
            f"  Steps: {len(steps)}\n"
            f"  Description: {description}\n"
            f"  Run: 'run pipeline {name}'"
        )

    async def run_pipeline(self, name: str) -> str:
        """Run a saved pipeline."""
        pipeline = self._pipelines.get(name.lower())
        if not pipeline:
            available = ", ".join(self._pipelines.keys()) if self._pipelines else "none"
            return f"Pipeline '{name}' nahi mila. Available: {available}"

        pipeline["run_count"] = pipeline.get("run_count", 0) + 1
        pipeline["last_run"] = datetime.now().isoformat()
        self._save_pipelines()

        results = []
        for i, step in enumerate(pipeline["steps"]):
            result = await self._execute_step(step, i + 1, len(pipeline["steps"]))
            results.append(f"Step {i+1}: {result}")

        return (
            f"✅ Pipeline '{name}' complete!\n" +
            "\n".join(results)
        )

    def list_pipelines(self) -> str:
        """List all saved automation pipelines."""
        if not self._pipelines:
            return "Koi pipeline saved nahi hai."

        lines = ["📋 Automation Pipelines:"]
        for name, p in self._pipelines.items():
            lines.append(
                f"  🔄 {p['name']}: {p['description']}\n"
                f"      Steps: {len(p['steps'])} | Runs: {p.get('run_count', 0)}"
            )
        return "\n".join(lines)

    def delete_pipeline(self, name: str) -> str:
        """Delete a saved pipeline."""
        if name.lower() in self._pipelines:
            del self._pipelines[name.lower()]
            self._save_pipelines()
            return f"Pipeline '{name}' deleted."
        return f"Pipeline '{name}' nahi mila."

    async def create_pipeline_from_description(self, name: str, description: str) -> str:
        """Use LLM to auto-create a pipeline from a description."""
        if not self._ollama:
            return "LLM not available."

        steps = await self._plan_task(description)
        if steps:
            return self.create_pipeline(name, description, steps)
        return "Pipeline steps plan nahi ho paaye."

    # ══════════════════════════════════════════════════════════
    # ── MULTI-STEP BROWSER AUTOMATION ──
    # ══════════════════════════════════════════════════════════
    async def browse_and_extract(self, url: str, task: str = "extract info") -> str:
        """Open a URL and perform a task on the page."""
        self._open_url(url)
        await asyncio.sleep(3)

        if _PYAUTOGUI:
            # Select all text
            pyautogui.hotkey('ctrl', 'a')
            await asyncio.sleep(0.3)
            pyautogui.hotkey('ctrl', 'c')
            await asyncio.sleep(0.3)

            # Get clipboard content
            if _PYPERCLIP:
                content = pyperclip.paste()[:2000]
                if self._ollama:
                    summary = await self._ollama.chat(
                        messages=[{"role": "user", "content": f"From this webpage content, {task}:\n\n{content}"}],
                        system_prompt="Extract the requested information concisely.",
                    )
                    return summary or content[:500]
                return content[:500]

        return f"Opened {url}. Manual extraction needed."

    # ══════════════════════════════════════════════════════════
    # ── STATUS & HISTORY ──
    # ══════════════════════════════════════════════════════════
    def get_task_history(self, count: int = 5) -> str:
        """Get recent task execution history."""
        if not self._task_history:
            return "Koi task history nahi hai."

        lines = [f"📊 Recent Tasks ({min(count, len(self._task_history))}):"]
        for task in self._task_history[-count:]:
            status = "✅" if task.get("status") == "completed" else "❌"
            steps = len(task.get("steps", []))
            elapsed = task.get("elapsed_seconds", "?")
            lines.append(
                f"  {status} {task['task'][:50]}\n"
                f"      Steps: {steps} | Time: {elapsed}s | {task.get('started', '')[:16]}"
            )
        return "\n".join(lines)

    def get_status(self) -> str:
        """Get agent status."""
        return (
            f"🤖 Autonomous Agent Status:\n"
            f"  Running: {'Yes — ' + (self._current_task or '') if self._running_task else 'Idle'}\n"
            f"  Total tasks: {len(self._task_history)}\n"
            f"  Pipelines: {len(self._pipelines)}\n"
            f"  Max steps/task: {self._max_steps}"
        )
