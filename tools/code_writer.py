"""
JARVIS GOAT — Code Writer Tool
Generates code via Ollama and auto-types it into Notepad or creates files in VS Code.
"""

import asyncio
import os
import time
import re
from pathlib import Path
from typing import Optional

from utils.logger import logger
from utils.error_handler import handle_errors

try:
    import pyautogui
    pyautogui.FAILSAFE = True
    _PYAUTOGUI = True
except ImportError:
    _PYAUTOGUI = False


class CodeWriter:
    """Generates code and writes it to editors automatically."""

    def __init__(self, project_base: str = None):
        self.project_base = project_base or os.path.join(
            os.path.expanduser("~"), "Desktop", "JarvisProjects"
        )

    # ── Write code into Notepad ──────────────────────────────────
    @handle_errors(user_message="Code likhne mein problem aayi, Boss.")
    async def write_to_notepad(self, code: str) -> str:
        """Open Notepad and type the code into it."""
        if not _PYAUTOGUI:
            return "pyautogui install karo: pip install pyautogui"

        # Open Notepad via Start menu
        pyautogui.press('win')
        time.sleep(1)
        pyautogui.typewrite('notepad', interval=0.05)
        time.sleep(0.8)
        pyautogui.press('enter')
        time.sleep(1.5)  # Wait for Notepad to open

        # Type the code using pyperclip + paste (faster and supports Unicode)
        try:
            import pyperclip
            pyperclip.copy(code)
            pyautogui.hotkey('ctrl', 'v')
            logger.info(f"Code pasted into Notepad ({len(code)} chars)")
        except ImportError:
            # Fallback: type line by line (slower but no dependency)
            for line in code.split('\n'):
                pyautogui.typewrite(line, interval=0.01) if line.isascii() else None
                pyautogui.press('enter')
            logger.info(f"Code typed into Notepad ({len(code)} chars)")

        return f"Code Notepad mein likh diya, Boss! ({len(code)} characters)"

    # ── Write multi-file project to VS Code ──────────────────────
    @handle_errors(user_message="VS Code mein project banane mein problem, Boss.")
    async def write_to_vscode(self, project_name: str, files: dict) -> str:
        """
        Create a project folder, write files, and open in VS Code.

        Args:
            project_name: Name of the project folder
            files: Dict of {filename: code_content}
        """
        # Create project directory
        project_dir = os.path.join(self.project_base, project_name)
        os.makedirs(project_dir, exist_ok=True)

        # Write each file
        created_files = []
        for filename, content in files.items():
            file_path = os.path.join(project_dir, filename)
            # Create subdirectories if needed
            os.makedirs(os.path.dirname(file_path) if os.path.dirname(file_path) != project_dir else project_dir, exist_ok=True)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            created_files.append(filename)
            logger.info(f"Created file: {file_path}")

        # Open project in VS Code
        os.system(f'code "{project_dir}"')
        time.sleep(2)

        # Open each file in VS Code
        for filename in created_files:
            file_path = os.path.join(project_dir, filename)
            os.system(f'code "{file_path}"')
            time.sleep(0.5)

        file_list = ', '.join(created_files)
        logger.info(f"Project '{project_name}' created with files: {file_list}")
        return f"Project '{project_name}' bana diya VS Code mein! Files: {file_list}. Path: {project_dir}"

    # ── Parse code blocks from LLM response ──────────────────────
    @staticmethod
    def parse_code_from_response(response: str) -> dict:
        """
        Extract code blocks from LLM response.
        Returns dict of {filename: code} or {"code": full_code} for single blocks.
        """
        files = {}

        # Pattern: ```language or ```filename.ext followed by code
        pattern = r'```(\w+[\.\w]*)\s*\n(.*?)```'
        matches = re.findall(pattern, response, re.DOTALL)

        if not matches:
            # Try to find any code block
            simple = re.findall(r'```\s*\n?(.*?)```', response, re.DOTALL)
            if simple:
                return {"code.txt": simple[0].strip()}
            # No code blocks — treat entire response as code
            return {"code.txt": response.strip()}

        for label, code in matches:
            code = code.strip()
            # Determine filename from label
            if '.' in label:
                # Label is already a filename like "index.html"
                filename = label
            else:
                # Label is a language like "python", "html", "css", "javascript"
                ext_map = {
                    'python': '.py', 'py': '.py',
                    'html': '.html', 'htm': '.html',
                    'css': '.css',
                    'javascript': '.js', 'js': '.js',
                    'typescript': '.ts', 'ts': '.ts',
                    'java': '.java',
                    'cpp': '.cpp', 'c': '.c',
                    'json': '.json', 'xml': '.xml',
                    'yaml': '.yml', 'yml': '.yml',
                    'sql': '.sql',
                    'bash': '.sh', 'sh': '.sh',
                    'bat': '.bat', 'powershell': '.ps1',
                }
                ext = ext_map.get(label.lower(), f'.{label}')

                # Auto-name files
                if ext == '.html':
                    filename = 'index.html'
                elif ext == '.css':
                    filename = 'style.css'
                elif ext == '.js':
                    filename = 'script.js'
                elif ext == '.py':
                    filename = 'main.py'
                else:
                    filename = f'file{ext}'

                # Handle duplicates
                if filename in files:
                    base, extension = os.path.splitext(filename)
                    i = 2
                    while f"{base}_{i}{extension}" in files:
                        i += 1
                    filename = f"{base}_{i}{extension}"

            files[filename] = code

        return files

    # ── High-level: generate and write code ──────────────────────
    async def generate_and_write(
        self,
        ollama_client,
        description: str,
        target: str = "notepad",
        project_name: str = "my_project",
        language: str = None,
    ) -> str:
        """
        Ask Ollama to generate code, then write it to target editor.

        Args:
            ollama_client: OllamaClient instance
            description: What code to generate
            target: "notepad" or "vscode"
            language: Programming language hint
            project_name: Name for VS Code project folder
        """
        # Build code generation prompt
        lang_hint = f" in {language}" if language else ""
        if target == "vscode" and not language:
            lang_hint = ""  # Let LLM decide for multi-file

        prompt = (
            f"Generate the complete code{lang_hint} for: {description}\n\n"
            f"RULES:\n"
            f"- Write COMPLETE, WORKING code — not pseudocode or snippets.\n"
            f"- Use ```language markers for each code block.\n"
            f"- For multi-file projects, use separate code blocks with filenames like ```index.html, ```style.css, ```script.js\n"
            f"- Do NOT include any explanation — ONLY output the code blocks.\n"
            f"- Make the code production-quality with clean styling.\n"
        )

        logger.info(f"Generating code: {description}")

        # Get code from Ollama
        code_response = await ollama_client.generate(prompt)

        if not code_response:
            return "Code generate nahi ho paaya, Boss. Dobara try karo."

        # Parse the code
        files = self.parse_code_from_response(code_response)

        if not files:
            return "Code samajh nahi aaya LLM se. Dobara try karo."

        # Write to target
        if target == "notepad":
            # For notepad, combine all code into one
            all_code = ""
            for filename, code in files.items():
                if len(files) > 1:
                    all_code += f"/* ===== {filename} ===== */\n\n"
                all_code += code + "\n\n"
            return await self.write_to_notepad(all_code.strip())
        else:
            # VS Code — create project with separate files
            return await self.write_to_vscode(project_name, files)
