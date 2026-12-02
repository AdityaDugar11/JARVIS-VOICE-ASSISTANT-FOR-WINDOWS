"""
JARVIS GOAT — WhatsApp Automation
Send messages, files, make voice/video calls via WhatsApp Desktop.
All via pyautogui keyboard/mouse simulation.

Based on WhatsApp Desktop UI layout:
- Left panel: search bar at top, chat list below
- Right panel: chat header with contact name + Call button (dropdown)
- Bottom: "Type a message" input box
- Call dropdown: Voice (green) and Video (green) buttons
"""

import time
import os
from typing import Optional

from utils.logger import logger
from utils.error_handler import handle_errors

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


class WhatsAppControl:
    """Control WhatsApp Desktop via keyboard/mouse simulation."""

    @staticmethod
    def _open_whatsapp():
        """Open WhatsApp Desktop and wait for it to load."""
        pyautogui.press('win')
        time.sleep(1)
        pyautogui.typewrite('whatsapp', interval=0.05)
        time.sleep(1)
        pyautogui.press('enter')
        time.sleep(3)  # Wait for WhatsApp to fully open

    @staticmethod
    def _search_and_open_contact(contact: str):
        """
        Search for a contact in WhatsApp and open their chat.
        Uses the search box in the left panel.
        """
        # Click on the search area in the left panel
        # From screenshot: search is at roughly (200, 97) on 1024px-wide view
        # But WhatsApp is usually maximized so we use relative coords

        # First clear any existing search with Escape
        pyautogui.press('escape')
        time.sleep(0.3)

        # Use Ctrl+F to open search (works in WhatsApp Desktop)
        pyautogui.hotkey('ctrl', 'f')
        time.sleep(0.5)

        # Clear any existing text
        pyautogui.hotkey('ctrl', 'a')
        time.sleep(0.1)

        # Type the contact name
        if _PYPERCLIP:
            pyperclip.copy(contact)
            pyautogui.hotkey('ctrl', 'v')
        else:
            pyautogui.typewrite(contact, interval=0.05)
        time.sleep(2)  # Wait for search results to appear

        # Press Down arrow to select first result, then Enter to open
        pyautogui.press('down')
        time.sleep(0.3)
        pyautogui.press('enter')
        time.sleep(1.5)  # Wait for chat to open

    @staticmethod
    def _click_message_box():
        """Click on the 'Type a message' input box at the bottom."""
        # From screenshot: message box is at the bottom center
        # "Type a message" area — approximately bottom of screen, center
        screen_width, screen_height = pyautogui.size()
        msg_x = int(screen_width * 0.65)  # Center of the right panel
        msg_y = int(screen_height - 50)   # Bottom of screen
        pyautogui.click(msg_x, msg_y)
        time.sleep(0.3)

    @staticmethod
    @handle_errors(user_message="WhatsApp message bhejne mein problem, Boss.")
    async def send_message(contact: str, message: str) -> str:
        """Send a message to a contact via WhatsApp Desktop."""
        if not _PYAUTOGUI:
            return "pyautogui install karo: pip install pyautogui"

        logger.info(f"WhatsApp: sending message to '{contact}': {message}")

        # Open WhatsApp
        WhatsAppControl._open_whatsapp()

        # Search and open the contact's chat
        WhatsAppControl._search_and_open_contact(contact)

        # Click on the message input box
        WhatsAppControl._click_message_box()
        time.sleep(0.3)

        # Type the message using clipboard (handles Hindi/Unicode)
        if _PYPERCLIP:
            pyperclip.copy(message)
            pyautogui.hotkey('ctrl', 'v')
        else:
            pyautogui.typewrite(message, interval=0.02)
        time.sleep(0.3)

        # Press Enter to send
        pyautogui.press('enter')
        time.sleep(0.5)

        logger.info(f"WhatsApp message sent to '{contact}'")
        return f"{contact} ko message bhej diya, Boss!"

    @staticmethod
    @handle_errors(user_message="WhatsApp file bhejne mein problem, Boss.")
    async def send_file(contact: str, file_path: str = None) -> str:
        """
        Send a file to a contact via WhatsApp Desktop.
        Uses the attachment (📎) button flow for reliable file sending.
        If file_path is None, uses the currently selected/copied file.
        """
        if not _PYAUTOGUI:
            return "pyautogui install karo: pip install pyautogui"

        logger.info(f"WhatsApp: sending file to '{contact}'")

        # Step 1: Get the file path
        actual_file = None

        if file_path and os.path.exists(file_path):
            actual_file = os.path.abspath(file_path)
        else:
            # Try to get file path from clipboard
            try:
                import subprocess
                result = subprocess.run(
                    ['powershell', '-Command',
                     'Add-Type -AssemblyName System.Windows.Forms; '
                     '$files = [System.Windows.Forms.Clipboard]::GetFileDropList(); '
                     'if ($files.Count -gt 0) { $files[0] }'],
                    capture_output=True, text=True,
                    creationflags=0x08000000,
                )
                clipboard_path = result.stdout.strip()
                if clipboard_path and os.path.exists(clipboard_path):
                    actual_file = clipboard_path
                    logger.info(f"Got file from clipboard: {actual_file}")
            except Exception as e:
                logger.warning(f"Clipboard file check failed: {e}")

            # If still no file, try copying currently selected file
            if not actual_file:
                pyautogui.hotkey('ctrl', 'c')
                time.sleep(0.5)
                try:
                    import subprocess
                    result = subprocess.run(
                        ['powershell', '-Command',
                         'Add-Type -AssemblyName System.Windows.Forms; '
                         '$files = [System.Windows.Forms.Clipboard]::GetFileDropList(); '
                         'if ($files.Count -gt 0) { $files[0] }'],
                        capture_output=True, text=True,
                        creationflags=0x08000000,
                    )
                    clipboard_path = result.stdout.strip()
                    if clipboard_path and os.path.exists(clipboard_path):
                        actual_file = clipboard_path
                        logger.info(f"Got selected file: {actual_file}")
                except Exception:
                    pass

        if not actual_file:
            return "Boss, koi file select nahi hai. Pehle file select karo ya file path do."

        logger.info(f"Sending file: {actual_file}")

        # Step 2: Open WhatsApp and find the contact
        WhatsAppControl._open_whatsapp()
        WhatsAppControl._search_and_open_contact(contact)
        time.sleep(1)

        # Step 3: Click the attachment button (📎 paperclip icon)
        # In WhatsApp Desktop, the attachment button is near the message input box
        screen_width, screen_height = pyautogui.size()

        # The paperclip/attach button is typically at the left side of the message input area
        # Approximate position: left of message box, near bottom
        attach_x = int(screen_width * 0.42)  # Left side of chat panel message area
        attach_y = int(screen_height - 50)    # Bottom of screen
        
        logger.info(f"Clicking attachment button at ({attach_x}, {attach_y})")
        pyautogui.click(attach_x, attach_y)
        time.sleep(1.5)

        # Step 4: Click "Document" option in the attachment menu
        # The attachment popup shows options vertically above the button
        # "Document" is usually the first or second option from bottom
        doc_x = attach_x
        doc_y = attach_y - 80  # Document option is ~80px above
        
        logger.info(f"Clicking Document option at ({doc_x}, {doc_y})")
        pyautogui.click(doc_x, doc_y)
        time.sleep(2)

        # Step 5: In the file dialog, type the file path and press Enter
        # The Windows file dialog should be open now
        # Type the full path in the filename field
        time.sleep(1)
        
        # Clear existing text in file name field
        pyautogui.hotkey('ctrl', 'a')
        time.sleep(0.2)
        
        # Type the file path using clipboard (handles special characters)
        if _PYPERCLIP:
            pyperclip.copy(actual_file)
            pyautogui.hotkey('ctrl', 'v')
        else:
            pyautogui.typewrite(actual_file, interval=0.02)
        time.sleep(0.5)

        # Press Enter to select the file
        pyautogui.press('enter')
        time.sleep(3)  # Wait for file to upload/preview

        # Step 6: Press Enter to send
        pyautogui.press('enter')
        time.sleep(1)

        file_name = os.path.basename(actual_file)
        logger.info(f"File '{file_name}' sent to '{contact}' on WhatsApp")
        return f"{contact} ko '{file_name}' file bhej diya, Boss!"

    @staticmethod
    @handle_errors(user_message="WhatsApp call karne mein problem, Boss.")
    async def voice_call(contact: str) -> str:
        """Start a voice call with a contact on WhatsApp."""
        if not _PYAUTOGUI:
            return "pyautogui install karo: pip install pyautogui"

        logger.info(f"WhatsApp: voice calling '{contact}'")

        # Open WhatsApp and find the contact
        WhatsAppControl._open_whatsapp()
        WhatsAppControl._search_and_open_contact(contact)
        time.sleep(1)

        screen_width, screen_height = pyautogui.size()

        # ── STEP 1: Click the "Call ▾" dropdown button ──
        # From screenshot: "Call" button at top-right header
        # >>> ADJUST THESE IF BUTTON IS NOT BEING CLICKED <<<
        CALL_BTN_X = 0.86   # 86% from left edge
        CALL_BTN_Y = 0.10   # 10% from top
        call_x = int(screen_width * CALL_BTN_X)
        call_y = int(screen_height * CALL_BTN_Y)
        logger.info(f"Clicking Call button at ({call_x}, {call_y})")
        pyautogui.click(call_x, call_y)
        time.sleep(1.5)

        # ── STEP 2: Click "Voice" in the dropdown ──
        # From screenshot: green Voice button is at 70%, 27%
        VOICE_BTN_X = 0.70
        VOICE_BTN_Y = 0.27
        voice_x = int(screen_width * VOICE_BTN_X)
        voice_y = int(screen_height * VOICE_BTN_Y)
        logger.info(f"Clicking Voice button at ({voice_x}, {voice_y})")
        pyautogui.click(voice_x, voice_y)
        time.sleep(1)

        logger.info(f"Voice call initiated with '{contact}'")
        return f"{contact} ko voice call kar raha hoon, Boss!"

    @staticmethod
    @handle_errors(user_message="WhatsApp video call karne mein problem, Boss.")
    async def video_call(contact: str) -> str:
        """Start a video call with a contact on WhatsApp."""
        if not _PYAUTOGUI:
            return "pyautogui install karo: pip install pyautogui"

        logger.info(f"WhatsApp: video calling '{contact}'")

        # Open WhatsApp and find the contact
        WhatsAppControl._open_whatsapp()
        WhatsAppControl._search_and_open_contact(contact)
        time.sleep(1)

        screen_width, screen_height = pyautogui.size()

        # ── STEP 1: Click the "Call ▾" dropdown button ──
        CALL_BTN_X = 0.86
        CALL_BTN_Y = 0.10
        call_x = int(screen_width * CALL_BTN_X)
        call_y = int(screen_height * CALL_BTN_Y)
        logger.info(f"Clicking Call button at ({call_x}, {call_y})")
        pyautogui.click(call_x, call_y)
        time.sleep(1.5)

        # ── STEP 2: Click "Video" in the dropdown ──
        # From screenshot: green Video button is at 84%, 27%
        VIDEO_BTN_X = 0.84
        VIDEO_BTN_Y = 0.27
        video_x = int(screen_width * VIDEO_BTN_X)
        video_y = int(screen_height * VIDEO_BTN_Y)
        logger.info(f"Clicking Video button at ({video_x}, {video_y})")
        pyautogui.click(video_x, video_y)
        time.sleep(1)

        logger.info(f"Video call initiated with '{contact}'")
        return f"{contact} ko video call kar raha hoon, Boss!"
