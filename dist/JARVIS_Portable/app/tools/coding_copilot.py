"""
JARVIS GOAT — Phase 14: Coding Copilot & Project Intelligence
Live code assistant, Git integration, project scaffolding, auto-deploy, code review.

Features:
  - Read/analyze active VS Code file
  - Bug detection, code explanation, optimization
  - Generate unit tests, documentation
  - Git operations (status, commit, push, branch, log, revert)
  - Project scaffolding (React, Python, Flask, Django)
  - Auto-run localhost servers
  - Docker image generation
  - AI code review with scoring
  - README generation
"""

import os
import sys
import json
import subprocess
import shutil
import hashlib
import re
from datetime import datetime
from pathlib import Path

from utils.logger import logger

# ── Constants ──
DATA_DIR = os.path.join("data", "coding")
os.makedirs(DATA_DIR, exist_ok=True)


class CodingCopilot:
    """Phase 14: Full coding assistant — reads files, runs git, scaffolds projects."""

    def __init__(self):
        self._last_file = None
        self._last_code = ""
        self._projects_dir = os.path.expanduser("~/Desktop")
        logger.info("💻 Coding Copilot initialized")

    # ══════════════════════════════════════════════════════════
    # ── FILE OPERATIONS ──
    # ══════════════════════════════════════════════════════════

    def read_file(self, filepath: str) -> str:
        """Read a file and return its contents."""
        filepath = os.path.expanduser(filepath)
        if not os.path.exists(filepath):
            return f"File nahi mila: {filepath}"
        try:
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            self._last_file = filepath
            self._last_code = content
            lines = content.split("\n")
            return f"📄 {os.path.basename(filepath)} ({len(lines)} lines):\n```\n{content[:3000]}\n```"
        except Exception as e:
            return f"File read error: {e}"

    def get_active_vscode_file(self) -> str:
        """Try to get the currently active VS Code file."""
        # Check VS Code recent files via storage.json
        vscode_storage = os.path.expanduser(
            "~/AppData/Roaming/Code/User/globalStorage/storage.json"
        )
        if os.path.exists(vscode_storage):
            try:
                with open(vscode_storage, "r", encoding="utf-8") as f:
                    data = json.load(f)
                # Try to find last opened file
                recent = data.get("lastKnownMenubarData", {})
                if recent:
                    return str(recent)
            except Exception:
                pass

        # Fallback: check VS Code recently opened
        recent_path = os.path.expanduser(
            "~/AppData/Roaming/Code/User/globalStorage/state.vscdb"
        )
        if os.path.exists(recent_path):
            return f"VS Code state DB found at: {recent_path}"

        return "VS Code active file detect nahi ho paya. File path do: 'is file mein bug dhundho: path/to/file.py'"

    # ══════════════════════════════════════════════════════════
    # ── CODE ANALYSIS (returns prompts for LLM) ──
    # ══════════════════════════════════════════════════════════

    def analyze_code(self, filepath: str, analysis_type: str = "bugs") -> str:
        """Read a file and prepare analysis context for LLM."""
        filepath = os.path.expanduser(filepath)
        if not os.path.exists(filepath):
            return f"File nahi mila: {filepath}"

        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            code = f.read()

        self._last_file = filepath
        self._last_code = code
        ext = os.path.splitext(filepath)[1]
        lang = self._detect_language(ext)

        if analysis_type == "bugs":
            return (
                f"📋 Bug Analysis for {os.path.basename(filepath)} ({lang}):\n"
                f"```{lang}\n{code[:4000]}\n```\n"
                "Main bugs/issues identify karo is code mein — line numbers ke saath."
            )
        elif analysis_type == "explain":
            return (
                f"📖 Code Explanation for {os.path.basename(filepath)} ({lang}):\n"
                f"```{lang}\n{code[:4000]}\n```\n"
                "Ye code line-by-line explain karo — Hinglish mein."
            )
        elif analysis_type == "optimize":
            return (
                f"⚡ Optimization for {os.path.basename(filepath)} ({lang}):\n"
                f"```{lang}\n{code[:4000]}\n```\n"
                "Is code ko optimize karo — better performance, cleaner structure."
            )
        elif analysis_type == "tests":
            return (
                f"🧪 Test Generation for {os.path.basename(filepath)} ({lang}):\n"
                f"```{lang}\n{code[:4000]}\n```\n"
                "Is code ke liye unit tests generate karo — comprehensive coverage."
            )
        elif analysis_type == "docs":
            return (
                f"📝 Documentation for {os.path.basename(filepath)} ({lang}):\n"
                f"```{lang}\n{code[:4000]}\n```\n"
                "Is code ke liye docstrings aur comments generate karo."
            )
        elif analysis_type == "review":
            return (
                f"🔍 Code Review for {os.path.basename(filepath)} ({lang}):\n"
                f"```{lang}\n{code[:4000]}\n```\n"
                "Professional code review karo:\n"
                "1. Severity rating (Critical/High/Medium/Low)\n"
                "2. Security issues (hardcoded passwords, injection risks)\n"
                "3. Performance suggestions\n"
                "4. Code quality score (1-10)\n"
                "5. Improvements list"
            )
        elif analysis_type == "security":
            return (
                f"🔒 Security Scan for {os.path.basename(filepath)} ({lang}):\n"
                f"```{lang}\n{code[:4000]}\n```\n"
                "Security vulnerabilities dhundho:\n"
                "- Hardcoded secrets/passwords\n"
                "- SQL injection\n"
                "- XSS vulnerabilities\n"
                "- Insecure dependencies\n"
                "- Input validation issues"
            )
        else:
            return f"Unknown analysis type: {analysis_type}"

    def rate_code(self, filepath: str) -> str:
        """Rate code quality 1-10."""
        filepath = os.path.expanduser(filepath)
        if not os.path.exists(filepath):
            return f"File nahi mila: {filepath}"

        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            code = f.read()

        ext = os.path.splitext(filepath)[1]
        lang = self._detect_language(ext)
        lines = len(code.split("\n"))
        
        # Basic heuristics score
        score = 7.0
        has_comments = code.count("#") + code.count("//") + code.count("/*")
        has_docstrings = code.count('"""') + code.count("'''")
        has_types = "def " in code and "->" in code
        has_error_handling = "try:" in code or "try {" in code
        long_lines = sum(1 for l in code.split("\n") if len(l) > 120)

        if has_comments > 5: score += 0.5
        if has_docstrings > 2: score += 0.5
        if has_types: score += 0.5
        if has_error_handling: score += 0.5
        if long_lines > lines * 0.3: score -= 1.0
        if lines > 500 and has_comments < 5: score -= 1.0

        score = max(1, min(10, score))

        return (
            f"📊 Code Rating for {os.path.basename(filepath)}:\n"
            f"   Language: {lang}\n"
            f"   Lines: {lines}\n"
            f"   Comments: {has_comments}\n"
            f"   Error handling: {'✅' if has_error_handling else '❌'}\n"
            f"   Type hints: {'✅' if has_types else '❌'}\n"
            f"   Score: {score:.1f}/10\n"
            f"```{lang}\n{code[:2000]}\n```\n"
            "AI se detailed review chahte ho to bolo: 'is file ka review karo'"
        )

    # ══════════════════════════════════════════════════════════
    # ── GIT OPERATIONS ──
    # ══════════════════════════════════════════════════════════

    def _run_git(self, args: list, cwd: str = None) -> str:
        """Run a git command and return output."""
        if cwd is None:
            cwd = self._find_git_root()
        if cwd is None:
            return "Git repository nahi mila. Pehle kisi project folder mein jaao."
        try:
            result = subprocess.run(
                ["git"] + args,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=30,
            )
            output = result.stdout.strip()
            if result.returncode != 0:
                error = result.stderr.strip()
                return f"Git error: {error}" if error else f"Git command failed (code {result.returncode})"
            return output if output else "Done ✅"
        except FileNotFoundError:
            return "Git install nahi hai. Install karo: https://git-scm.com"
        except subprocess.TimeoutExpired:
            return "Git command timeout ho gaya."
        except Exception as e:
            return f"Git error: {e}"

    def _find_git_root(self, start_path: str = None) -> str:
        """Find the nearest git repository root."""
        if start_path is None:
            # Try last file's directory, then CWD
            if self._last_file:
                start_path = os.path.dirname(self._last_file)
            else:
                start_path = os.getcwd()

        path = os.path.abspath(start_path)
        while True:
            if os.path.isdir(os.path.join(path, ".git")):
                return path
            parent = os.path.dirname(path)
            if parent == path:
                break
            path = parent
        return None

    def git_status(self, path: str = None) -> str:
        """Show git status."""
        cwd = path or self._find_git_root()
        if not cwd:
            return "Git repo nahi mila."
        status = self._run_git(["status", "--short"], cwd)
        branch = self._run_git(["branch", "--show-current"], cwd)
        return f"📂 Branch: {branch}\n\n📋 Status:\n{status if status != 'Done ✅' else 'Clean — no changes'}"

    def git_commit(self, message: str, path: str = None) -> str:
        """Stage all changes and commit."""
        cwd = path or self._find_git_root()
        if not cwd:
            return "Git repo nahi mila."
        self._run_git(["add", "-A"], cwd)
        result = self._run_git(["commit", "-m", message], cwd)
        return f"✅ Committed: \"{message}\"\n{result}"

    def git_push(self, path: str = None) -> str:
        """Push to remote."""
        cwd = path or self._find_git_root()
        if not cwd:
            return "Git repo nahi mila."
        result = self._run_git(["push"], cwd)
        return f"🚀 Pushed!\n{result}"

    def git_pull(self, path: str = None) -> str:
        """Pull from remote."""
        cwd = path or self._find_git_root()
        result = self._run_git(["pull"], cwd)
        return f"📥 Pulled!\n{result}"

    def git_log(self, count: int = 5, path: str = None) -> str:
        """Show recent commits."""
        cwd = path or self._find_git_root()
        if not cwd:
            return "Git repo nahi mila."
        result = self._run_git(
            ["log", f"-{count}", "--oneline", "--graph", "--decorate"], cwd
        )
        return f"📜 Last {count} commits:\n{result}"

    def git_branch(self, name: str = None, path: str = None) -> str:
        """Create and switch to new branch, or list branches."""
        cwd = path or self._find_git_root()
        if not cwd:
            return "Git repo nahi mila."
        if name:
            self._run_git(["checkout", "-b", name], cwd)
            return f"🌿 New branch: {name}"
        else:
            result = self._run_git(["branch", "-a"], cwd)
            return f"🌿 Branches:\n{result}"

    def git_stash(self, path: str = None) -> str:
        """Stash current changes."""
        cwd = path or self._find_git_root()
        result = self._run_git(["stash"], cwd)
        return f"📦 Changes stashed!\n{result}"

    def git_diff(self, path: str = None) -> str:
        """Show diff of changes."""
        cwd = path or self._find_git_root()
        result = self._run_git(["diff", "--stat"], cwd)
        return f"📊 Changes:\n{result}"

    # ══════════════════════════════════════════════════════════
    # ── PROJECT SCAFFOLDING ──
    # ══════════════════════════════════════════════════════════

    def scaffold_project(self, project_type: str, name: str) -> str:
        """Create a new project with full boilerplate."""
        project_dir = os.path.join(self._projects_dir, name)

        if os.path.exists(project_dir):
            return f"❌ Folder already exists: {project_dir}"

        try:
            if project_type == "react":
                return self._scaffold_react(name, project_dir)
            elif project_type == "python":
                return self._scaffold_python(name, project_dir)
            elif project_type == "flask":
                return self._scaffold_flask(name, project_dir)
            elif project_type == "django":
                return self._scaffold_django(name, project_dir)
            elif project_type == "node":
                return self._scaffold_node(name, project_dir)
            elif project_type == "html":
                return self._scaffold_html(name, project_dir)
            else:
                return f"Unknown project type: {project_type}. Supported: react, python, flask, django, node, html"
        except Exception as e:
            return f"Scaffolding error: {e}"

    def _scaffold_react(self, name: str, path: str) -> str:
        """Create React + Vite project."""
        try:
            result = subprocess.run(
                ["npx", "-y", "create-vite@latest", name, "--", "--template", "react"],
                cwd=self._projects_dir,
                capture_output=True, text=True, timeout=120,
            )
            if result.returncode == 0:
                return f"⚛️ React project created: {path}\nRun: cd {name} && npm install && npm run dev"
            return f"Error: {result.stderr[:500]}"
        except Exception as e:
            return f"React scaffold failed: {e}"

    def _scaffold_python(self, name: str, path: str) -> str:
        """Create Python project with structure."""
        os.makedirs(path)
        os.makedirs(os.path.join(path, "src"))
        os.makedirs(os.path.join(path, "tests"))
        os.makedirs(os.path.join(path, "data"))

        # Main file
        with open(os.path.join(path, "src", "main.py"), "w") as f:
            f.write(f'"""\n{name} — Main Entry Point\n"""\n\ndef main():\n    print("Hello from {name}!")\n\nif __name__ == "__main__":\n    main()\n')

        # Requirements
        with open(os.path.join(path, "requirements.txt"), "w") as f:
            f.write("# Add dependencies here\n")

        # .gitignore
        with open(os.path.join(path, ".gitignore"), "w") as f:
            f.write("__pycache__/\n*.pyc\n.env\nvenv/\n.vscode/\n*.egg-info/\ndist/\nbuild/\n")

        # README
        with open(os.path.join(path, "README.md"), "w") as f:
            f.write(f"# {name}\n\n## Setup\n```bash\npython -m venv venv\nvenv\\Scripts\\activate\npip install -r requirements.txt\npython src/main.py\n```\n")

        # Init git
        subprocess.run(["git", "init"], cwd=path, capture_output=True)

        return f"🐍 Python project created: {path}\n  src/main.py, tests/, requirements.txt, .gitignore, README.md"

    def _scaffold_flask(self, name: str, path: str) -> str:
        """Create Flask API project."""
        os.makedirs(path)
        os.makedirs(os.path.join(path, "templates"))
        os.makedirs(os.path.join(path, "static"))

        with open(os.path.join(path, "app.py"), "w") as f:
            f.write(f'''"""
{name} — Flask API
"""
from flask import Flask, jsonify, request

app = Flask(__name__)

@app.route("/")
def index():
    return jsonify({{"message": "Welcome to {name} API!", "status": "online"}})

@app.route("/api/health")
def health():
    return jsonify({{"status": "healthy"}})

@app.route("/api/data", methods=["GET", "POST"])
def data():
    if request.method == "POST":
        body = request.get_json()
        return jsonify({{"received": body}}), 201
    return jsonify({{"data": []}})

if __name__ == "__main__":
    app.run(debug=True, port=5000)
''')

        with open(os.path.join(path, "requirements.txt"), "w") as f:
            f.write("flask\nflask-cors\ngunicorn\n")

        with open(os.path.join(path, ".gitignore"), "w") as f:
            f.write("__pycache__/\n*.pyc\n.env\nvenv/\n")

        with open(os.path.join(path, "README.md"), "w") as f:
            f.write(f"# {name}\n\nFlask REST API\n\n## Run\n```bash\npip install -r requirements.txt\npython app.py\n```\n")

        subprocess.run(["git", "init"], cwd=path, capture_output=True)
        return f"🌶️ Flask project created: {path}\n  app.py, templates/, static/, requirements.txt"

    def _scaffold_django(self, name: str, path: str) -> str:
        """Create Django project."""
        try:
            result = subprocess.run(
                ["django-admin", "startproject", name],
                cwd=self._projects_dir,
                capture_output=True, text=True, timeout=60,
            )
            if result.returncode == 0:
                return f"🎯 Django project created: {path}\nRun: cd {name} && python manage.py runserver"
            return f"Django scaffold failed. Install: pip install django\n{result.stderr[:300]}"
        except FileNotFoundError:
            return "django-admin not found. Install: pip install django"

    def _scaffold_node(self, name: str, path: str) -> str:
        """Create Node.js project."""
        os.makedirs(path)

        pkg = {
            "name": name,
            "version": "1.0.0",
            "description": f"{name} project",
            "main": "index.js",
            "scripts": {
                "start": "node index.js",
                "dev": "nodemon index.js"
            },
        }
        with open(os.path.join(path, "package.json"), "w") as f:
            json.dump(pkg, f, indent=2)

        with open(os.path.join(path, "index.js"), "w") as f:
            f.write(f'// {name}\nconsole.log("Hello from {name}!");\n')

        with open(os.path.join(path, ".gitignore"), "w") as f:
            f.write("node_modules/\n.env\n")

        subprocess.run(["git", "init"], cwd=path, capture_output=True)
        return f"📦 Node.js project created: {path}\nRun: cd {name} && npm install && npm start"

    def _scaffold_html(self, name: str, path: str) -> str:
        """Create HTML/CSS/JS project."""
        os.makedirs(path)
        os.makedirs(os.path.join(path, "css"))
        os.makedirs(os.path.join(path, "js"))
        os.makedirs(os.path.join(path, "assets"))

        with open(os.path.join(path, "index.html"), "w") as f:
            f.write(f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{name}</title>
    <link rel="stylesheet" href="css/style.css">
</head>
<body>
    <h1>{name}</h1>
    <script src="js/main.js"></script>
</body>
</html>
''')

        with open(os.path.join(path, "css", "style.css"), "w") as f:
            f.write("* { margin: 0; padding: 0; box-sizing: border-box; }\nbody { font-family: sans-serif; background: #0a0a0a; color: #e0e0e0; display: flex; justify-content: center; align-items: center; min-height: 100vh; }\n")

        with open(os.path.join(path, "js", "main.js"), "w") as f:
            f.write(f'// {name}\nconsole.log("{name} loaded!");\n')

        return f"🌐 HTML project created: {path}\n  index.html, css/style.css, js/main.js"

    # ══════════════════════════════════════════════════════════
    # ── AUTO-RUN & DEPLOY ──
    # ══════════════════════════════════════════════════════════

    def run_project(self, path: str = None) -> str:
        """Detect project type and run it."""
        path = os.path.expanduser(path) if path else os.getcwd()
        if not os.path.isdir(path):
            return f"Folder nahi mila: {path}"

        files = os.listdir(path)

        # Detect project type
        if "package.json" in files:
            # Node.js project
            try:
                subprocess.Popen(
                    ["cmd", "/c", "start", "cmd", "/k", "npm run dev"],
                    cwd=path, shell=True,
                )
                return f"🚀 Node project started: {path}\nnpm run dev running in new terminal"
            except Exception as e:
                return f"Run failed: {e}"

        elif "requirements.txt" in files or "setup.py" in files:
            # Python project
            main_files = ["app.py", "main.py", "run.py", "manage.py", "src/main.py"]
            for mf in main_files:
                if os.path.exists(os.path.join(path, mf)):
                    try:
                        subprocess.Popen(
                            ["cmd", "/c", "start", "cmd", "/k", f"python {mf}"],
                            cwd=path, shell=True,
                        )
                        return f"🐍 Python project started: python {mf}\nRunning in new terminal"
                    except Exception as e:
                        return f"Run failed: {e}"
            return "Python project mila but main file nahi mila (app.py / main.py)"

        elif "index.html" in files:
            # Static HTML — open in browser
            html_path = os.path.join(path, "index.html")
            os.startfile(html_path)
            return f"🌐 Opened {html_path} in browser"

        return "Project type detect nahi hua. package.json, requirements.txt, ya index.html chahiye."

    def generate_dockerfile(self, path: str = None) -> str:
        """Generate a Dockerfile for the project."""
        path = os.path.expanduser(path) if path else os.getcwd()
        files = os.listdir(path) if os.path.isdir(path) else []

        if "package.json" in files:
            dockerfile = """FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
EXPOSE 3000
CMD ["npm", "start"]
"""
        elif "requirements.txt" in files:
            dockerfile = """FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
"""
        else:
            return "Project type detect nahi hua for Dockerfile."

        docker_path = os.path.join(path, "Dockerfile")
        with open(docker_path, "w") as f:
            f.write(dockerfile)

        # Also create .dockerignore
        ignore_path = os.path.join(path, ".dockerignore")
        with open(ignore_path, "w") as f:
            f.write("node_modules\n__pycache__\n.git\n.env\nvenv\n*.pyc\n")

        return f"🐳 Dockerfile created: {docker_path}\n\nBuild: docker build -t myapp .\nRun: docker run -p 3000:3000 myapp"

    def generate_readme(self, path: str = None) -> str:
        """Generate README.md from project analysis."""
        path = os.path.expanduser(path) if path else os.getcwd()
        if not os.path.isdir(path):
            return f"Folder nahi mila: {path}"

        name = os.path.basename(path)
        files = os.listdir(path)
        
        # Detect tech stack
        tech = []
        if "package.json" in files:
            tech.append("Node.js")
            try:
                with open(os.path.join(path, "package.json"), "r") as f:
                    pkg = json.load(f)
                deps = pkg.get("dependencies", {})
                if "react" in deps: tech.append("React")
                if "express" in deps: tech.append("Express")
                if "next" in deps: tech.append("Next.js")
                if "vue" in deps: tech.append("Vue.js")
            except Exception:
                pass
        if "requirements.txt" in files:
            tech.append("Python")
            try:
                with open(os.path.join(path, "requirements.txt"), "r") as f:
                    reqs = f.read().lower()
                if "flask" in reqs: tech.append("Flask")
                if "django" in reqs: tech.append("Django")
                if "fastapi" in reqs: tech.append("FastAPI")
            except Exception:
                pass
        if "Dockerfile" in files: tech.append("Docker")

        # Count files
        total_files = 0
        total_lines = 0
        code_exts = {".py", ".js", ".ts", ".jsx", ".tsx", ".html", ".css", ".java", ".cpp", ".c"}
        for root, dirs, fls in os.walk(path):
            dirs[:] = [d for d in dirs if d not in {"node_modules", "__pycache__", ".git", "venv", ".venv"}]
            for fl in fls:
                ext = os.path.splitext(fl)[1]
                if ext in code_exts:
                    total_files += 1
                    try:
                        with open(os.path.join(root, fl), "r", encoding="utf-8", errors="ignore") as fp:
                            total_lines += len(fp.readlines())
                    except Exception:
                        pass

        tech_str = ", ".join(tech) if tech else "Unknown"
        
        readme = f"""# {name}

## Overview
{name} project built with {tech_str}.

## Tech Stack
{chr(10).join(f'- {t}' for t in tech)}

## Project Stats
- **Files:** {total_files} source files
- **Lines:** {total_lines:,} lines of code

## Getting Started

### Prerequisites
"""
        if "package.json" in files:
            readme += "- Node.js (v18+)\n- npm\n\n### Installation\n```bash\nnpm install\nnpm run dev\n```\n"
        elif "requirements.txt" in files:
            readme += "- Python 3.11+\n\n### Installation\n```bash\npip install -r requirements.txt\npython app.py\n```\n"

        readme += f"\n## License\nMIT\n\n---\n*Generated by JARVIS GOAT — {datetime.now().strftime('%Y-%m-%d')}*\n"

        readme_path = os.path.join(path, "README.md")
        with open(readme_path, "w", encoding="utf-8") as f:
            f.write(readme)

        return f"📄 README.md generated: {readme_path}\n\nTech: {tech_str}\nFiles: {total_files}, Lines: {total_lines:,}"

    # ══════════════════════════════════════════════════════════
    # ── CODE GENERATION ──
    # ══════════════════════════════════════════════════════════

    def generate_function(self, description: str, language: str = "python") -> str:
        """Prepare a code generation prompt for LLM."""
        return (
            f"💻 Generate a {language} function:\n"
            f"Description: {description}\n"
            f"Include: type hints, docstring, error handling.\n"
            f"Language: {language}"
        )

    # ══════════════════════════════════════════════════════════
    # ── HELPERS ──
    # ══════════════════════════════════════════════════════════

    def _detect_language(self, ext: str) -> str:
        """Detect programming language from extension."""
        lang_map = {
            ".py": "python", ".js": "javascript", ".ts": "typescript",
            ".jsx": "jsx", ".tsx": "tsx", ".java": "java",
            ".cpp": "cpp", ".c": "c", ".cs": "csharp",
            ".html": "html", ".css": "css", ".json": "json",
            ".go": "go", ".rs": "rust", ".rb": "ruby",
            ".php": "php", ".swift": "swift", ".kt": "kotlin",
            ".sql": "sql", ".sh": "bash", ".yaml": "yaml",
            ".yml": "yaml", ".md": "markdown", ".xml": "xml",
        }
        return lang_map.get(ext.lower(), "text")

    def project_info(self, path: str = None) -> str:
        """Get project summary info."""
        path = os.path.expanduser(path) if path else os.getcwd()
        if not os.path.isdir(path):
            return f"Folder nahi mila: {path}"

        name = os.path.basename(path)
        files = os.listdir(path)
        
        info_parts = [f"📁 Project: {name}", f"   Path: {path}"]

        # Detect type
        if "package.json" in files:
            info_parts.append("   Type: Node.js")
            try:
                with open(os.path.join(path, "package.json"), "r") as f:
                    pkg = json.load(f)
                info_parts.append(f"   Version: {pkg.get('version', '?')}")
                deps = list(pkg.get("dependencies", {}).keys())[:10]
                if deps:
                    info_parts.append(f"   Deps: {', '.join(deps)}")
            except Exception:
                pass
        elif "requirements.txt" in files:
            info_parts.append("   Type: Python")
        elif "Cargo.toml" in files:
            info_parts.append("   Type: Rust")
        elif "go.mod" in files:
            info_parts.append("   Type: Go")

        # Git info
        if ".git" in files:
            branch = self._run_git(["branch", "--show-current"], path)
            info_parts.append(f"   Git branch: {branch}")

        # File count
        count = sum(1 for f in files if os.path.isfile(os.path.join(path, f)))
        dirs = sum(1 for f in files if os.path.isdir(os.path.join(path, f)) and not f.startswith("."))
        info_parts.append(f"   Files: {count}, Folders: {dirs}")

        return "\n".join(info_parts)
