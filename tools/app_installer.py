"""
JARVIS GOAT — Phase 5: App Installer
Install apps via:
  1. winget (Windows Package Manager) — fastest, silent installs
  2. Microsoft Store — for Store/UWP apps
  3. Browser fallback — search and download .exe manually

Also handles admin elevation notifications.
"""

import asyncio
import subprocess
import os
import time
import webbrowser
from typing import Optional

from utils.logger import logger
from utils.error_handler import handle_errors

try:
    import pyautogui
    _PYAUTOGUI = True
except ImportError:
    _PYAUTOGUI = False


# ── Winget app name → package ID mapping ─────────────────────
WINGET_MAP = {
    # Browsers
    "chrome": "Google.Chrome",
    "google chrome": "Google.Chrome",
    "firefox": "Mozilla.Firefox",
    "brave": "Brave.Brave",
    "opera": "Opera.Opera",
    "edge": "Microsoft.Edge",
    "vivaldi": "Vivaldi.Vivaldi",
    "tor": "TorProject.TorBrowser",

    # Dev tools
    "vscode": "Microsoft.VisualStudioCode",
    "vs code": "Microsoft.VisualStudioCode",
    "visual studio code": "Microsoft.VisualStudioCode",
    "git": "Git.Git",
    "python": "Python.Python.3.11",
    "nodejs": "OpenJS.NodeJS",
    "node": "OpenJS.NodeJS",

    # Communication
    "discord": "Discord.Discord",
    "telegram": "Telegram.TelegramDesktop",
    "zoom": "Zoom.Zoom",
    "skype": "Microsoft.Skype",
    "teams": "Microsoft.Teams",
    "slack": "SlackTechnologies.Slack",

    # Media
    "vlc": "VideoLAN.VLC",
    "spotify": "Spotify.Spotify",
    "audacity": "Audacity.Audacity",

    # Utilities
    "7zip": "7zip.7zip",
    "winrar": "RARLab.WinRAR",
    "notepad++": "Notepad++.Notepad++",
    "obs": "OBSProject.OBSStudio",
    "obs studio": "OBSProject.OBSStudio",
    "steam": "Valve.Steam",
    "epic games": "EpicGames.EpicGamesLauncher",
    "whatsapp": "9NKSQGP7F2NH",  # Store ID

    # Creative
    "gimp": "GIMP.GIMP",
    "blender": "BlenderFoundation.Blender",
    "inkscape": "Inkscape.Inkscape",
}


# ── Microsoft Store search names ─────────────────────────────
STORE_APPS = {
    "whatsapp": "whatsapp",
    "instagram": "instagram",
    "tiktok": "tiktok",
    "netflix": "netflix",
    "prime video": "prime video",
    "hill climb racing": "hill climb racing",
    "subway surfers": "subway surfers",
    "candy crush": "candy crush",
    "minecraft": "minecraft",
    "roblox": "roblox",
    "spotify": "spotify",
    "twitter": "twitter",
    "facebook": "facebook",
    "snapchat": "snapchat",
}


class AppInstaller:
    """Install applications via winget, Microsoft Store, or browser."""

    @staticmethod
    @handle_errors(user_message="App install karne mein problem, Boss.")
    async def install_app(app_name: str, source: str = "auto") -> str:
        """
        Install an application.
        
        Args:
            app_name: Name of the app to install
            source: "winget", "store", "browser", or "auto" (tries in order)
        """
        app_lower = app_name.lower().strip()
        logger.info(f"Installing app: '{app_name}' (source: {source})")

        if source == "store" or app_lower in STORE_APPS:
            return await AppInstaller._install_from_store(app_name)

        if source == "winget" or source == "auto":
            # Try winget first
            result = await AppInstaller._install_via_winget(app_name)
            if result and "successfully" in result.lower() or "install" in result.lower():
                return result
            if source == "winget":
                return result

        if source == "browser" or source == "auto":
            return await AppInstaller._install_via_browser(app_name)

        return f"'{app_name}' install nahi ho paaya, Boss."

    @staticmethod
    async def _install_via_winget(app_name: str) -> str:
        """Install via Windows Package Manager (winget)."""
        app_lower = app_name.lower().strip()
        package_id = WINGET_MAP.get(app_lower)

        if not package_id:
            # Try searching winget for the app
            logger.info(f"Searching winget for '{app_name}'...")
            try:
                result = await asyncio.get_event_loop().run_in_executor(
                    None,
                    lambda: subprocess.run(
                        ["winget", "search", app_name, "--count", "1"],
                        capture_output=True, text=True, timeout=15,
                        creationflags=0x08000000,
                    )
                )
                if result.returncode == 0 and result.stdout.strip():
                    lines = result.stdout.strip().split("\n")
                    # Try to extract package ID from search results
                    for line in lines[2:]:  # Skip header lines
                        parts = line.split()
                        if len(parts) >= 2:
                            package_id = parts[-2] if "." in parts[-2] else parts[-1]
                            break
            except Exception as e:
                logger.warning(f"Winget search failed: {e}")

        if not package_id:
            return f"'{app_name}' winget mein nahi mila."

        logger.info(f"Installing via winget: {package_id}")

        try:
            # Run winget install (may need admin for some apps)
            result = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: subprocess.run(
                    ["winget", "install", "--id", package_id,
                     "--accept-package-agreements", "--accept-source-agreements",
                     "--silent"],
                    capture_output=True, text=True, timeout=300,
                    creationflags=0x08000000,
                )
            )

            if result.returncode == 0:
                logger.info(f"Winget install successful: {package_id}")
                return f"{app_name} successfully install ho gaya, Boss! Winget se install kiya."

            # Check if admin is needed
            if "administrator" in result.stderr.lower() or "elevation" in result.stderr.lower():
                logger.warning(f"Admin needed for {package_id}")
                # Try with elevation
                return await AppInstaller._install_with_admin(package_id, app_name)

            logger.warning(f"Winget install issue: {result.stderr}")
            return f"Winget se install mein issue: {result.stderr[:100]}"

        except subprocess.TimeoutExpired:
            return f"{app_name} install ho raha hai background mein, thoda wait karo Boss."
        except Exception as e:
            logger.error(f"Winget install error: {e}")
            return f"Winget error: {str(e)}"

    @staticmethod
    async def _install_with_admin(package_id: str, app_name: str) -> str:
        """Try installing with admin elevation — shows UAC prompt to user."""
        logger.info(f"Requesting admin elevation for {package_id}")

        try:
            # Use PowerShell Start-Process with -Verb RunAs for UAC prompt
            cmd = (
                f'Start-Process -FilePath "winget" '
                f'-ArgumentList "install --id {package_id} '
                f'--accept-package-agreements --accept-source-agreements --silent" '
                f'-Verb RunAs -Wait'
            )
            
            result = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: subprocess.run(
                    ["powershell", "-Command", cmd],
                    capture_output=True, text=True, timeout=300,
                    creationflags=0x08000000,
                )
            )

            if result.returncode == 0:
                return f"{app_name} admin permission se install ho gaya, Boss!"
            else:
                return (
                    f"{app_name} install karne ke liye admin permission chahiye. "
                    f"UAC prompt accept karo, Boss!"
                )
        except Exception as e:
            return (
                f"{app_name} ke liye administrator permission chahiye. "
                f"Please manually run as administrator."
            )

    @staticmethod
    async def _install_from_store(app_name: str) -> str:
        """Install from Microsoft Store."""
        app_lower = app_name.lower().strip()
        search_term = STORE_APPS.get(app_lower, app_name)

        logger.info(f"Opening Microsoft Store for '{search_term}'")

        try:
            # Open Microsoft Store search
            store_url = f"ms-windows-store://search/?query={search_term}"
            os.startfile(store_url)
            
            time.sleep(3)  # Wait for Store to open

            logger.info(f"Microsoft Store opened for '{search_term}'")
            return (
                f"Microsoft Store khol diya hai '{search_term}' ke liye, Boss! "
                f"Install button dabao."
            )
        except Exception as e:
            logger.error(f"Store open error: {e}")
            return f"Microsoft Store kholne mein problem: {e}"

    @staticmethod
    async def _install_via_browser(app_name: str) -> str:
        """Fallback: Open browser to search and download the app."""
        logger.info(f"Opening browser to download '{app_name}'")

        if not _PYAUTOGUI:
            return "pyautogui not available"

        try:
            # Open default browser with download search
            search_query = f"{app_name} download official"
            search_url = f"https://www.google.com/search?q={search_query.replace(' ', '+')}"
            webbrowser.open(search_url)

            time.sleep(3)

            logger.info(f"Browser opened for '{app_name}' download")
            return (
                f"Browser mein '{app_name}' ka download page khol diya, Boss! "
                f"Official site se download karo."
            )
        except Exception as e:
            return f"Browser se download karne mein problem: {e}"

    @staticmethod
    @handle_errors(user_message="App uninstall karne mein problem, Boss.")
    async def uninstall_app(app_name: str) -> str:
        """Uninstall an app via winget."""
        app_lower = app_name.lower().strip()
        package_id = WINGET_MAP.get(app_lower, app_name)

        logger.info(f"Uninstalling: {package_id}")

        try:
            result = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: subprocess.run(
                    ["winget", "uninstall", "--id", package_id, "--silent"],
                    capture_output=True, text=True, timeout=120,
                    creationflags=0x08000000,
                )
            )

            if result.returncode == 0:
                return f"{app_name} uninstall ho gaya, Boss!"
            else:
                return f"{app_name} uninstall mein issue: {result.stderr[:100]}"

        except Exception as e:
            return f"Uninstall error: {e}"

    @staticmethod
    async def list_installed() -> str:
        """List installed apps via winget."""
        try:
            result = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: subprocess.run(
                    ["winget", "list", "--count", "15"],
                    capture_output=True, text=True, timeout=15,
                    creationflags=0x08000000,
                )
            )
            if result.returncode == 0:
                return f"Installed apps:\n{result.stdout[:2000]}"
            return "List nahi mil payi."
        except Exception as e:
            return f"Error: {e}"
