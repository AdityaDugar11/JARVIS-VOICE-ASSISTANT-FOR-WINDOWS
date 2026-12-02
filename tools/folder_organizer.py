"""
JARVIS GOAT — Phase 6: Folder Organizer
Automatically organizes files in a folder by type (images, documents, videos, etc).
"""

import asyncio
import os
import shutil
from typing import Optional
from collections import defaultdict

from utils.logger import logger
from utils.error_handler import handle_errors


# ── File extension → Category mapping ────────────────────────
FILE_CATEGORIES = {
    # Images
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico", ".tiff", ".heic", ".raw"},
    # Videos
    "Videos": {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm", ".m4v", ".3gp"},
    # Music/Audio
    "Music": {".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a", ".opus"},
    # Documents
    "Documents": {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".odt", ".ods", ".odp", ".rtf"},
    # Text
    "Text Files": {".txt", ".md", ".csv", ".json", ".xml", ".yaml", ".yml", ".log", ".ini", ".cfg"},
    # Code
    "Code": {".py", ".js", ".ts", ".html", ".css", ".java", ".cpp", ".c", ".h", ".cs", ".go", ".rs",
             ".php", ".rb", ".swift", ".kt", ".r", ".sql", ".sh", ".bat", ".ps1", ".vue", ".jsx", ".tsx"},
    # Archives
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz", ".cab", ".iso"},
    # Executables/Installers
    "Programs": {".exe", ".msi", ".deb", ".dmg", ".apk", ".app", ".appx"},
    # Fonts
    "Fonts": {".ttf", ".otf", ".woff", ".woff2", ".eot"},
    # 3D/Design
    "Design": {".psd", ".ai", ".xd", ".fig", ".sketch", ".blend", ".obj", ".stl", ".fbx"},
    # Shortcuts
    "Shortcuts": {".lnk", ".url"},
    # Torrents
    "Torrents": {".torrent"},
}


def _get_category(ext: str) -> str:
    """Get category for a file extension."""
    ext = ext.lower()
    for category, extensions in FILE_CATEGORIES.items():
        if ext in extensions:
            return category
    return "Others"


class FolderOrganizer:
    """Organize files in a folder by type."""

    @staticmethod
    @handle_errors(user_message="Folder organize karne mein problem, Boss.")
    async def organize_folder(folder_path: str = None) -> str:
        """
        Organize files in a folder into subfolders by type.
        
        Args:
            folder_path: Path to the folder to organize. 
                         If None, uses the currently active Explorer window's path.
        """
        # If no path given, try to get current Explorer window path
        if not folder_path:
            folder_path = await FolderOrganizer._get_active_explorer_path()
            if not folder_path:
                return "Koi folder khula nahi hai, Boss. Folder path batao."
        
        # Bug 15 fix: Expand generic folder names like "Downloads", "Desktop", "Documents"
        generic_folders = ["downloads", "desktop", "documents", "pictures", "music", "videos"]
        if folder_path.lower() in generic_folders:
            folder_path = os.path.join(os.path.expanduser("~"), folder_path.capitalize())

        if not os.path.isdir(folder_path):
            return f"'{folder_path}' folder nahi mila, Boss."

        logger.info(f"Organizing folder: {folder_path}")

        # Count files by category
        moved = defaultdict(int)
        skipped = 0
        errors = 0

        items = os.listdir(folder_path)
        files = [f for f in items if os.path.isfile(os.path.join(folder_path, f))]

        if not files:
            return "Is folder mein koi file nahi hai organize karne ke liye, Boss."

        for filename in files:
            src = os.path.join(folder_path, filename)
            ext = os.path.splitext(filename)[1]

            if not ext:
                skipped += 1
                continue

            category = _get_category(ext)
            dest_dir = os.path.join(folder_path, category)

            try:
                os.makedirs(dest_dir, exist_ok=True)
                dest = os.path.join(dest_dir, filename)

                # Handle duplicate filenames
                if os.path.exists(dest):
                    name, extension = os.path.splitext(filename)
                    counter = 1
                    while os.path.exists(dest):
                        dest = os.path.join(dest_dir, f"{name} ({counter}){extension}")
                        counter += 1

                shutil.move(src, dest)
                moved[category] += 1
                logger.debug(f"Moved: {filename} → {category}/")

            except Exception as e:
                errors += 1
                logger.warning(f"Could not move {filename}: {e}")

        # Build summary
        total_moved = sum(moved.values())
        summary_parts = [f"{cat}: {count} files" for cat, count in sorted(moved.items())]
        summary = ", ".join(summary_parts)

        result = f"Folder organize ho gaya, Boss! {total_moved} files move ki: {summary}"
        if skipped:
            result += f". {skipped} files skip ki (no extension)."
        if errors:
            result += f" {errors} files move nahi ho paayi."

        logger.info(f"Organized: {total_moved} moved, {skipped} skipped, {errors} errors")
        return result

    @staticmethod
    async def _get_active_explorer_path() -> Optional[str]:
        """Try to get the path of the currently active File Explorer window."""
        try:
            import subprocess
            # Use PowerShell to get active Explorer window path
            ps_cmd = """
            $shell = New-Object -ComObject Shell.Application
            $windows = $shell.Windows()
            foreach ($w in $windows) {
                if ($w.Name -eq "File Explorer") {
                    Write-Output $w.Document.Folder.Self.Path
                    break
                }
            }
            """
            result = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: subprocess.run(
                    ["powershell", "-Command", ps_cmd],
                    capture_output=True, text=True, timeout=5,
                    creationflags=0x08000000,
                )
            )
            if result.returncode == 0 and result.stdout.strip():
                path = result.stdout.strip()
                if os.path.isdir(path):
                    return path
        except Exception as e:
            logger.warning(f"Could not get Explorer path: {e}")

        # Fallback: try Desktop
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        return desktop if os.path.isdir(desktop) else None

    @staticmethod
    @handle_errors(user_message="Folder analysis mein problem, Boss.")
    async def analyze_folder(folder_path: str = None) -> str:
        """Analyze a folder and show file distribution without moving anything."""
        if not folder_path:
            folder_path = await FolderOrganizer._get_active_explorer_path()
            if not folder_path:
                return "Koi folder khula nahi hai, Boss."
        
        # Bug 15 fix: Expand generic folder names like "Downloads", "Desktop", "Documents"
        generic_folders = ["downloads", "desktop", "documents", "pictures", "music", "videos"]
        if folder_path.lower() in generic_folders:
            folder_path = os.path.join(os.path.expanduser("~"), folder_path.capitalize())

        if not os.path.isdir(folder_path):
            return f"'{folder_path}' folder nahi mila."

        counts = defaultdict(int)
        total_size = 0

        for filename in os.listdir(folder_path):
            filepath = os.path.join(folder_path, filename)
            if os.path.isfile(filepath):
                ext = os.path.splitext(filename)[1]
                category = _get_category(ext) if ext else "No Extension"
                counts[category] += 1
                total_size += os.path.getsize(filepath)

        if not counts:
            return "Folder khaali hai, Boss."

        parts = [f"{cat}: {count}" for cat, count in sorted(counts.items(), key=lambda x: -x[1])]
        size_mb = round(total_size / (1024 * 1024), 1)

        return f"Folder analysis: {sum(counts.values())} files ({size_mb} MB) — {', '.join(parts)}"
