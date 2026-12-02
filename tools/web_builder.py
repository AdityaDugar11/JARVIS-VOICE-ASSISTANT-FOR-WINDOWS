"""
JARVIS GOAT — Phase 7: Full-Stack Web Builder
Generates complete, production-quality websites with auto-design,
color palettes, fonts, and responsive layouts.
Deploys to localhost for instant preview.
"""

import asyncio
import json
import os
import random
import subprocess
import time
from pathlib import Path
from typing import Optional

from utils.logger import logger
from utils.error_handler import handle_errors


# ── Design Presets ─────────────────────────────────────────────
COLOR_PALETTES = {
    "modern_dark": {
        "name": "Modern Dark",
        "bg": "#0f0f0f", "bg2": "#1a1a2e",
        "text": "#e0e0e0", "text2": "#a0a0a0",
        "primary": "#00d4ff", "secondary": "#7b2ff7",
        "accent": "#ff6b6b", "gradient": "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
    },
    "ocean_blue": {
        "name": "Ocean Blue",
        "bg": "#0a1628", "bg2": "#112240",
        "text": "#ccd6f6", "text2": "#8892b0",
        "primary": "#64ffda", "secondary": "#57cbff",
        "accent": "#ff7597", "gradient": "linear-gradient(135deg, #0052D4 0%, #65C7F7 50%, #9CECFB 100%)",
    },
    "sunset_warm": {
        "name": "Sunset Warm",
        "bg": "#1a0a2e", "bg2": "#2d1b4e",
        "text": "#f5f0ff", "text2": "#c0b3d9",
        "primary": "#ff6b35", "secondary": "#ffc947",
        "accent": "#ff2e63", "gradient": "linear-gradient(135deg, #f093fb 0%, #f5576c 100%)",
    },
    "forest_green": {
        "name": "Forest Green",
        "bg": "#0b1a0f", "bg2": "#1a2f1e",
        "text": "#e8f5e9", "text2": "#a5d6a7",
        "primary": "#00e676", "secondary": "#69f0ae",
        "accent": "#ffab40", "gradient": "linear-gradient(135deg, #11998e 0%, #38ef7d 100%)",
    },
    "clean_light": {
        "name": "Clean Light",
        "bg": "#ffffff", "bg2": "#f8f9fa",
        "text": "#1a1a1a", "text2": "#6c757d",
        "primary": "#4361ee", "secondary": "#7209b7",
        "accent": "#f72585", "gradient": "linear-gradient(135deg, #a8edea 0%, #fed6e3 100%)",
    },
    "cyberpunk": {
        "name": "Cyberpunk",
        "bg": "#0d0d0d", "bg2": "#1a0025",
        "text": "#e0e0e0", "text2": "#b0b0b0",
        "primary": "#ff00ff", "secondary": "#00ffff",
        "accent": "#ffff00", "gradient": "linear-gradient(135deg, #fc466b 0%, #3f5efb 100%)",
    },
}

FONT_COMBOS = [
    {"heading": "Inter", "body": "Inter"},
    {"heading": "Poppins", "body": "Roboto"},
    {"heading": "Outfit", "body": "DM Sans"},
    {"heading": "Space Grotesk", "body": "Inter"},
    {"heading": "Sora", "body": "Plus Jakarta Sans"},
    {"heading": "Clash Display", "body": "Satoshi"},
]

WEBSITE_TYPES = {
    "portfolio": {
        "sections": ["hero", "about", "skills", "projects", "contact"],
        "description": "A modern portfolio/personal website",
    },
    "landing": {
        "sections": ["hero", "features", "testimonials", "pricing", "cta", "footer"],
        "description": "A product/startup landing page",
    },
    "blog": {
        "sections": ["header", "featured", "posts_grid", "sidebar", "footer"],
        "description": "A blog/content website",
    },
    "ecommerce": {
        "sections": ["navbar", "hero_banner", "products", "categories", "newsletter", "footer"],
        "description": "An e-commerce storefront",
    },
    "dashboard": {
        "sections": ["sidebar", "header", "stats_cards", "charts", "table", "settings"],
        "description": "An admin/analytics dashboard",
    },
    "restaurant": {
        "sections": ["hero", "menu", "about", "gallery", "reviews", "reservation", "footer"],
        "description": "A restaurant/cafe website",
    },
    "saas": {
        "sections": ["navbar", "hero", "features", "how_it_works", "pricing", "faq", "cta", "footer"],
        "description": "A SaaS product website",
    },
    "scrollytelling": {
        "sections": ["hero", "intro", "story_section_1", "parallax_break", "story_section_2", "gallery", "quote", "final_cta", "footer"],
        "description": "An immersive scrollytelling website with parallax, scroll-triggered animations, and cinematic storytelling",
    },
}


class WebBuilder:
    """Full-Stack Website Builder — generates complete, deployable websites."""

    def __init__(self, base_dir: str = None):
        self.base_dir = base_dir or os.path.join(
            os.path.expanduser("~"), "Desktop", "JarvisWebProjects"
        )
        os.makedirs(self.base_dir, exist_ok=True)
        self._server_process = None

    @handle_errors(user_message="Website banane mein problem, Boss.")
    async def build_website(
        self,
        ollama_client,
        description: str,
        website_type: str = "auto",
        color_scheme: str = "auto",
        font: str = "auto",
        tech_stack: str = "html_css_js",
        project_name: str = None,
        deploy: bool = True,
    ) -> str:
        """
        Build a complete website from description.
        
        Args:
            ollama_client: OllamaClient for LLM code generation
            description: What kind of website to build
            website_type: "portfolio", "landing", "blog", "ecommerce", "dashboard", "auto"
            color_scheme: Color palette name, "auto", or custom string like "kiwi and night"
            font: Font combo name, "auto", or custom string like "gemola"
            tech_stack: "html_css_js" or "react"
            project_name: Folder name (auto-generated if None)
            deploy: Whether to auto-deploy on localhost
        """
        # Auto-detect website type
        if website_type == "auto":
            website_type = self._detect_type(description)

        # Auto-select design or use custom
        if color_scheme == "auto":
            color_scheme = random.choice(list(COLOR_PALETTES.keys()))
        
        if color_scheme in COLOR_PALETTES:
            palette_desc = f"Background: {COLOR_PALETTES[color_scheme]['bg']}, Primary: {COLOR_PALETTES[color_scheme]['primary']}, Name: {COLOR_PALETTES[color_scheme]['name']}"
            palette_obj = COLOR_PALETTES[color_scheme]
        else:
            palette_desc = f"Use EXACTLY the color scheme requested: {color_scheme}"
            palette_obj = {"name": color_scheme} # Custom

        if font == "auto":
            fc = random.choice(FONT_COMBOS)
            font_desc = f"Heading: {fc['heading']}, Body: {fc['body']}"
            font_import = f"@import url('https://fonts.googleapis.com/css2?family={fc['heading'].replace(' ', '+')}&family={fc['body'].replace(' ', '+')}&display=swap');"
        else:
            # Build Google Fonts import URL for the custom font
            font_import = self._resolve_font_import(font)
            font_desc = f"""MANDATORY FONT: '{font}'
IMPORT THIS IN YOUR CSS (copy-paste exactly):
{font_import}
Then use: font-family: '{font}', sans-serif;
This is NON-NEGOTIABLE. The user specifically requested this font. DO NOT use any other font."""

        type_info = WEBSITE_TYPES.get(website_type, WEBSITE_TYPES["landing"])

        # Generate project name
        if not project_name:
            safe_desc = "".join(c if c.isalnum() else "_" for c in description[:30])
            project_name = f"jarvis_{safe_desc}_{int(time.time()) % 10000}"

        project_dir = os.path.join(self.base_dir, project_name)

        if tech_stack.lower() == "react":
            # Clean up existing folder to avoid conflicts
            if os.path.exists(project_dir):
                import shutil
                shutil.rmtree(project_dir, ignore_errors=True)

            # Kill any zombie processes from previous failed runs
            await self._kill_zombie_processes()

            logger.info("Creating React + Vite project (manual scaffold — no npx)...")
            try:
                # Manually create the project structure (instant, no npx needed)
                self._create_react_project_manually(project_dir, project_name)

                # Only npm install needs network
                logger.info("Running npm install (async)...")
                proc = await asyncio.create_subprocess_shell(
                    'npm install',
                    cwd=project_dir,
                    stdout=asyncio.subprocess.DEVNULL,
                    stderr=asyncio.subprocess.DEVNULL,
                )
                try:
                    await asyncio.wait_for(proc.wait(), timeout=300)
                except asyncio.TimeoutError:
                    proc.kill()
                    raise Exception("npm install timed out after 300s")

                if proc.returncode != 0:
                    raise Exception(f"npm install failed with code {proc.returncode}")

                logger.info("React + Vite project ready!")

            except Exception as e:
                logger.error(f"React setup failed: {e}, falling back to vanilla HTML")
                tech_stack = "html_css_js"
                if os.path.exists(project_dir):
                    import shutil
                    shutil.rmtree(project_dir, ignore_errors=True)
                os.makedirs(project_dir, exist_ok=True)

        else:
            os.makedirs(project_dir, exist_ok=True)

        logger.info(
            f"Building website: type={website_type}, stack={tech_stack}, "
            f"palette={palette_obj['name']}, fonts={font}"
        )

        # Build the code generation prompt
        prompt = self._build_prompt(description, type_info, palette_desc, font_desc, tech_stack, website_type)

        # Generate code via LLM
        code_response = await ollama_client.generate(prompt)

        if not code_response:
            return "Website code generate nahi ho paaya, Boss."

        # Parse and write files
        files = self._parse_files(code_response, palette_obj, {"heading": "Inter", "body": "Inter"}, tech_stack)

        if not files:
            return "Website files parse nahi ho paaye, Boss."

        created = []
        for filename, content in files.items():
            if tech_stack.lower() == "react":
                # Write to src/App.jsx and src/index.css
                if filename == "index.html" or filename == "App.jsx":
                    filepath = os.path.join(project_dir, "src", "App.jsx")
                elif filename == "style.css" or filename == "index.css":
                    filepath = os.path.join(project_dir, "src", "index.css")
                else:
                    filepath = os.path.join(project_dir, "src", filename)
            else:
                filepath = os.path.join(project_dir, filename)

            subdir = os.path.dirname(filepath)
            if subdir and subdir != project_dir:
                os.makedirs(subdir, exist_ok=True)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            created.append(os.path.basename(filepath))
            logger.info(f"Created/Updated: {filepath}")

        # Open in VS Code
        os.system(f'code "{project_dir}"')
        time.sleep(1)

        # Deploy on localhost
        port = None
        if deploy:
            port = await self._deploy_localhost(project_dir, tech_stack)

        file_list = ", ".join(created)
        result = f"Website bana diya, Boss! Stack: {tech_stack.upper()}, Design: {palette_obj['name']}"
        result += f"\nPath: {project_dir}"
        if port:
            result += f"\nLive preview: http://localhost:{port}"

        return result

    def _create_react_project_manually(self, project_dir: str, project_name: str):
        """
        Create a Vite + React project structure manually.
        No npx needed — just creates the template files directly.
        This is instant and never times out.
        """
        os.makedirs(os.path.join(project_dir, "src"), exist_ok=True)
        os.makedirs(os.path.join(project_dir, "public"), exist_ok=True)

        # package.json
        package_json = json.dumps({
            "name": project_name.lower().replace(" ", "-"),
            "private": True,
            "version": "1.0.0",
            "type": "module",
            "scripts": {
                "dev": "vite",
                "build": "vite build",
                "preview": "vite preview"
            },
            "dependencies": {
                "react": "^18.3.1",
                "react-dom": "^18.3.1"
            },
            "devDependencies": {
                "@vitejs/plugin-react": "^4.3.4",
                "vite": "^6.0.0"
            }
        }, indent=2)
        with open(os.path.join(project_dir, "package.json"), 'w') as f:
            f.write(package_json)

        # vite.config.js
        with open(os.path.join(project_dir, "vite.config.js"), 'w') as f:
            f.write("""import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
})
""")

        # index.html (Vite entry point)
        with open(os.path.join(project_dir, "index.html"), 'w') as f:
            f.write(f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{project_name}</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
""")

        # src/main.jsx
        with open(os.path.join(project_dir, "src", "main.jsx"), 'w') as f:
            f.write("""import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
""")

        # src/App.jsx (placeholder — LLM will overwrite this)
        with open(os.path.join(project_dir, "src", "App.jsx"), 'w') as f:
            f.write("""function App() {
  return <div><h1>Loading...</h1></div>
}
export default App
""")

        # src/index.css (placeholder — LLM will overwrite this)
        with open(os.path.join(project_dir, "src", "index.css"), 'w') as f:
            f.write("/* LLM-generated styles will replace this */\n")

        logger.info(f"React project structure created manually at {project_dir}")

    @staticmethod
    def _resolve_font_import(font_name: str) -> str:
        """
        Generate a Google Fonts @import URL for a given font name.
        Handles multi-word fonts and generates proper URL encoding.
        """
        # Clean and format the font name for Google Fonts URL
        clean = font_name.strip().title()
        url_encoded = clean.replace(' ', '+')
        
        # Generate import with multiple weights for versatility
        return f"@import url('https://fonts.googleapis.com/css2?family={url_encoded}:wght@300;400;500;600;700;800;900&display=swap');"

    def _detect_type(self, description: str) -> str:
        """Auto-detect website type from description."""
        desc = description.lower()
        type_keywords = {
            "scrollytelling": ["scrollytelling", "scroll", "parallax", "cinematic", "immersive", "storytelling", "editorial", "animation"],
            "portfolio": ["portfolio", "personal", "resume", "cv", "about me", "my website"],
            "landing": ["landing", "startup", "product", "launch", "app"],
            "blog": ["blog", "article", "post", "content", "magazine"],
            "ecommerce": ["ecommerce", "shop", "store", "buy", "product", "cart", "sell"],
            "dashboard": ["dashboard", "admin", "analytics", "panel", "stats"],
            "restaurant": ["restaurant", "cafe", "food", "menu", "recipe", "hotel"],
            "saas": ["saas", "service", "pricing", "subscription", "platform"],
        }
        for wtype, keywords in type_keywords.items():
            if any(kw in desc for kw in keywords):
                return wtype
        return "scrollytelling"

    def _build_prompt(self, description: str, type_info: dict, palette_desc: str, font_desc: str, tech_stack: str, website_type: str = "scrollytelling") -> str:
        """Build the LLM prompt for website generation."""
        sections = ", ".join(type_info["sections"])
        
        stack_reqs = ""
        if tech_stack.lower() == "react":
            stack_reqs = """
1. Make a single-file React component representing the entire page inside `App.jsx`. Use standard React (import React).
2. Write all custom CSS corresponding to the app in `index.css`.
3. Use Lucide-react for icons if needed (assume it handles SVG fallback or just use standard HTML unicode/SVGs).
OUTPUT FORMAT:
```App.jsx
(complete React JSX code here)
```
```index.css
(complete CSS code here)
```
"""
        else:
            stack_reqs = """
1. Create THREE files: index.html, style.css, script.js
2. Use Semantic HTML5, CSS custom variables, and Vanilla JS.
OUTPUT FORMAT:
```index.html
(complete HTML code here)
```
```style.css
(complete CSS code here)
```
```script.js
(complete JavaScript code here)
```
"""

        scrolly_extra = ""
        if website_type == "scrollytelling":
            scrolly_extra = """

SCROLLYTELLING REQUIREMENTS (CRITICAL — THIS IS A SCROLLYTELLING WEBSITE):
- Use IntersectionObserver for scroll-triggered animations (fade-in, slide-up, scale-in, parallax)
- Each section should animate in as user scrolls — NO static sections
- Use CSS transforms + opacity transitions for smooth entrance animations
- Add parallax scrolling effect on at least 2 sections (background moves slower than foreground)
- Use large, cinematic typography for headings (6rem+ on desktop)
- Add smooth scroll with CSS scroll-behavior: smooth
- Create a sticky/fixed navbar that changes style on scroll
- Use full-viewport-height sections (min-height: 100vh)
- Add a scroll progress indicator bar at the top
- Use gradient backgrounds and glass-morphism effects
- Add hover micro-animations on buttons and cards
- Include a custom cursor effect (optional but preferred)
- Make text reveal letter-by-letter or word-by-word on scroll
- Add horizontal scroll section if appropriate
- Use CSS clip-path for creative section transitions
- The overall feel should be like an Awwwards-winning editorial magazine
- Include subtle particle or grain texture overlay for premium feel
- Typography should be editorial: mix of serif and sans-serif for contrast
"""

        return f"""Generate a COMPLETE, PRODUCTION-QUALITY website for: {description}

WEBSITE TYPE: {type_info['description']}
SECTIONS: {sections}
TECH STACK: {tech_stack.upper()}
{scrolly_extra}
DESIGN SYSTEM:
- COLOR PALETTE: {palette_desc}
- TYPOGRAPHY: {font_desc}
- Import exact required fonts via Google Fonts in CSS/HTML.

REQUIREMENTS:
- CRITICAL: STRICTLY apply the EXACT custom colors and fonts requested. Do NOT ignore them!
- Use CSS variables for colors and fonts.
- Make it FULLY RESPONSIVE (mobile, tablet, desktop)
- Add smooth scroll, hover effects, and micro-animations
- Make each section visually stunning
- Add subtle CSS animations (fade-in, slide-up on scroll)
- Make it look like an award-winning, premium portfolio/website — NOT a template!

FONT INSTRUCTIONS (CRITICAL — DO NOT IGNORE):
- {font_desc}
- You MUST include the font import in the VERY FIRST LINE of your CSS.
- Apply the font to body, h1, h2, h3, p, and all text elements.

{stack_reqs}
ONLY output the code files wrapped in markdown blocks. NO explanations, NO instructions."""

    def _parse_files(self, response: str, palette: dict, fonts: dict, tech_stack: str = "html_css_js") -> dict:
        """Parse code blocks from LLM response into files."""
        import re
        files = {}

        # Try to find named code blocks
        pattern = r'```(\S+)\s*\n(.*?)```'
        matches = re.findall(pattern, response, re.DOTALL)

        if matches:
            for label, code in matches:
                code = code.strip()
                label_lower = label.lower()

                if 'html' in label_lower or label_lower == 'index.html':
                    files['index.html'] = code
                elif 'app.jsx' in label_lower or 'app.js' in label_lower:
                    files['App.jsx'] = code
                elif 'css' in label_lower or label_lower == 'style.css' or label_lower == 'index.css':
                    files['style.css'] = code
                elif 'js' in label_lower or label_lower == 'script.js':
                    files['script.js'] = code
                elif '.' in label:
                    files[label] = code

        if tech_stack == "react":
            if 'App.jsx' not in files and 'index.html' in files:
                files['App.jsx'] = files['index.html'] # fallback
            return files

        # Ensure we have at least index.html for vanilla
        if 'index.html' not in files:
            # Try to extract any HTML from response
            html_match = re.search(r'<!DOCTYPE.*?</html>', response, re.DOTALL | re.IGNORECASE)
            if html_match:
                files['index.html'] = html_match.group(0)

        # If still nothing, create a fallback
        if not files:
            files = self._generate_fallback(palette, fonts)

        return files

    def _generate_fallback(self, palette: dict, fonts: dict) -> dict:
        """Generate a basic but beautiful fallback website."""
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>JARVIS Web Project</title>
    <link href="https://fonts.googleapis.com/css2?family={fonts['heading'].replace(' ', '+')}:wght@400;600;700&family={fonts['body'].replace(' ', '+')}:wght@300;400;500&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <nav class="navbar">
        <a href="#" class="logo">JARVIS</a>
        <div class="nav-links">
            <a href="#hero">Home</a>
            <a href="#about">About</a>
            <a href="#contact">Contact</a>
        </div>
    </nav>
    <section id="hero" class="hero">
        <h1>Welcome to the Future</h1>
        <p>Built by JARVIS AI — Your intelligent assistant</p>
        <a href="#about" class="btn">Learn More</a>
    </section>
    <section id="about" class="section">
        <h2>About</h2>
        <p>This website was generated entirely by JARVIS, your AI voice assistant.</p>
    </section>
    <section id="contact" class="section">
        <h2>Contact</h2>
        <p>Get in touch with us for more information.</p>
    </section>
    <script src="script.js"></script>
</body>
</html>"""

        css = f""":root {{
    --bg: {palette['bg']};
    --bg2: {palette['bg2']};
    --text: {palette['text']};
    --text2: {palette['text2']};
    --primary: {palette['primary']};
    --secondary: {palette['secondary']};
    --accent: {palette['accent']};
    --gradient: {palette['gradient']};
    --font-heading: '{fonts['heading']}', sans-serif;
    --font-body: '{fonts['body']}', sans-serif;
}}

* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html {{ scroll-behavior: smooth; }}
body {{ background: var(--bg); color: var(--text); font-family: var(--font-body); }}

.navbar {{
    position: fixed; top: 0; width: 100%; padding: 1rem 2rem;
    display: flex; justify-content: space-between; align-items: center;
    background: rgba(15,15,15,0.9); backdrop-filter: blur(10px); z-index: 100;
}}
.logo {{ color: var(--primary); font-family: var(--font-heading); font-weight: 700; font-size: 1.5rem; text-decoration: none; }}
.nav-links a {{ color: var(--text2); text-decoration: none; margin-left: 2rem; transition: color 0.3s; }}
.nav-links a:hover {{ color: var(--primary); }}

.hero {{
    min-height: 100vh; display: flex; flex-direction: column;
    justify-content: center; align-items: center; text-align: center;
    background: var(--gradient); padding: 2rem;
}}
.hero h1 {{ font-family: var(--font-heading); font-size: 4rem; font-weight: 700; margin-bottom: 1rem; }}
.hero p {{ font-size: 1.2rem; color: var(--text2); margin-bottom: 2rem; }}
.btn {{
    padding: 0.8rem 2rem; background: var(--primary); color: var(--bg);
    border: none; border-radius: 50px; text-decoration: none; font-weight: 600;
    transition: transform 0.3s, box-shadow 0.3s;
}}
.btn:hover {{ transform: translateY(-2px); box-shadow: 0 10px 30px rgba(0,212,255,0.3); }}

.section {{
    padding: 5rem 2rem; text-align: center; background: var(--bg2);
}}
.section:nth-child(odd) {{ background: var(--bg); }}
.section h2 {{ font-family: var(--font-heading); font-size: 2.5rem; margin-bottom: 1rem; color: var(--primary); }}
.section p {{ color: var(--text2); max-width: 600px; margin: 0 auto; font-size: 1.1rem; }}

@media (max-width: 768px) {{
    .hero h1 {{ font-size: 2.5rem; }}
    .nav-links {{ display: none; }}
}}"""

        js = """// Smooth scroll and animations
document.querySelectorAll('a[href^="#"]').forEach(a => {
    a.addEventListener('click', e => {
        e.preventDefault();
        document.querySelector(a.getAttribute('href')).scrollIntoView({ behavior: 'smooth' });
    });
});

// Fade-in on scroll
const observer = new IntersectionObserver(entries => {
    entries.forEach(e => { if (e.isIntersecting) e.target.style.opacity = 1; });
}, { threshold: 0.1 });

document.querySelectorAll('.section').forEach(s => {
    s.style.opacity = 0;
    s.style.transition = 'opacity 0.8s ease';
    observer.observe(s);
});
"""

        return {"index.html": html, "style.css": css, "script.js": js}

    @handle_errors(user_message="Localhost deploy mein problem, Boss.")
    async def _deploy_localhost(self, project_dir: str, tech_stack: str = "html_css_js") -> Optional[int]:
        """Deploy website on localhost using Python HTTP server or Vite."""
        port = random.randint(3000, 9000)

        try:
            # Kill any existing server
            if self._server_process:
                self._server_process.terminate()
                await asyncio.sleep(0.5)

            if tech_stack.lower() == "react":
                port = 5173  # Vite default
                self._server_process = subprocess.Popen(
                    ["npm", "run", "dev", "--", "--port", str(port), "--host"],
                    cwd=project_dir,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    shell=True,
                    creationflags=0x08000000,  # CREATE_NO_WINDOW
                )
            else:
                self._server_process = subprocess.Popen(
                    ["python", "-m", "http.server", str(port)],
                    cwd=project_dir,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=0x08000000,  # CREATE_NO_WINDOW
                )
            await asyncio.sleep(2)

            # Open in browser
            os.system(f'start http://localhost:{port}')
            logger.info(f"Website deployed at http://localhost:{port}")
            return port

        except Exception as e:
            logger.error(f"Deploy error: {e}")
            return None

    @handle_errors(user_message="Server stop karne mein problem, Boss.")
    async def stop_server(self) -> str:
        """Stop the localhost preview server."""
        if self._server_process:
            self._server_process.terminate()
            self._server_process = None
            return "Localhost server band kar diya, Boss."
        return "Koi server chal nahi raha, Boss."

    async def _kill_zombie_processes(self):
        """Kill any leftover npx/node processes from previous failed scaffold runs."""
        try:
            # Kill zombie npx processes that block future runs
            proc = await asyncio.create_subprocess_shell(
                'taskkill /F /IM npx.cmd 2>nul & taskkill /F /IM create-vite.cmd 2>nul',
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL,
            )
            await asyncio.wait_for(proc.wait(), timeout=5)
        except Exception:
            pass  # It's fine if nothing to kill

    @handle_errors(user_message="Website clone karne mein problem, Boss.")
    async def clone_website(
        self,
        ollama_client,
        url: str,
        project_name: str = None,
        deploy: bool = True,
    ) -> str:
        """
        Professionally clone/recreate a website by deeply analyzing its
        HTML, CSS, colors, fonts, layout, and structure.
        """
        import urllib.request
        import re as regex
        from urllib.parse import urlparse, urljoin

        logger.info(f"Cloning website: {url}")

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }

        # ── Step 1: Fetch HTML (in thread so it doesn't freeze JARVIS) ──
        def fetch_page(page_url):
            req = urllib.request.Request(page_url, headers=headers)
            resp = urllib.request.urlopen(req, timeout=30)
            return resp.read().decode('utf-8', errors='ignore')

        try:
            html_content = await asyncio.get_event_loop().run_in_executor(
                None, fetch_page, url
            )
        except Exception as e:
            return f"Website fetch nahi ho payi, Boss: {e}"

        logger.info(f"Fetched HTML: {len(html_content)} chars")

        # ── Step 2: Extract linked CSS URLs and fetch them ──
        css_content = ""
        css_links = regex.findall(
            r'<link[^>]+href=["\']([^"\']+\.css[^"\']*)["\']', html_content, regex.IGNORECASE
        )
        base_url = f"{urlparse(url).scheme}://{urlparse(url).netloc}"

        for css_url in css_links[:5]:  # Max 5 CSS files
            if css_url.startswith('//'):
                css_url = 'https:' + css_url
            elif css_url.startswith('/'):
                css_url = base_url + css_url
            elif not css_url.startswith('http'):
                css_url = urljoin(url, css_url)

            try:
                css_text = await asyncio.get_event_loop().run_in_executor(
                    None, fetch_page, css_url
                )
                css_content += f"\n/* --- FROM: {css_url} --- */\n{css_text[:5000]}\n"
                logger.info(f"Fetched CSS: {css_url[:60]}...")
            except Exception:
                pass

        # ── Step 3: Extract design tokens from HTML + CSS ──
        all_text = html_content + css_content

        # Extract colors
        hex_colors = list(set(regex.findall(r'#[0-9a-fA-F]{3,8}', all_text)))[:20]
        rgb_colors = list(set(regex.findall(r'rgba?\([^)]+\)', all_text)))[:10]

        # Extract fonts
        font_families = list(set(regex.findall(
            r"font-family\s*:\s*['\"]?([^;\"'}{]+)", all_text, regex.IGNORECASE
        )))[:8]

        # Extract Google Fonts
        google_fonts = regex.findall(
            r'fonts\.googleapis\.com/css2?\?family=([^"&\s]+)', all_text
        )

        # Extract background patterns
        bg_patterns = list(set(regex.findall(
            r'background(?:-(?:color|image))?\s*:\s*([^;}{]+)', all_text, regex.IGNORECASE
        )))[:10]

        # Extract page title
        title_match = regex.search(r'<title[^>]*>([^<]+)</title>', html_content, regex.IGNORECASE)
        page_title = title_match.group(1).strip() if title_match else "Cloned Website"

        # Extract meta description
        meta_match = regex.search(
            r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']+)', html_content, regex.IGNORECASE
        )
        page_desc = meta_match.group(1).strip() if meta_match else ""

        # ── Step 4: Build detailed design analysis ──
        design_analysis = f"""EXTRACTED DESIGN TOKENS:
- Page Title: {page_title}
- Description: {page_desc}
- Colors found: {', '.join(hex_colors[:15])}
- RGB colors: {', '.join(rgb_colors[:8])}
- Font families: {', '.join(font_families[:6])}
- Google Fonts: {', '.join(google_fonts[:4])}
- Backgrounds: {'; '.join(bg_patterns[:6])}"""

        logger.info(f"Design analysis:\n{design_analysis}")

        # ── Step 5: Truncate content for LLM ──
        # Keep the most important parts of HTML
        html_for_llm = html_content[:10000]
        css_for_llm = css_content[:6000]

        # Generate project name
        if not project_name:
            domain = urlparse(url).netloc.replace('.', '_').replace('www_', '')
            project_name = f"clone_{domain}_{int(time.time()) % 10000}"

        project_dir = os.path.join(self.base_dir, project_name)
        os.makedirs(project_dir, exist_ok=True)

        # ── Step 6: Build professional clone prompt ──
        prompt = f"""You are a senior front-end developer. Your job is to PIXEL-PERFECTLY RECREATE a website clone.

ORIGINAL WEBSITE: {url}
TITLE: {page_title}

{design_analysis}

ORIGINAL HTML (may be truncated):
```html
{html_for_llm}
```

ORIGINAL CSS (extracted from linked stylesheets):
```css
{css_for_llm}
```

YOUR MISSION:
Recreate this website as a PIXEL-PERFECT, standalone clone using pure HTML, CSS, and JavaScript.

STRICT RULES:
1. Use the EXACT same color palette extracted above. Match every color precisely.
2. Use the EXACT same fonts. Import them from Google Fonts if applicable.
3. Replicate the EXACT same layout structure — same sections, same ordering, same spacing.
4. Copy the navigation style, header layout, and footer design exactly.
5. Replicate all hover effects, transitions, and animations you see in the CSS.
6. For images, use high-quality placeholders: https://placehold.co/WIDTHxHEIGHT
7. Keep all text content identical where visible in the HTML.
8. Make it FULLY RESPONSIVE with the same breakpoints.
9. The clone should be INDISTINGUISHABLE from the original at first glance.
10. Use CSS custom properties (variables) for all colors and fonts.
11. Include smooth scroll behavior and intersection observer animations.

OUTPUT — Create exactly THREE files:

```index.html
(complete standalone HTML file with all structure)
```

```style.css
(complete CSS with ALL styles — layout, colors, fonts, animations, responsive)
```

```script.js
(complete JS — navigation, scroll effects, animations, interactivity)
```

CRITICAL: Output ONLY the three code files. No explanations, no commentary."""

        # ── Step 7: Generate code via LLM ──
        code_response = await ollama_client.generate(prompt)

        if not code_response:
            return "Website clone code generate nahi ho paaya, Boss."

        # Parse files
        files = self._parse_files(code_response, {"name": "clone"}, {"heading": "Inter", "body": "Inter"}, "html_css_js")

        if not files:
            return "Clone files parse nahi ho paaye, Boss."

        created = []
        for filename, content in files.items():
            filepath = os.path.join(project_dir, filename)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            created.append(filename)
            logger.info(f"Created: {filepath}")

        # Open in VS Code
        os.system(f'code "{project_dir}"')
        time.sleep(1)

        # Deploy
        port = None
        if deploy:
            port = await self._deploy_localhost(project_dir, "html_css_js")

        result = f"Website clone bana diya, Boss!\nOriginal: {url}"
        result += f"\nTitle: {page_title}"
        result += f"\nColors: {', '.join(hex_colors[:6])}"
        result += f"\nFonts: {', '.join(font_families[:3]) if font_families else 'auto'}"
        result += f"\nFiles: {', '.join(created)}"
        result += f"\nPath: {project_dir}"
        if port:
            result += f"\nLive preview: http://localhost:{port}"

        return result

    async def list_projects(self) -> str:
        """List all web projects created by JARVIS."""
        if not os.path.isdir(self.base_dir):
            return "Koi web project nahi hai abhi, Boss."

        projects = [d for d in os.listdir(self.base_dir)
                     if os.path.isdir(os.path.join(self.base_dir, d))]

        if not projects:
            return "Koi web project nahi hai, Boss."

        lines = [f"{i+1}. {p}" for i, p in enumerate(projects)]
        return f"Web Projects ({len(projects)}):\n" + "\n".join(lines)

    @staticmethod
    def list_palettes() -> str:
        """Show available color palettes."""
        lines = []
        for key, palette in COLOR_PALETTES.items():
            lines.append(
                f"  {key}: {palette['name']} "
                f"(primary: {palette['primary']}, bg: {palette['bg']})"
            )
        return "Available color palettes:\n" + "\n".join(lines)

    @staticmethod
    def list_website_types() -> str:
        """Show available website types."""
        lines = [f"  {key}: {info['description']}" for key, info in WEBSITE_TYPES.items()]
        return "Available website types:\n" + "\n".join(lines)
