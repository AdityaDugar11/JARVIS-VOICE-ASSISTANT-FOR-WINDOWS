"""
JARVIS GOAT — Phase 7: Presentation Maker
Generates .pptx presentation files using python-pptx based on LLM output.
"""

import os
import json
import re
from typing import Optional

from utils.logger import logger
from utils.error_handler import handle_errors

try:
    from pptx import Presentation
    from pptx.util import Inches, Pt
    from pptx.dml.color import RGBColor
    from pptx.enum.text import PP_ALIGN
    _PPTX_AVAILABLE = True
except ImportError:
    _PPTX_AVAILABLE = False


class PresentationMaker:
    """Generates PowerPoint (.pptx) files using python-pptx."""

    def __init__(self, base_dir: str = None):
        self.base_dir = base_dir or os.path.join(
            os.path.expanduser("~"), "Desktop", "JarvisPresentations"
        )
        os.makedirs(self.base_dir, exist_ok=True)

    @handle_errors(user_message="Presentation banane mein problem aayi, Boss.")
    async def create_presentation(self, ollama_client, topic: str, num_slides: int = 5, theme: str = "light") -> str:
        """
        Create a presentation from an LLM-generated JSON outline.
        """
        if not _PPTX_AVAILABLE:
            return "python-pptx install nahi hai. Please run: pip install python-pptx"

        logger.info(f"Generating {num_slides}-slide presentation on: {topic} Theme: {theme}")
        
        prompt = (
            f"Generate a {num_slides}-slide presentation outline on the topic: '{topic}'.\n\n"
            f"You MUST return the presentation outline strictly as a JSON object, and ONLY JSON.\n"
            f"Format:\n"
            "```json\n"
            "{\n"
            "  \"title\": \"Main Presentation Title\",\n"
            "  \"slides\": [\n"
            "    {\n"
            "      \"layout\": \"title_slide\",\n"
            "      \"title\": \"Slide Title\",\n"
            "      \"content\": \"Subtitle or Author name\"\n"
            "    },\n"
            "    {\n"
            "      \"layout\": \"bullets\",\n"
            "      \"title\": \"Details Slide\",\n"
            "      \"content\": [\"Point 1\", \"Point 2\", \"Point 3\"]\n"
            "    }\n"
            "  ]\n"
            "}\n"
            "```\n"
            f"Do not include any explanation or extra text outside the JSON block."
        )

        # Get JSON from Ollama
        response_text = await ollama_client.generate(prompt)
        
        # Parse JSON
        match = re.search(r'```json\s*(.*?)\s*```', response_text, re.DOTALL)
        if match:
            json_str = match.group(1)
        else:
            json_str = response_text
            # Attempt to clean up if it's not wrapped in markdown
            json_str = json_str[json_str.find("{"):json_str.rfind("}")+1]
            
        try:
            presentation_data = json.loads(json_str)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse presentation JSON: {e}")
            return "LLM ne sahi format mein data nahi diya, Boss."

        # Create PPTX
        safe_title = "".join(c if c.isalnum() else "_" for c in presentation_data.get("title", topic)[:30])
        filename = f"{safe_title}.pptx"
        filepath = os.path.join(self.base_dir, filename)

        prs = Presentation()

        for slide_data in presentation_data.get("slides", []):
            layout_type = slide_data.get("layout", "bullets")
            if layout_type == "title_slide" or not prs.slides:
                slide_layout = prs.slide_layouts[0] # 0 is title slide
            else:
                slide_layout = prs.slide_layouts[1] # 1 is Title and Content
                
            slide = prs.slides.add_slide(slide_layout)

            # Apply background color
            background = slide.background
            fill = background.fill
            fill.solid()
            is_dark_theme = theme.lower() in ["dark", "black"]
            fill.fore_color.rgb = RGBColor(30, 30, 30) if is_dark_theme else RGBColor(255, 255, 255)

            # Title
            if slide.shapes.title:
                slide.shapes.title.text = slide_data.get("title", "Slide")

            # Content
            if len(slide.placeholders) > 1:
                content_placeholder = slide.placeholders[1]
                content = slide_data.get("content", "")
                
                if isinstance(content, list):
                    content_placeholder.text = "\\n".join(str(c) for c in content)
                else:
                    content_placeholder.text = str(content)

        prs.save(filepath)
        
        # Open the generated file
        try:
            os.startfile(filepath)
        except Exception as e:
            logger.error(f"Cannot open pptx: {e}")
        
        return f"Presentation '{presentation_data.get('title', topic)}' bana di aur open kar di, Boss! Path: {filepath}"

    # ══════════════════════════════════════════════════════════
    # ── PROJECT-BASED PRESENTATION ──
    # ══════════════════════════════════════════════════════════

    def _find_project(self, name: str) -> str:
        """Find project folder by name on Desktop/Documents/Downloads."""
        if os.path.isdir(name):
            return name

        search_dirs = [
            os.path.expanduser("~/Desktop"),
            os.path.expanduser("~/Documents"),
            os.path.expanduser("~/Downloads"),
            os.path.expanduser("~/OneDrive/Desktop"),
            os.path.expanduser("~/OneDrive/Documents"),
        ]

        for d in search_dirs:
            if not os.path.isdir(d):
                continue
            candidate = os.path.join(d, name)
            if os.path.isdir(candidate):
                return candidate
            # Fuzzy match
            import glob
            matches = glob.glob(os.path.join(d, f"*{name}*"))
            for m in matches:
                if os.path.isdir(m):
                    return m
        return ""

    def _analyze_project(self, project_dir: str) -> dict:
        """Deep-analyze a project folder — structure, code, deps, README."""
        analysis = {
            "name": os.path.basename(project_dir),
            "path": project_dir,
            "files": [],
            "languages": {},
            "structure": [],
            "readme": "",
            "dependencies": [],
            "total_files": 0,
            "total_lines": 0,
            "key_files": [],
            "code_snippets": [],
        }

        # Language detection by extension
        lang_map = {
            ".py": "Python", ".js": "JavaScript", ".jsx": "React JSX",
            ".ts": "TypeScript", ".tsx": "React TSX", ".java": "Java",
            ".cpp": "C++", ".c": "C", ".cs": "C#", ".go": "Go",
            ".rs": "Rust", ".rb": "Ruby", ".php": "PHP", ".swift": "Swift",
            ".kt": "Kotlin", ".html": "HTML", ".css": "CSS",
            ".sql": "SQL", ".r": "R", ".dart": "Dart",
        }

        skip_dirs = {".git", "node_modules", "__pycache__", ".venv", "venv",
                     "env", ".env", "dist", "build", ".next", ".idea", ".vscode"}

        for root, dirs, files in os.walk(project_dir):
            # Skip unwanted directories
            dirs[:] = [d for d in dirs if d not in skip_dirs]
            rel_root = os.path.relpath(root, project_dir)

            for f in files:
                filepath = os.path.join(root, f)
                rel_path = os.path.relpath(filepath, project_dir)
                ext = os.path.splitext(f)[1].lower()

                analysis["total_files"] += 1
                analysis["structure"].append(rel_path)

                # Track languages
                if ext in lang_map:
                    lang = lang_map[ext]
                    analysis["languages"][lang] = analysis["languages"].get(lang, 0) + 1

                # Read important files
                if f.lower() in ["readme.md", "readme.txt", "readme"]:
                    try:
                        with open(filepath, "r", encoding="utf-8", errors="ignore") as fh:
                            analysis["readme"] = fh.read()[:3000]
                    except Exception:
                        pass

                # Dependencies
                if f in ["requirements.txt", "package.json", "Pipfile",
                         "Cargo.toml", "pom.xml", "build.gradle", "go.mod"]:
                    try:
                        with open(filepath, "r", encoding="utf-8", errors="ignore") as fh:
                            content = fh.read()[:2000]
                            analysis["dependencies"].append({"file": f, "content": content})
                    except Exception:
                        pass

                # Key source files (first 5 with code)
                if ext in lang_map and len(analysis["key_files"]) < 8:
                    try:
                        with open(filepath, "r", encoding="utf-8", errors="ignore") as fh:
                            lines = fh.readlines()
                            analysis["total_lines"] += len(lines)
                            analysis["key_files"].append({
                                "path": rel_path,
                                "lines": len(lines),
                                "lang": lang_map[ext],
                            })
                            # Grab a 15-line snippet from the start
                            if len(analysis["code_snippets"]) < 3:
                                snippet = "".join(lines[:15]).strip()
                                if snippet:
                                    analysis["code_snippets"].append({
                                        "file": rel_path,
                                        "code": snippet,
                                        "lang": lang_map[ext],
                                    })
                    except Exception:
                        pass

        return analysis

    @handle_errors(user_message="Project presentation banane mein problem, Boss.")
    async def create_project_presentation(
        self, ollama_client, project_name: str,
        num_slides: int = 10, theme: str = "dark"
    ) -> str:
        """
        Analyze a project folder and create a professional presentation.
        
        Args:
            ollama_client: OllamaClient for LLM generation
            project_name: Folder name or path of the project
            num_slides: Number of slides (default 10)
            theme: "dark" or "light"
        """
        if not _PPTX_AVAILABLE:
            return "python-pptx install nahi hai. Run: pip install python-pptx"

        # Find project
        project_dir = self._find_project(project_name)
        if not project_dir:
            return f"❌ Project folder nahi mila: '{project_name}'. Desktop/Documents mein check karo."

        logger.info(f"Analyzing project: {project_dir}")

        # Analyze project
        analysis = self._analyze_project(project_dir)

        if analysis["total_files"] == 0:
            return f"❌ Project folder empty hai: {project_dir}"

        # Build analysis summary for LLM
        lang_summary = ", ".join(f"{lang}({count} files)" for lang, count in
                                  sorted(analysis["languages"].items(), key=lambda x: -x[1]))

        deps_text = ""
        for dep in analysis["dependencies"][:2]:
            deps_text += f"\n--- {dep['file']} ---\n{dep['content'][:800]}\n"

        structure_text = "\n".join(analysis["structure"][:40])

        key_files_text = "\n".join(
            f"  {kf['path']} ({kf['lines']} lines, {kf['lang']})"
            for kf in analysis["key_files"]
        )

        snippets_text = ""
        for snip in analysis["code_snippets"]:
            snippets_text += f"\n--- {snip['file']} ({snip['lang']}) ---\n{snip['code']}\n"

        readme_text = analysis["readme"][:2000] if analysis["readme"] else "No README found"

        # LLM prompt
        prompt = f"""Analyze this software project and generate a professional {num_slides}-slide presentation.

PROJECT NAME: {analysis['name']}
TOTAL FILES: {analysis['total_files']}
TOTAL CODE LINES: {analysis['total_lines']}
LANGUAGES: {lang_summary}

FILE STRUCTURE:
{structure_text}

KEY SOURCE FILES:
{key_files_text}

README:
{readme_text}

DEPENDENCIES:
{deps_text}

CODE SNIPPETS:
{snippets_text}

Generate a PROFESSIONAL PRESENTATION with these slides:
1. Title Slide — project name, tagline, author
2. Problem Statement — what problem this project solves
3. Project Overview — summary of what the project does
4. Architecture/System Design — how components connect
5. Tech Stack — languages, frameworks, tools used
6. Key Features — main features with descriptions
7. Code Highlights — interesting code patterns or logic
8. Challenges & Solutions — problems faced and how solved
9. Future Scope — what can be added next
10. Thank You / Q&A slide

Return STRICTLY as JSON:
```json
{{
  "title": "Presentation Title",
  "slides": [
    {{
      "layout": "title_slide",
      "title": "Project Name",
      "content": "Subtitle or tagline"
    }},
    {{
      "layout": "bullets",
      "title": "Slide Title",
      "content": ["Bullet 1", "Bullet 2", "Bullet 3", "Bullet 4"]
    }}
  ]
}}
```
Make the content detailed and professional. Each bullet should be a complete sentence.
NO text outside the JSON block."""

        logger.info("Generating project presentation via LLM...")
        response_text = await ollama_client.generate(prompt)

        # Parse JSON
        match = re.search(r'```json\s*(.*?)\s*```', response_text, re.DOTALL)
        if match:
            json_str = match.group(1)
        else:
            json_str = response_text
            json_str = json_str[json_str.find("{"):json_str.rfind("}")+1]

        try:
            presentation_data = json.loads(json_str)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse project presentation JSON: {e}")
            return "LLM ne sahi format nahi diya, Boss. Dobara try karo."

        # Create PPTX with enhanced styling
        safe_title = "".join(c if c.isalnum() else "_" for c in analysis["name"][:30])
        filename = f"{safe_title}_presentation.pptx"
        filepath = os.path.join(self.base_dir, filename)

        prs = Presentation()
        prs.slide_width = Inches(13.33)
        prs.slide_height = Inches(7.5)

        is_dark = theme.lower() in ["dark", "black"]
        bg_color = RGBColor(20, 20, 30) if is_dark else RGBColor(255, 255, 255)
        title_color = RGBColor(0, 212, 255) if is_dark else RGBColor(30, 30, 100)
        text_color = RGBColor(220, 220, 220) if is_dark else RGBColor(40, 40, 40)
        accent_color = RGBColor(100, 255, 218) if is_dark else RGBColor(67, 97, 238)

        for idx, slide_data in enumerate(presentation_data.get("slides", [])):
            layout_type = slide_data.get("layout", "bullets")

            if layout_type == "title_slide":
                slide_layout = prs.slide_layouts[6]  # Blank for custom
            else:
                slide_layout = prs.slide_layouts[6]  # Blank for custom

            slide = prs.slides.add_slide(slide_layout)

            # Background
            background = slide.background
            fill = background.fill
            fill.solid()
            fill.fore_color.rgb = bg_color

            slide_title = slide_data.get("title", "Slide")
            content = slide_data.get("content", "")

            if layout_type == "title_slide":
                # Title slide — centered, big text
                from pptx.util import Emu
                txBox = slide.shapes.add_textbox(
                    Inches(1), Inches(2), Inches(11.33), Inches(2)
                )
                tf = txBox.text_frame
                tf.word_wrap = True
                p = tf.paragraphs[0]
                p.text = slide_title
                p.font.size = Pt(54)
                p.font.bold = True
                p.font.color.rgb = title_color
                p.alignment = PP_ALIGN.CENTER

                # Subtitle
                if content:
                    p2 = tf.add_paragraph()
                    p2.text = str(content) if isinstance(content, str) else ", ".join(content)
                    p2.font.size = Pt(24)
                    p2.font.color.rgb = text_color
                    p2.alignment = PP_ALIGN.CENTER

                # Project info bar
                info_box = slide.shapes.add_textbox(
                    Inches(2), Inches(5.5), Inches(9.33), Inches(0.8)
                )
                itf = info_box.text_frame
                ip = itf.paragraphs[0]
                ip.text = f"{analysis['total_files']} files  |  {analysis['total_lines']} lines  |  {lang_summary}"
                ip.font.size = Pt(14)
                ip.font.color.rgb = accent_color
                ip.alignment = PP_ALIGN.CENTER

            else:
                # Content slide
                # Title
                title_box = slide.shapes.add_textbox(
                    Inches(0.8), Inches(0.4), Inches(11.73), Inches(1)
                )
                ttf = title_box.text_frame
                tp = ttf.paragraphs[0]
                tp.text = slide_title
                tp.font.size = Pt(36)
                tp.font.bold = True
                tp.font.color.rgb = title_color

                # Accent line
                from pptx.util import Emu
                line = slide.shapes.add_shape(
                    1,  # Rectangle
                    Inches(0.8), Inches(1.3), Inches(2), Inches(0.05)
                )
                line.fill.solid()
                line.fill.fore_color.rgb = accent_color
                line.line.fill.background()

                # Content
                content_box = slide.shapes.add_textbox(
                    Inches(0.8), Inches(1.6), Inches(11.73), Inches(5.4)
                )
                ctf = content_box.text_frame
                ctf.word_wrap = True

                if isinstance(content, list):
                    for i, bullet in enumerate(content):
                        if i == 0:
                            p = ctf.paragraphs[0]
                        else:
                            p = ctf.add_paragraph()
                        p.text = f"▸  {bullet}"
                        p.font.size = Pt(20)
                        p.font.color.rgb = text_color
                        p.space_after = Pt(10)
                else:
                    p = ctf.paragraphs[0]
                    p.text = str(content)
                    p.font.size = Pt(20)
                    p.font.color.rgb = text_color

                # Slide number
                num_box = slide.shapes.add_textbox(
                    Inches(12), Inches(7), Inches(1), Inches(0.4)
                )
                np = num_box.text_frame.paragraphs[0]
                np.text = str(idx + 1)
                np.font.size = Pt(12)
                np.font.color.rgb = RGBColor(100, 100, 100)
                np.alignment = PP_ALIGN.RIGHT

        prs.save(filepath)

        # Open the file
        try:
            os.startfile(filepath)
        except Exception as e:
            logger.error(f"Cannot open pptx: {e}")

        return (
            f"✅ Project presentation bana di, Boss!\n"
            f"📂 Project: {analysis['name']}\n"
            f"📊 {len(presentation_data.get('slides', []))} slides generated\n"
            f"📁 {analysis['total_files']} files analyzed, {analysis['total_lines']} lines of code\n"
            f"🔧 Tech: {lang_summary}\n"
            f"📄 Path: {filepath}"
        )
