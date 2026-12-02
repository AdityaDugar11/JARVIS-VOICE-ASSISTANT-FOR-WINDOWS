# JARVIS GOAT — Complete Feature Guide (Phase 1–15+ | 580 Features | PDF Master + JARVIS FINAL)

> Your fully local AI voice assistant for Windows, powered by Ollama.
> No cloud APIs. No wake word. Just speak.

---

## How to Run

```bash
# GUI Dashboard (recommended — auto-starts everything like a car ignition)
cd "c:\Users\dell\OneDrive\Desktop\JARVIS GOAT"
python ui/dashboard.py

# Voice-only Mode (terminal)
python main.py
```

---

## PHASE 1: Core Foundation (Features 1–18)

### 1. Continuous Voice Listening
| What | Details |
|---|---|
| How | No wake word needed — just speak |
| Pause | Waits 2 seconds of silence before processing |
| Mic auto-mutes | When JARVIS speaks, mic turns off automatically |
| Test | Just speak after starting JARVIS |

### 2. Exit JARVIS
| Command | What Happens |
|---|---|
| "Exit" | Stops JARVIS |
| "Bye" | Stops JARVIS |
| "Band karo" | Stops JARVIS |
| "Jarvis band karo" | Stops JARVIS |

### 3. Open Apps
| Command | What Happens |
|---|---|
| "Chrome kholo" | Opens Chrome |
| "Notepad kholo" | Opens Notepad |
| "VS Code open karo" | Opens VS Code |
| "Calculator open karo" | Opens Calculator |
| Test | Say any app name with "kholo" or "open karo" |

### 4. Close Apps
| Command | What Happens |
|---|---|
| "Chrome band karo" | Finds open Chrome → focus → closes (Alt+F4) |
| "Edge close karo" | Does NOT open the app — only closes if already running |
| Test | Open an app first, then say close |

### 5. Focus App
| Command | What Happens |
|---|---|
| "Chrome pe focus karo" | Brings Chrome to **front** without opening new instance |
| "Edge pe focus karo" | Restores if minimized → brings to top |
| Test | Minimize an app, then say focus |

### 6. System Control — Shutdown
| Command | What Happens |
|---|---|
| "Computer shut down karo" | Shuts down the PC |
| Test | Say "shut down karo" (careful — will shut down!) |

### 7. System Control — Restart
| Command | What Happens |
|---|---|
| "Computer restart karo" | Restarts the PC |

### 8. System Control — Lock
| Command | What Happens |
|---|---|
| "Computer lock karo" | Locks the screen (Win+L) |
| Test | Say "lock karo" |

### 9. System Control — Sleep
| Command | What Happens |
|---|---|
| "Sleep mode mein jao" | Puts PC to sleep |

### 10. System Status
| Command | What Happens |
|---|---|
| "System ka status batao" | Speaks CPU%, RAM%, Disk%, Battery% |
| Test | Say "system status" |

### 11. Web Search
| Command | What Happens |
|---|---|
| "Google pe Python tutorial search karo" | Opens browser with Google search |
| "Search karo machine learning" | Opens search results |
| Test | Say "search karo" with any topic |

### 12. Play Media — YouTube
| Command | What Happens |
|---|---|
| "YouTube pe Arijit Singh bajao" | Opens YouTube search for the song |
| Test | Say "YouTube pe [song name] bajao" |

### 13. Play Media — Spotify
| Command | What Happens |
|---|---|
| "Spotify pe chill music lagao" | Opens Spotify search |
| Test | Say "Spotify pe [music] lagao" |

### 14. File Operations — Create
| Command | What Happens |
|---|---|
| "Desktop pe test.txt banao" | Creates a new file |
| Test | Say "file banao" with a name |

### 15. File Operations — Delete
| Command | What Happens |
|---|---|
| "test.txt delete karo" | Deletes the file |

### 16. File Operations — Rename
| Command | What Happens |
|---|---|
| "test.txt ka naam new.txt karo" | Renames file |

### 17. File Operations — Open
| Command | What Happens |
|---|---|
| "test.txt kholo" / "ye file open karo" | Opens the file in default app |

### 18. Keyboard Shortcuts
| Command | What Happens |
|---|---|
| "Alt Tab dabao" | Presses Alt+Tab |
| "Ctrl C dabao" | Presses Ctrl+C (copy) |
| "Win D dabao" | Presses Win+D (show desktop) |
| "Ctrl Z dabao" | Presses Ctrl+Z (undo) |
| Test | Say any key combo with "dabao" |

---

## PHASE 2: Advanced Automation (Features 19–31)

### 19. Type Text (at cursor — NO notepad) 
| Command | What Happens |
|---|---|
| "Ye type karo: Hello World" | Types text wherever cursor is — does NOT open notepad |
| "Type karo: meeting at 3pm" | Just types at current position |
| Test | Click somewhere first, then say "type karo" |

### 20. Type in Notepad (opens Notepad + types)
| Command | What Happens |
|---|---|
| "Notepad mein type karo: Hello" | Opens Notepad → types text inside |
| "Apna introduction notepad mein likho" | Opens Notepad → types JARVIS intro |
| Test | Say anything with "notepad" + "type/likho" |

### 21. Code Generation — Notepad
| Command | What Happens |
|---|---|
| "Python mein calculator banao notepad mein" | Generates code → opens Notepad → pastes |
| Test | Say "calculator banao notepad mein" |

### 22. Code Generation — VS Code
| Command | What Happens |
|---|---|
| "Ek website banao" | Creates project folder (HTML/CSS/JS) → opens in VS Code |
| "Portfolio website banao" | Multi-file project → VS Code |
| Test | Say "website banao" |

### 23. Screenshot
| Command | What Happens |
|---|---|
| "Screenshot lo" | Takes screenshot → saves → auto-opens the image |
| Test | Say "screenshot lo" |

### 24. Screen Analysis (AI Vision)
| Command | What Happens |
|---|---|
| "Screen pe kya hai batao" | Takes screenshot → AI Vision analyzes → JARVIS speaks result |
| "Screen analyze karo" | Vision AI describes what's on screen |
| Test | Open any page, then say "screen analyze karo" |

### 25. Screen Translation
| Command | What Happens |
|---|---|
| "Page ko Hindi mein translate karo" | Takes screenshot → AI translates → creates Word doc |
| "Screen ko English mein translate karo" | Translates visible content |
| Test | Open any page, then say "translate karo" |

### 26. Volume Control
| Command | What Happens |
|---|---|
| "Volume up" | Increases volume (5 steps) |
| "Volume down" | Decreases volume (5 steps) |
| "Volume mute" | Mutes/unmutes |
| "Volume 50 karo" | Sets volume to 50% |
| Test | Say "volume up" or "volume down" |

### 27. Brightness Control
| Command | What Happens |
|---|---|
| "Brightness 70 karo" | Sets screen brightness to 70% |
| "Brightness badhao" | Increases brightness |
| Test | Say "brightness 50 karo" |

### 28. Scrolling
| Command | What Happens |
|---|---|
| "Neeche scroll karo" | Scrolls down |
| "Upar scroll karo" | Scrolls up |
| "Start scrolling" | Starts continuous auto-scrolling down |
| "Stop scrolling" | Stops auto-scrolling |
| Test | Open a long page, say "start scrolling" then "stop scrolling" |

### 29. WhatsApp — Send Message
| Command | What Happens |
|---|---|
| "Kushal ko hi message karo" | Opens WhatsApp → searches Kushal → types "hi" → sends |
| "Ravi ko meeting at 3pm bhejo" | Opens WhatsApp → finds Ravi → types message → sends |
| Test | Say "[name] ko [message] bhejo" |

### 30. WhatsApp — Send File
| Command | What Happens |
|---|---|
| "Ye file Kushal ko bhejo" | Copies selected file → opens WhatsApp → pastes → sends |
| Test | Select a file first, then say "[name] ko file bhejo" |

### 31. WhatsApp — Voice Call
| Command | What Happens |
|---|---|
| "Kushal ko voice call karo" | Opens WhatsApp → finds contact → clicks Call → Voice |
| Test | Say "[name] ko voice call karo" |

### 32. WhatsApp — Video Call
| Command | What Happens |
|---|---|
| "Kushal ko video call karo" | Opens WhatsApp → finds contact → clicks Call → Video |
| Test | Say "[name] ko video call karo" |

### 33. Telegram Bot (Remote Control)
| What | Details |
|---|---|
| How | Control JARVIS remotely from Telegram |
| Version | python-telegram-bot v13.15 |
| Test | Set up Telegram bot token in config |

### 34. Learning (Pattern Memory)
| What | Details |
|---|---|
| How | Auto-learns which command maps to which action |
| Storage | SQLite database |
| Test | Use JARVIS normally — it learns over time |

### 35. Conversation (Natural Chat)
| Command | What Happens |
|---|---|
| "Kya haal hai?" | Natural Hinglish conversation |
| "Joke sunao" | Tells a joke |
| "Aaj mausam kaisa hai?" | Chats naturally |
| Test | Just talk to JARVIS like a friend |

---

## PHASE 3: Smart Features (Features 36–43)

### 36. Timer
| Command | What Happens |
|---|---|
| "10 second ka timer lagao" | Countdown → JARVIS announces when done |
| "5 minute ka timer lagao" | 5 minute countdown |
| Test | Say "10 second ka timer lagao" |

### 37. Reminder
| Command | What Happens |
|---|---|
| "30 minute mein meeting yaad dilana" | Voice reminder after 30 minutes |
| "5 minute mein chai yaad dilana" | Reminder fires and speaks |
| Test | Say "1 minute mein yaad dilana" |

### 38. List Reminders
| Command | What Happens |
|---|---|
| "Sab reminders dikhao" | Lists all active reminders |

### 39. Quick Notes — Save
| Command | What Happens |
|---|---|
| "Note karo: groceries lani hai" | Saves note to database |
| "Ye likh lo: meeting 3 baje hai" | Saves note |
| Test | Say "note karo" with any text |

### 40. Quick Notes — List & Search
| Command | What Happens |
|---|---|
| "Sab notes dikhao" | Lists all saved notes |
| "Notes mein meeting search karo" | Searches notes for keyword |

### 41. Window Snap
| Command | What Happens |
|---|---|
| "Window left mein snap karo" | Snaps window to left half |
| "Window right mein snap karo" | Snaps to right half |
| "Maximize karo" | Maximizes window |
| "Minimize karo" | Minimizes window |
| Test | Open a window, say "window left mein snap karo" |

### 42. Minimize All / Show Desktop
| Command | What Happens |
|---|---|
| "Sab windows minimize karo" | Presses Win+D (shows desktop) |
| "Desktop dikhao" | Same — minimizes all |
| Test | Open a few windows, say "sab minimize karo" |

### 43. Task View
| Command | What Happens |
|---|---|
| "Task view dikhao" | Presses Win+Tab (shows all windows) |
| Test | Say "task view dikhao" |

### 44. Virtual Desktop — Create
| Command | What Happens |
|---|---|
| "Naya desktop banao" | Creates new virtual desktop |
| Test | Say "naya desktop banao" |

### 45. Virtual Desktop — Switch
| Command | What Happens |
|---|---|
| "Next desktop pe jao" | Switches to next virtual desktop |
| "Previous desktop pe jao" | Switches to previous desktop |
| Test | Create a desktop first, then switch |

---

## PHASE 4: GUI Dashboard (Feature 46)

### 46. GUI Dashboard
| Feature | Details |
|---|---|
| Auto-start | Engine + voice starts like a car ignition |
| Run | `python ui/dashboard.py` |
| Dark theme | Neon cyan accents, glass-morphic panels |
| System stats | Live CPU, RAM, Disk, Battery cards (color-coded green/yellow/red) |
| Command input | Type commands → JARVIS processes them |
| History panel | Scrollable log of all voice + typed commands |
| Activity log | Real-time JARVIS status updates |
| Quick actions | Screenshot, Volume Up/Down, System Status, Show Desktop buttons |
| Start/Stop | Toggle JARVIS engine from UI button |
| Test | Run `python ui/dashboard.py` and interact |

---

## PHASE 5: Intelligence (Features 47–53)

### 47. Install App (via winget)
| Command | What Happens |
|---|---|
| "Chrome install karo" | Downloads and installs via **winget** (silent) |
| "Discord install karo" | winget auto-installs |
| "Git install karo" | winget installs Git |
| Test | Say "Discord install karo" |

### 48. Install App (via Microsoft Store)
| Command | What Happens |
|---|---|
| "Hill Climb Racing install karo" | Opens **Microsoft Store** → searches → shows install page |
| "Minecraft install karo store se" | Opens Store search |
| Test | Say "Hill Climb Racing install karo Microsoft Store se" |

### 49. Install App (via Browser — fallback)
| Command | What Happens |
|---|---|
| "Photoshop download karo" | Opens browser → Google search for official download |
| Test | Say "Photoshop download karo" |

### 50. Uninstall App
| Command | What Happens |
|---|---|
| "Chrome uninstall karo" | Removes app via winget silently |
| "Discord hata do" | Uninstalls Discord |
| Test | Say "Discord uninstall karo" |

### 51. Face Mood Detection (Single Shot)
| Command | What Happens |
|---|---|
| "Mera mood kya hai?" | Camera snapshot → DeepFace analyzes → mood-based greeting |
| "Mera face check karo" | Detects emotion: happy/sad/angry/surprise/neutral |
| Test | Say "mera mood kya hai" (camera must be available) |

### 52. Live Face Detection (Camera Feed)
| Command | What Happens |
|---|---|
| "Face detection start karo" | Opens camera feed with face bounding box + emotion label |
| "Face detection band karo" | Stops the live camera |
| Duration | Default 30 seconds, press Q to quit early |
| Test | Say "face detection start karo" |

### 53. Smart Greeting (Face-based)
| Command | What Happens |
|---|---|
| "Smart greeting do" | Detects face → analyzes mood → Hinglish greeting based on emotion |
| Moods | Happy, Sad, Angry, Surprise, Fear, Neutral, Disgust |
| Test | Say "smart greeting do" |

---

## PHASE 6: Automation Hub (Features 54–63)

### 54. Organize Folder
| Command | What Happens |
|---|---|
| "Ye folder organize karo" | Sorts files into subfolders by type (Images, Videos, Documents, Code, Music, Archives, etc) |
| "Downloads folder organize karo" | Organizes specific folder |
| Auto-detect | If no path given, detects currently open Explorer folder |
| Categories | Images, Videos, Music, Documents, Text, Code, Archives, Programs, Fonts, Design, Shortcuts |
| Test | Open a folder with mixed files, say "folder organize karo" |

### 55. Analyze Folder
| Command | What Happens |
|---|---|
| "Ye folder analyze karo" | Shows file distribution WITHOUT moving anything |
| "Folder mein kitni files hain" | Counts files by category + total size |
| Test | Say "folder analyze karo" |

### 56. Clipboard History — View
| Command | What Happens |
|---|---|
| "Clipboard history dikhao" | Shows last 10 copied items with timestamps |
| "Clipboard history 5" | Shows last 5 items |
| Auto-monitor | Runs in background, tracks every Ctrl+C automatically |
| Test | Copy a few things, then say "clipboard history dikhao" |

### 57. Clipboard History — Paste Previous
| Command | What Happens |
|---|---|
| "Clipboard se 3rd item paste karo" | Pastes the 3rd most recent copied item |
| Test | Copy multiple things, then say "clipboard se 2nd item paste karo" |

### 58. Clipboard History — Search
| Command | What Happens |
|---|---|
| "Clipboard mein hello search karo" | Searches clipboard history for "hello" |
| Test | Copy text containing target word, then search |

### 59. Clipboard History — Clear
| Command | What Happens |
|---|---|
| "Clipboard history clear karo" | Clears all clipboard history |

### 60. OCR — Read Text from Screen
| Command | What Happens |
|---|---|
| "Screen pe kya likha hai padho" | Takes screenshot → extracts text via OCR |
| "Screen se text padho" | OCR reads visible text |
| Uses | Tesseract / EasyOCR |
| Test | Open a page with text, say "screen se text padho" |

### 61. OCR — Read Text from Image
| Command | What Happens |
|---|---|
| "Is image se text padho" | Extracts text from an image file |
| Test | Point to an image file path |

### 62. Voice Macros — Create
| Command | What Happens |
|---|---|
| "Jab main 'good morning' bolu toh Chrome khol dena" | Creates a macro: trigger "good morning" → opens Chrome |
| "Macro banao: 'work mode' bolu toh VS Code open karo" | Custom shortcut |
| Test | Say "macro banao" with trigger and action |

### 63. Voice Macros — List & Delete
| Command | What Happens |
|---|---|
| "Sab macros dikhao" | Lists all saved voice macros |
| "Good morning wala macro delete karo" | Removes that macro |
| Test | Create a macro first, then list/delete |

### 64. Schedule Task — Time Based
| Command | What Happens |
|---|---|
| "Roz subah 9 baje Chrome khol dena" | Schedules: open Chrome daily at 9:00 AM |
| "10 minute baad reminder de dena" | Runs command after delay |
| Repeat | Supports "daily", "hourly", "once" |
| Test | Say "5 minute baad Chrome khol dena" |

### 65. Schedule Task — List & Cancel
| Command | What Happens |
|---|---|
| "Sab scheduled tasks dikhao" | Lists all active scheduled tasks |
| "Pehla task cancel karo" | Cancels task #1 |
| Test | Schedule something first, then list |

---

## Quick Test Checklist (All Phases)

### Phase 1 Tests
| # | Feature | Command to Test |
|---|---|---|
| 1 | Voice | Start JARVIS and speak |
| 2 | Open app | "Chrome kholo" |
| 3 | Close app | "Chrome band karo" |
| 4 | Focus app | "Chrome pe focus karo" |
| 5 | Lock | "Lock karo" |
| 6 | System status | "System ka status batao" |
| 7 | Web search | "Google pe AI search karo" |
| 8 | Play YouTube | "YouTube pe Arijit Singh bajao" |
| 9 | Keyboard | "Alt Tab dabao" |

### Phase 2 Tests
| # | Feature | Command to Test |
|---|---|---|
| 10 | Type text | "Ye type karo: Hello World" |
| 11 | Type in notepad | "Notepad mein apna introduction likho" |
| 12 | Code gen | "Python calculator banao notepad mein" |
| 13 | Screenshot | "Screenshot lo" |
| 14 | Screen analyze | "Screen analyze karo" |
| 15 | Volume | "Volume up" |
| 16 | Scrolling | "Start scrolling" then "Stop scrolling" |
| 17 | WhatsApp msg | "Kushal ko hi message karo" |
| 18 | WhatsApp call | "Kushal ko voice call karo" |

### Phase 3 Tests
| # | Feature | Command to Test |
|---|---|---|
| 19 | Timer | "10 second ka timer lagao" |
| 20 | Reminder | "1 minute mein yaad dilana" |
| 21 | Notes | "Note karo: test note" |
| 22 | Window snap | "Window left mein snap karo" |
| 23 | Minimize all | "Sab minimize karo" |
| 24 | Task view | "Task view dikhao" |
| 25 | Virtual desktop | "Naya desktop banao" |

### Phase 4 Tests
| # | Feature | Command to Test |
|---|---|---|
| 26 | GUI Dashboard | `python ui/dashboard.py` |
| 27 | Type command | Type in the command input box |
| 28 | Quick actions | Click Screenshot/Volume buttons |

### Phase 5 Tests
| # | Feature | Command to Test |
|---|---|---|
| 29 | Install app | "Discord install karo" |
| 30 | Store app | "Hill Climb Racing install karo store se" |
| 31 | Uninstall | "Discord uninstall karo" |
| 32 | Mood detect | "Mera mood kya hai?" |
| 33 | Live face | "Face detection start karo" |

### Phase 6 Tests
| # | Feature | Command to Test |
|---|---|---|
| 34 | Organize folder | Open Downloads, say "folder organize karo" |
| 35 | Analyze folder | "Folder analyze karo" |
| 36 | Clipboard history | Copy 3 things, say "clipboard history dikhao" |
| 37 | Clipboard paste | "Clipboard se 2nd item paste karo" |
| 38 | OCR screen | "Screen se text padho" |
| 39 | Create macro | "Macro banao good morning bolu toh Chrome kholo" |
| 40 | List macros | "Sab macros dikhao" |
| 41 | Schedule task | "5 minute baad Chrome khol dena" |
| 42 | List tasks | "Sab tasks dikhao" |
| 43 | Send email | "maheshdugar@gmail.com ko leave email bhejo" |
| 44 | Real-time data | "Rajasthan ka CM kaun hai?" |
| 45 | Hindi speech | Ask something that JARVIS replies in Hindi |
| 46 | Clean speech | Check JARVIS does not read symbols like ! # $ * |

---

## PHASE 6 Extended: Email, Real-Time Data, TTS Fix (Features 66–70)

### 66. Send Email (Direct)
| Command | What Happens |
|---|---|
| "adidugar7@gmail.com se maheshdugar@gmail.com ko email bhejo" | Sends a direct email |
| "Subject: Meeting" | You provide subject and body |
| Test | Say "email bhejo [email] ko about [topic]" |

### 67. Auto-Compose Email (Leave, Formal, Complaint)
| Command | What Happens |
|---|---|
| "maheshdugar@gmail.com ko leave ka email bhejo, reason not well" | Auto-composes leave letter and sends |
| "principal ko complaint email bhejo about canteen" | Composes formal complaint |
| Email Types | leave, formal, casual, complaint, general |
| From | adidugar7@gmail.com (auto) |
| Test | Say "maheshdugar@gmail.com ko leave email bhejo kal ke liye, tabiyat kharab hai" |

### 68. Real-Time Data (Live Web Search)
| Command | What Happens |
|---|---|
| "Rajasthan ka CM kaun hai?" | Searches web for current info, then answers accurately |
| "Aaj ka weather kaisa hai?" | Gets live weather info |
| "IPL score kya hai?" | Searches for latest scores |
| How | DuckDuckGo API + Wikipedia, data injected into LLM context |
| Keywords | who is, kaun hai, current, today, latest, score, weather, price, news |
| Test | Ask any current affairs question |

### 69. Clean Speech (TTS Fix)
| What | Details |
|---|---|
| Fixed | JARVIS no longer reads symbols like ! # $ ^ * _ - = + | ~ ` |
| Math | Symbols are kept ONLY in math/calculation context |
| How | Text cleaning before TTS removes non-speakable characters |
| Test | Ask JARVIS anything, verify no symbols are spoken |

### 70. Hindi Language TTS Support
| What | Details |
|---|---|
| Fixed | JARVIS can now read Hindi text properly |
| Voice | en-IN-PrabhatNeural (reads both Hindi + English natively) |
| Detection | Auto-detects language (70% threshold for Hindi script) |
| Test | Ask something in Hindi, JARVIS should speak it correctly |

---

## Quick Test Checklist (All Phases)

### Phase 1 Tests
| # | Feature | Command to Test |
|---|---|---|
| 1 | Voice | Start JARVIS and speak |
| 2 | Open app | "Chrome kholo" |
| 3 | Close app | "Chrome band karo" |
| 4 | Focus app | "Chrome pe focus karo" |
| 5 | Lock | "Lock karo" |
| 6 | System status | "System ka status batao" |
| 7 | Web search | "Google pe AI search karo" |
| 8 | Play YouTube | "YouTube pe Arijit Singh bajao" |
| 9 | Keyboard | "Alt Tab dabao" |

### Phase 2 Tests
| # | Feature | Command to Test |
|---|---|---|
| 10 | Type text | "Ye type karo: Hello World" |
| 11 | Type in notepad | "Notepad mein apna introduction likho" |
| 12 | Code gen | "Python calculator banao notepad mein" |
| 13 | Screenshot | "Screenshot lo" |
| 14 | Screen analyze | "Screen analyze karo" |
| 15 | Volume | "Volume up" |
| 16 | Scrolling | "Start scrolling" then "Stop scrolling" |
| 17 | WhatsApp msg | "Kushal ko hi message karo" |
| 18 | WhatsApp call | "Kushal ko voice call karo" |

### Phase 3 Tests
| # | Feature | Command to Test |
|---|---|---|
| 19 | Timer | "10 second ka timer lagao" |
| 20 | Reminder | "1 minute mein yaad dilana" |
| 21 | Notes | "Note karo: test note" |
| 22 | Window snap | "Window left mein snap karo" |
| 23 | Minimize all | "Sab minimize karo" |
| 24 | Task view | "Task view dikhao" |
| 25 | Virtual desktop | "Naya desktop banao" |

### Phase 4 Tests
| # | Feature | Command to Test |
|---|---|---|
| 26 | GUI Dashboard | `python ui/dashboard.py` |
| 27 | Type command | Type in the command input box |
| 28 | Quick actions | Click Screenshot/Volume buttons |

### Phase 5 Tests
| # | Feature | Command to Test |
|---|---|---|
| 29 | Install app | "Discord install karo" |
| 30 | Store app | "Hill Climb Racing install karo store se" |
| 31 | Uninstall | "Discord uninstall karo" |
| 32 | Mood detect | "Mera mood kya hai?" |
| 33 | Live face | "Face detection start karo" |

### Phase 6 Tests
| # | Feature | Command to Test |
|---|---|---|
| 34 | Organize folder | Open Downloads, say "folder organize karo" |
| 35 | Analyze folder | "Folder analyze karo" |
| 36 | Clipboard history | Copy 3 things, say "clipboard history dikhao" |
| 37 | Clipboard paste | "Clipboard se 2nd item paste karo" |
| 38 | OCR screen | "Screen se text padho" |
| 39 | Create macro | "Macro banao good morning bolu toh Chrome kholo" |
| 40 | List macros | "Sab macros dikhao" |
| 41 | Schedule task | "5 minute baad Chrome khol dena" |
| 42 | List tasks | "Sab tasks dikhao" |
| 43 | Send email | "maheshdugar@gmail.com ko leave email bhejo" |
| 44 | Real-time data | "Rajasthan ka CM kaun hai?" |
| 45 | Hindi speech | Ask in Hindi, verify JARVIS reads it |
| 46 | Clean speech | Verify no symbols are spoken |

---

## PHASE 7: Full-Stack Web Builder (Features 71–78)

### 71. Build Website (Full-Stack Auto-Design)
| Command | What Happens |
|---|---|
| "Ek portfolio website banao" | Generates complete website (HTML+CSS+JS) with auto-design |
| "React mein ecommerce website banao" | Scaffolds Vite + React app, installs deps, writes App.jsx |
| "Landing page banao startup ke liye" | Builds landing page with gradient, animations, responsive |
| "Portfolio banao kiwi and night colors mein aur gemola font use karo" | Dynamically creates custom color palette & typography based on your prompt |
| Auto-Design | Randomly selects color palette + fonts if not specified |
| Auto-Deploy | Opens in VS Code + deploys on localhost (port 5173 for React, random for HTML) + opens browser |
| Test | Say "portfolio website banao" |

### 72. Website Types (Auto-Detect)
| Type | Description |
|---|---|
| portfolio | Personal portfolio with hero, about, skills, projects, contact |
| landing | Startup/product landing page with features, pricing, CTA |
| blog | Blog/magazine with featured posts, grid layout, sidebar |
| ecommerce | E-commerce storefront with products, categories, newsletter |
| dashboard | Admin/analytics dashboard with stats, charts, tables |
| restaurant | Restaurant/cafe with menu, gallery, reviews, reservation |
| saas | SaaS product page with how-it-works, pricing, FAQ |
| Test | Say "ecommerce website banao" or "dashboard banao" |

### 73. Color Palettes (6 Themes)
| Palette | Colors |
|---|---|
| modern_dark | Cyan + Purple on dark (default) |
| ocean_blue | Teal/Aqua + Blue on navy |
| sunset_warm | Orange + Yellow on deep purple |
| forest_green | Green + Mint on dark green |
| clean_light | Blue + Purple on white |
| cyberpunk | Magenta + Cyan + Yellow on black |
| Test | Say "list palettes" or "ocean blue theme mein website banao" |

### 74. Auto-Deploy to Localhost
| What | Details |
|---|---|
| How | Python HTTP server starts automatically |
| Preview | Opens http://localhost:PORT in browser |
| Port | Random port between 3000-9000 |
| Test | Build any website, it auto-opens in browser |

### 75. Stop Web Server
| Command | What Happens |
|---|---|
| "Web server band karo" | Stops the localhost preview server |
| Test | Say "web server band karo" |

### 76. List Web Projects
| Command | What Happens |
|---|---|
| "Sab web projects dikhao" | Lists all JARVIS-built websites |
| Path | ~/Desktop/JarvisWebProjects/ |
| Test | Say "sab web projects dikhao" |

### 77. List Color Palettes
| Command | What Happens |
|---|---|
| "Color palettes dikhao" | Shows all 6 available themes |
| Test | Say "list palettes" |

| "Website types dikhao" | Shows all 7 available website templates |
| Test | Say "list website types" |

### 79. Presentation Maker (.pptx)
| Command | What Happens |
|---|---|
| "AI par presentation banao" | Prompts LLM for layout and generates a real PowerPoint `.pptx` file |
| Features | Theme support (light/dark), handles bullets, auto-opens the file |
| Output | Saves in `~/Desktop/JarvisPresentations/` and double-clicks it |
| Test | Say "3 slide ka presentation banao Python ke upar dark theme mein" |

### 80. AI Image Generation
| Command | What Happens |
|---|---|
| "Ek futuristic city ki image banao" | Generates a 1024x1024 AI image using Pollinations.ai (free) |
| "Cute cat ki anime image banao" | Generates styled image with anime art style |
| Custom Resolution | Say "1920x1080 ki landscape image banao" |
| Auto-opens | Generated image opens automatically |
| Output | Saves in `~/Desktop/JarvisMedia/` |
| Test | Say "ek sunset ki image banao" |

### 81. Image Art Styles (10 styles)
| Style | Description |
|---|---|
| realistic | Ultra photorealistic |
| anime | Japanese animation style |
| oil_painting | Textured oil painting |
| watercolor | Soft watercolor art |
| pixel_art | Retro 8-bit game art |
| 3d_render | Cinema 4D / Octane quality |
| cyberpunk | Neon futuristic city |
| sketch | Pencil sketch |
| vintage | Retro film photography |
| comic | Pop art / comic book |
| Test | Say "cyberpunk style mein robot ki image banao" |

### 82. List Generated Media
| Command | What Happens |
|---|---|
| "Sab images dikhao" | Lists all generated images with file sizes |
| Test | Say "sab media dikhao" |

### 83. List Image Styles
| Command | What Happens |
|---|---|
| "Image styles dikhao" | Shows all 10 available art styles |
| Test | Say "image styles dikhao" |

### 84. Website Cloning
| Command | What Happens |
|---|---|
| "Is website ko clone karo https://example.com" | Fetches the page HTML, recreates it via LLM |
| Features | Preserves colors, fonts, layout, animations |
| Output | Creates index.html + style.css + script.js, deploys to localhost |
| Test | Say "clone this website https://www.utopiatokyo.com/" |

---

## Quick Test Checklist (All Phases)

### Phase 1 Tests
| # | Feature | Command to Test |
|---|---|---|
| 1 | Voice | Start JARVIS and speak |
| 2 | Open app | "Chrome kholo" |
| 3 | Close app | "Chrome band karo" |
| 4 | Focus app | "Chrome pe focus karo" |
| 5 | Lock | "Lock karo" |
| 6 | System status | "System ka status batao" |
| 7 | Web search | "Google pe AI search karo" |
| 8 | Play YouTube | "YouTube pe Arijit Singh bajao" |
| 9 | Keyboard | "Alt Tab dabao" |

### Phase 2 Tests
| # | Feature | Command to Test |
|---|---|---|
| 10 | Type text | "Ye type karo: Hello World" |
| 11 | Type in notepad | "Notepad mein apna introduction likho" |
| 12 | Code gen | "Python calculator banao notepad mein" |
| 13 | Screenshot | "Screenshot lo" |
| 14 | Screen analyze | "Screen analyze karo" |
| 15 | Volume | "Volume up" |
| 16 | Scrolling | "Start scrolling" then "Stop scrolling" |
| 17 | WhatsApp msg | "Kushal ko hi message karo" |
| 18 | WhatsApp call | "Kushal ko voice call karo" |

### Phase 3 Tests
| # | Feature | Command to Test |
|---|---|---|
| 19 | Timer | "10 second ka timer lagao" |
| 20 | Reminder | "1 minute mein yaad dilana" |
| 21 | Notes | "Note karo: test note" |
| 22 | Window snap | "Window left mein snap karo" |
| 23 | Minimize all | "Sab minimize karo" |
| 24 | Task view | "Task view dikhao" |
| 25 | Virtual desktop | "Naya desktop banao" |

### Phase 4 Tests
| # | Feature | Command to Test |na
|---|---|---|
| 26 | GUI Dashboard | `python ui/dashboard.py` |
| 27 | Type command | Type in the command input box |
| 28 | Quick actions | Click Screenshot/Volume buttons |

### Phase 5 Tests
| # | Feature | Command to Test |
|---|---|---|
| 29 | Install app | "Discord install karo" |
| 30 | Store app | "Hill Climb Racing install karo store se" |
| 31 | Uninstall | "Discord uninstall karo" |
| 32 | Mood detect | "Mera mood kya hai?" |
| 33 | Live face | "Face detection start karo" |

### Phase 6 Tests
| # | Feature | Command to Test |
|---|---|---|
| 34 | Organize folder | Open Downloads, say "folder organize karo" |
| 35 | Analyze folder | "Folder analyze karo" |
| 36 | Clipboard history | Copy 3 things, say "clipboard history dikhao" |
| 37 | Clipboard paste | "Clipboard se 2nd item paste karo" |
| 38 | OCR screen | "Screen se text padho" |
| 39 | Create macro | "Macro banao good morning bolu toh Chrome kholo" |
| 40 | List macros | "Sab macros dikhao" |
| 41 | Schedule task | "5 minute baad Chrome khol dena" |
| 42 | List tasks | "Sab tasks dikhao" |
| 43 | Send email | "maheshdugar@gmail.com ko leave email bhejo" |
| 44 | Real-time data | "Rajasthan ka CM kaun hai?" |
| 45 | Hindi speech | Ask in Hindi, verify JARVIS reads it |
| 46 | Clean speech | Verify no symbols are spoken |

### Phase 7 Tests
| # | Feature | Command to Test |
|---|---|---|
| 47 | Build website | "Portfolio website banao" |
| 48 | With theme | "Cyberpunk theme mein landing page banao" |
| 49 | Specific type | "Restaurant ka website banao" |
| 50 | Stop server | "Web server band karo" |
| 51 | List projects | "Sab web projects dikhao" |
| 52 | List palettes | "Color palettes dikhao" |
| 53 | List types | "Website types dikhao" |
| 54 | Make Presentation| "AI par presentation banao 3 slides ka" |
| 55 | Generate Image | "Ek sunset ki image banao" |
| 56 | Styled Image | "Anime style mein robot ki image banao" |
| 57 | List media | "Sab images dikhao" |
| 58 | List styles | "Image styles dikhao" |
| 59 | Clone website | "Clone this website https://example.com" |

---

## Tech Stack
| Component | Technology |
|---|---|
| LLM | Ollama (gpt-oss:120b-cloud) |
| Vision | qwen3-vl:235b-cloud |
| TTS | Edge TTS (en-IN-PrabhatNeural — Hinglish) |
| STT | Google Speech Recognition (2s pause) |
| GUI | CustomTkinter (Phase 4) |
| Face Detection | OpenCV + Histogram Comparison |
| Face Mesh | MediaPipe Face Mesh (fatigue/stress) |
| Hand Tracking | MediaPipe Hands (gesture control) |
| Security | SHA-256 PIN hashing + face biometrics |
| App Install | winget (v1.28) + Microsoft Store |
| Clipboard | pyperclip + background monitor |
| OCR | pytesseract / easyocr |
| File Organize | 12+ file categories (auto-sort) |
| Email | Gmail SMTP + App Password |
| Real-time Data | DuckDuckGo API + Wikipedia API |
| Web Builder | React/Vite automation + Auto-design |
| Website Cloner | Scrapes HTML, recreates via LLM, auto-deploys |
| PPTX Maker | python-pptx |
| AI Images | Pollinations.ai (free, no API key, Flux model) |
| Telegram | python-telegram-bot v13.15 |
| Desktop | pyautogui, psutil, pynput |
| Screen Share | pyautogui screenshots + vision model |
| GPS Tracking | IP geolocation (ipinfo.io) |
| Database | SQLite (memory + macros + schedules) |
| Language | Hinglish (Hindi + English) |

---

**Total Features: 110**
**Phases Complete: 9 of 10**

---

## PHASE 2: Biometric Security Fortress (Features 85–94)

### 85. Lock Screen + PIN Unlock
| What | Details |
|---|---|
| How | JARVIS starts with lock screen overlay |
| PIN | 6-digit numeric PIN (SHA-256 hashed) |
| Keyboard | Type PIN directly or use on-screen numpad |
| Backspace | ⌫ button on numpad or keyboard backspace |
| Auto-submit | PIN auto-submits after 6 digits |

### 86. Face Unlock
| What | Details |
|---|---|
| How | Lock screen camera scans every 2 seconds |
| Auto-unlock | Owner face recognized → auto unlocks |
| Tech | FaceMemory (OpenCV histogram comparison) |

### 87. Intruder Detection
| What | Details |
|---|---|
| Trigger | 3 wrong PIN attempts |
| Camera | Auto-captures intruder's face |
| Screenshot | Takes desktop screenshot |
| Telegram | Sends alert + photo + screenshot to admin |
| Email | Sends security alert to configured email |
| Log | Events in config/security.json |

### 88. Auto-Lock
| What | Details |
|---|---|
| How | Owner face not seen for 5 minutes → auto-lock |
| Check | Every 30 seconds |

### 89. Manual Lock
| Command | What Happens |
|---|---|
| "Lock yourself" / "Band ho ja" | JARVIS locks |
| 🔐 Lock button | Click in controls |

### 90. Change PIN
| Command | What Happens |
|---|---|
| "Change my PIN" | Asks old + new PIN |

### 91. Live Screen Sharing
| What | Details |
|---|---|
| How | Click 🖥️ Screen button |
| Analysis | Captures screen every 10s |
| Smart | Only analyzes when content changes |
| Context | JARVIS knows what's on screen |

### 92. Screen Context
| Command | What Happens |
|---|---|
| "What's on my screen?" | Describes current app/content |
| "Screen pe kya hai?" | Vision model describes screen |

### 93. GPS Tracking
| Command | What Happens |
|---|---|
| "Where is my laptop?" | IP geolocation |
| "Send my location" | Sends to Telegram |

### 94. Security Setup
| What | Details |
|---|---|
| First launch | Wizard: PIN + name + face learn |
| Config | Stored in config/security.json |

---

## PHASE 3: Omniscient Vision (Features 95–110)

### 95. Ambient Vision
| Command | What Happens |
|---|---|
| "Ambient vision on" | Continuous camera awareness |
| "Ambient vision off" | Stop monitoring |
| Analysis | Every 15 seconds: faces, fatigue, stress, mood |

### 96. Fatigue Detection
| What | Details |
|---|---|
| Tech | MediaPipe Face Mesh + Eye Aspect Ratio |
| Detects | Droopy eyes, yawning |
| Suggestion | "Boss, break le lo?" |

### 97. Stress Detection
| What | Details |
|---|---|
| Tech | Brow position analysis via MediaPipe |
| Suggestion | "Calming music play karoon?" |

### 98. Mood Tracking
| Command | What Happens |
|---|---|
| "Mood summary" | Daily breakdown: neutral/tired/stressed |
| Auto-log | Every 15s when ambient ON |

### 99. Person Counting
| What | Details |
|---|---|
| How | OpenCV face cascade counting |
| Group mode | Auto when >1 person detected |

### 100. Object Memory — Remember
| Command | What Happens |
|---|---|
| "Remember my keys are on desk" | Saves object + location + time |
| Camera | Optional snapshot saved |

### 101. Object Memory — Find
| Command | What Happens |
|---|---|
| "Where are my keys?" | "Last seen on desk at 3:42 PM" |
| "List objects" | All tracked objects |

### 102. Object Memory — Forget
| Command | What Happens |
|---|---|
| "Forget my keys" | Removes from memory |

### 103. Describe Scene
| Command | What Happens |
|---|---|
| "What do you see?" | Describes camera view |
| "Camera mein kya hai?" | People + objects + environment |

### 104. Read Document
| Command | What Happens |
|---|---|
| "Read this document" | OCR from paper in camera |
| "Whiteboard padho" | Handwriting to text |

### 105. Receipt Scanning
| Command | What Happens |
|---|---|
| "Scan this receipt" | Extracts vendor, items, total |

### 106–110. Gesture Control
| Gesture | Action |
|---|---|
| 👍 Thumbs up | Confirm |
| ✋ Open hand | Stop speaking |
| ☝️ Point up | Volume up |
| 👇 Point down | Volume down |
| ✊ Fist | Mute |
| 🤙 Call sign | Make a call |

---

## PHASE 4: Deep Learning Personality (Features 111–135)

### 111. Real-Time Emotion Detection
| What | Details |
|---|---|
| How | Detects emotion from text using keyword + pattern matching |
| Emotions | happy, sad, frustrated, excited, tired, stressed, curious, grateful |
| Language | Supports both Hindi and English keywords |
| Test | Say something negative — JARVIS adapts its tone |

### 112. Emotion-Adaptive Responses
| Emotion | JARVIS Behavior |
|---|---|
| 😊 Happy | Matches energy, celebrates |
| 😢 Sad | Gentle tone, suggests help |
| 😤 Frustrated | Calms down, simplifies responses |
| 🤩 Excited | High energy, enthusiastic |
| 😴 Tired | Suggests breaks |
| 😰 Stressed | Calming, organized responses |

### 113. Daily Emotion Summary
| Command | What Happens |
|---|---|
| "Aaj mera mood kaisa tha?" | Shows emotion breakdown with percentages |
| "Emotion summary" | Hour-by-hour mood flow chart |

### 114. Weekly Summary
| Command | What Happens |
|---|---|
| "Hafta kaisa raha?" | Weekly emotion + activity report |
| "Weekly summary" | Shows dominant moods, memories saved |

### 115. Behavioral Routine Learning
| What | Details |
|---|---|
| How | Logs every action with timestamp + weekday |
| Auto-learns | Which apps you open at what time |
| Pattern detection | After 5+ repetitions at same hour → pattern learned |
| Persistence | Saved to `data/personality/routines.json` |

### 116. Routine Summary
| Command | What Happens |
|---|---|
| "Meri routine kya hai?" | Shows hourly activity patterns |
| "Daily pattern" | Top 3 actions per hour with counts |

### 117. Action Prediction
| Command | What Happens |
|---|---|
| "Suggest something" | Predicts next action based on routine |
| Auto-suggest | "Usually at this time you open VS Code. Open karoon?" |

### 118. Break Reminders
| What | Details |
|---|---|
| Trigger | 90+ minutes of continuous activity |
| Message | "Boss, 90 min se kaam kar rahe ho. Break le lo!" |

### 119. Preference Learning
| Command | What Happens |
|---|---|
| "Mujhe Arijit pasand hai yaad rakh" | Saves preference: favorite_music = Arijit |
| "My favorite color is blue" | Learns and remembers |
| "Kya kya yaad hai tujhe?" | Lists all learned preferences |

### 120. Memory Palace (Episodic Memory)
| What | Details |
|---|---|
| How | Saves important conversations as episodes with tags |
| Importance | 1 (trivial) to 10 (critical) ranking |
| Capacity | 1000 episodes, auto-prunes keeping high-importance |
| Persistence | `data/personality/episodes.json` |

### 121. Save Memory
| Command | What Happens |
|---|---|
| "Ye yaad rakh" | Saves current conversation as important |
| "Remember this" | Auto-tags and saves with timestamp |

### 122. Recall Memory
| Command | What Happens |
|---|---|
| "Wo baat yaad hai about Python?" | Searches memory palace |
| "What did I tell you about project?" | Fuzzy matches topics, content, tags |

### 123. List Memories
| Command | What Happens |
|---|---|
| "Kya kya yaad hai?" | Shows recent memories with dates |
| "Show memories" | Lists episodes with importance scores |

### 124. Auto-Importance Detection
| What | Details |
|---|---|
| Birthday mentions | Auto-saved with importance 8/10 |
| "Remember this" triggers | Auto-saved with importance 7/10 |
| Work discussions | Auto-saved with importance 5/10 |
| No manual saving needed | JARVIS detects what's important |

### 125. Knowledge Graph
| What | Details |
|---|---|
| How | Builds topic → connections + key facts |
| Auto-updates | Every conversation adds to the graph |
| Query | "Tune X ke baare mein kya seekha?" |
| Persistence | `data/personality/knowledge_graph.json` |

### 126. Important Dates
| Command | What Happens |
|---|---|
| "Mummy ka birthday 15 March hai" | Saves as recurring date |
| "Anniversary 10/06" | Saves with auto-reminder |
| "Important dates batao" | Lists all saved dates |

### 127. Date Reminders
| What | Details |
|---|---|
| Today match | "Aaj Mummy ka birthday hai! 🎉" |
| Upcoming (7 days) | "Mummy ka birthday 3 din mein hai!" |
| Greeting injection | Added to daily startup greeting |

### 128. Smart Greeting
| What | Details |
|---|---|
| Time-based | Morning/afternoon/evening greeting |
| Weekend aware | "Weekend hai, thoda chill karo bhi" |
| Date-aware | Mentions upcoming birthdays/anniversaries |
| Routine-aware | Predicts first action of the day |

### 129. Emotion Context Injection
| What | Details |
|---|---|
| How | Emotional context injected into every LLM prompt |
| Effect | JARVIS adapts tone, energy, and suggestions |
| Auto-log | Every interaction logs emotion |

### 130–135. System Prompt Enhancements
| Feature | Description |
|---|---|
| Emotion tone adapter | 8 emotion-specific response styles |
| Memory recall in context | Related past memories injected into prompts |
| Important date alerts | Upcoming dates shown in prompts |
| Break suggestions | Proactive health reminders |
| Preference integration | User preferences inform responses |
| Weekly analytics | Cross-day behavioral insights |

---

## PHASE 5: Multi-Modal Communication (Features 136–155)

### 136. Multi-App Launch
| Command | What Happens |
|---|---|
| "Chrome aur VS Code kholo" | Opens both apps one by one |
| "VS Code, Chrome, aur Explorer kholo" | Opens all three sequentially |

### 137. Window Split Positions
| Position | Win Key Combo |
|---|---|
| left | Win + Left |
| right | Win + Right |
| top_left | Win + Left → Win + Up |
| bottom_left | Win + Left → Win + Down |
| top_right | Win + Right → Win + Up |
| bottom_right | Win + Right → Win + Down |

### 138. Natural Language Split
| Command | What Happens |
|---|---|
| "VS Code left, Chrome right" | Opens both apps side by side |
| "VS Code left, Chrome top right, Explorer bottom right" | 3-pane layout |

### 139. Auto Layout
| What | Details |
|---|---|
| 2 apps, no position | Auto: left + right (side-by-side) |
| 3 apps, no position | Auto: left + top_right + bottom_right |

### 140. Smart File Search
| Command | What Happens |
|---|---|
| "Accenture certificate.pdf open karo" | Silently searches all folders → opens |
| "Aditya folder se resume.pdf dhundho" | Searches hint folder first, then subfolders |

### 141. File Search Priority
| Order | Location |
|---|---|
| 1st | Hint folder (if provided) |
| 2nd | Desktop, Documents, Downloads, OneDrive |
| 3rd | All drives (C:, D:, E:, F:) |
| Skip | Windows, Program Files, node_modules, .git |

### 142. File Summary (Without Opening)
| Command | What Happens |
|---|---|
| "Accenture certificate ka summary de" | Finds file, reads it, gives AI bullet-point summary |
| "Resume.pdf summarize karo" | LLM-powered summary in Hinglish |

### 143. Supported File Types for Summary
| Format | Method |
|---|---|
| .txt, .md, .py, .json, .csv | Direct text read |
| .pdf | PyMuPDF or PyPDF2 |
| .docx | python-docx |
| .xlsx | openpyxl |
| .jpg, .png | Vision model (qwen3-vl) |

### 144. Professional Mode
| Command | What Happens |
|---|---|
| "Professional mode" | Formal English, no Hinglish, addresses as "Sir" |

### 145. Friendly Mode
| Command | What Happens |
|---|---|
| "Friendly mode" | Casual Hinglish, jokes, bro language |

### 146. Teacher Mode
| Command | What Happens |
|---|---|
| "Teacher mode lagao" | Patient, step-by-step explanations, analogies |

### 147. Emergency Mode
| Command | What Happens |
|---|---|
| "Emergency mode" | Ultra-short responses, max 1-2 sentences |

### 148. Whisper Mode
| Command | What Happens |
|---|---|
| "Whisper mode" | Toggle quiet volume responses |
| "Dheere bol" | Same as whisper mode |

### 149. Auto-Reply
| Command | What Happens |
|---|---|
| "Auto reply on karo" | Enables auto-reply for messages |
| Custom message | "Auto reply: meeting mein hoon" |

### 150. Real-Time Translation
| Command | What Happens |
|---|---|
| "Translate 'main khush hoon' to English" | Returns: "I am happy" |
| "Hindi to English translate karo" | Uses LLM for accurate translation |

### 151. Multimodal Status
| Command | What Happens |
|---|---|
| "Multimodal status" | Shows mode, whisper, auto-reply state |

### 152–155. Extended Features
| Feature | Description |
|---|---|
| File search across drives | C:, D:, E:, F: with depth limit |
| Subfolder recursive search | Up to 5 levels deep |
| Image file summary | Uses qwen3-vl vision model |
| Personality context injection | Mode-specific LLM tone adaptation |
---

## PHASE 5 Extended: Communication Hub + Companion App (Features 156–178)

### 156. Unified Inbox
| Command | What Happens |
|---|---|
| "Inbox dikhaao" | Shows Email + Telegram messages in one view |
| "Messages check karo" | Aggregated message view with timestamps |

### 157. Email Checker
| Command | What Happens |
|---|---|
| "Email check karo" | Fetches recent emails via IMAP |
| "Koi email aaya?" | Shows sender + subject of last 5 emails |

### 158. Schedule Meeting
| Command | What Happens |
|---|---|
| "Kal 3 baje meeting schedule karo" | Creates meeting with countdown |
| "Team standup tomorrow 10am" | Full meeting with attendees support |
| Params | title, date, time, duration, attendees, notes |

### 159. List Meetings
| Command | What Happens |
|---|---|
| "Meetings dikhaao" | Lists all upcoming meetings with countdown |
| "Kya meetings hain?" | Shows status + time remaining |

### 160. Cancel Meeting
| Command | What Happens |
|---|---|
| "Meeting #1 cancel karo" | Cancels by ID |

### 161. Next Meeting
| Command | What Happens |
|---|---|
| "Next meeting kab hai?" | Shows nearest upcoming meeting with countdown |

### 162. Meeting Reminders
| What | Details |
|---|---|
| Auto-inject | 30 min before meeting, reminder injected into LLM prompt |
| Alert | JARVIS automatically reminds you |
| No manual setup | Works automatically for all scheduled meetings |

### 163. Smart Home — Add Device
| Command | What Happens |
|---|---|
| "Add smart device bedroom_light" | Registers IoT device with IP + API endpoints |
| Params | name, type (light/fan/ac/plug), ip, port |

### 164. Smart Home — Control
| Command | What Happens |
|---|---|
| "Bedroom light on karo" | Sends HTTP request to device |
| "Fan off karo" | Controls via REST API |

### 165. Smart Home — List Devices
| Command | What Happens |
|---|---|
| "Smart devices dikhaao" | Lists all registered devices + status |

### 166. Smart Home — Remove Device
| Command | What Happens |
|---|---|
| "Bedroom light hata do" | Removes device from registry |

### 167. Companion App Server
| What | Details |
|---|---|
| Protocol | WebSocket + REST API |
| Port | 8765 (auto-starts with JARVIS) |
| Access | Any device on same WiFi/LAN |
| API docs | http://YOUR_IP:8765/docs |

### 168. Companion App — WebSocket
| What | Details |
|---|---|
| Real-time | Instant command relay from phone to PC |
| Bi-directional | Phone sends commands, JARVIS sends responses |
| Auto-reconnect | Connection status indicators |

### 169. Companion App — REST API
| Endpoint | Method | Description |
|---|---|---|
| /api/status | GET | System status (CPU, RAM, battery) |
| /api/command | POST | Send text command to JARVIS |
| /api/history | GET | Recent command history |
| /api/speak | POST | Make JARVIS speak on PC |
| /api/memory/recent | GET | Recent conversation memory |
| /api/personality/mode | GET/POST | Get/set personality mode |
| /api/emotion/today | GET | Today's emotion summary |

### 170. Companion App — Android UI
| Feature | Details |
|---|---|
| Framework | React Native Expo |
| Theme | Dark Iron Man-inspired (#0a0f1a) |
| Chat interface | Real-time message bubbles |
| Quick commands | Scrollable command chips |
| Settings | IP + Port configuration modal |
| Status | Live connection indicator with pulse animation |

### 171. Companion App — Quick Commands
| Chip | Command Sent |
|---|---|
| 🕐 Time | kya time hua? |
| 🔋 Battery | battery status |
| 📊 System | system status |
| 🎵 Music | play music |
| 📸 Screenshot | take a screenshot |
| 🔇 Mute | mute the system |
| 💡 Status | multimodal status |

### 172–175. Companion App Build
| Step | Command |
|---|---|
| Install deps | `cd jarvis-mobile && npm install` |
| Dev mode | `npx expo start` |
| Android APK | `npx eas build --platform android --profile preview` |
| Install on phone | Download APK from Expo build URL |

### 176. Server Connection Info
| Command | What Happens |
|---|---|
| "Phone connect karo" | Shows server IP + port for companion app |
| "Companion app" | Displays WebSocket URL |

### 177–178. Extended Communication
| Feature | Description |
|---|---|
| Email via IMAP | Gmail/Outlook inbox reader |
| Meeting persistence | Meetings saved to JSON, survive restarts |

---

## 📊 Tech Stack Summary

| Component | Technology |
|---|---|
| LLM | Ollama (gemma4:31b-cloud) |
| Vision | qwen3-vl:235b-cloud |
| STT | Google Speech Recognition |
| TTS | Edge TTS (en-IN-PrabhatNeural) |
| UI | CustomTkinter |
| Camera | OpenCV |
| Gesture/Fatigue | MediaPipe |
| Memory | SQLite + JSON |
| Personality | JSON-based emotion/routine/knowledge stores |
| Multi-Modal | Personality modes, file search, window splits |
| Companion App | React Native Expo (WebSocket + REST) |
| Server | FastAPI + Uvicorn (port 8765) |
| Communication | Telegram Bot + IMAP Email + Meeting Scheduler |
| Smart Home | HTTP REST API to IoT devices |
| Security | SHA-256 PIN + Face Recognition |
| Location | IP Geolocation (ipinfo.io) |
| Health Monitor | MediaPipe Pose + Timer-based reminders |
| Research | LLM-powered interview prep, quizzes, news |
| Finance | JSON-based expense/income/bill tracking |
| Context | Auto-save, DND, focus sessions, app patterns |
| Instagram | Pillow + ffmpeg + LLM reel/carousel/caption |
| Creative | Pillow + rembg for thumbnails, filters, bg removal |
| Mouse Control | pyautogui absolute/relative/region + drag/scroll |

---

## PHASE 6: Proactive Intelligence (Features 179–210)

### 179. Health Monitor — Water Reminders
| Command | What Happens |
|---|---|
| "Paani pi liya" | Logs 1 glass water intake |
| "2 glass paani piya" | Logs 2 glasses |
| "Water status" | Shows today's water intake vs goal (8 glasses) |
| Auto | Reminds every 30 min to drink water |

### 180. Health Monitor — Eye Strain (20-20-20 Rule)
| What | Details |
|---|---|
| How | Every 20 min, JARVIS reminds to look 20 feet away for 20 sec |
| Auto | Timer-based, resets on acknowledgment |

### 181. Health Monitor — Break Reminders
| Command | What Happens |
|---|---|
| "Break le liya" | Logs a break, resets timer |
| Auto | Reminds every 45 min to take a break |
| Exercise | Suggests random exercise during break |

### 182. Health Monitor — Posture Detection
| What | Details |
|---|---|
| How | Uses MediaPipe Pose via webcam to detect slouching |
| Alert | "Boss, seedha baitho!" when bad posture detected |
| Track | Logs daily posture alert count |

### 183. Health Summary
| Command | What Happens |
|---|---|
| "Health summary" | Shows water, breaks, posture alerts, eye reminders, session time |
| "Health status" | Full daily health report with tips |

### 184. Health Settings
| Command | What Happens |
|---|---|
| "Water reminder har 45 min" | Changes water interval to 45 min |
| "Break reminder har 1 hour" | Changes break interval to 60 min |

### 185. Interview Prep
| Command | What Happens |
|---|---|
| "Kal Google ka interview hai" | Researches Google, generates prep guide |
| "Amazon SDE interview prep" | Company overview, questions, tips, STAR examples |
| Uses | Web search + LLM for comprehensive prep |

### 186. Study Quiz Mode
| Command | What Happens |
|---|---|
| "Python pe quiz do" | Generates 5 MCQ questions |
| "DSA ka hard quiz" | Hard difficulty quiz |
| "A" / "B" / "C" / "D" | Answer during active quiz |
| Score | Tracked per topic with history |

### 187. Quiz Score History
| Command | What Happens |
|---|---|
| "Quiz scores dikhaao" | Shows all quiz scores |
| "Python quiz scores" | Shows Python-specific scores |

### 188. Morning News Digest
| Command | What Happens |
|---|---|
| "Morning digest" | Tech, AI, programming news briefing |
| "Aaj ki news" | Custom topics digest |
| Uses | Web search + LLM summarization |

### 189. Code Review
| Command | What Happens |
|---|---|
| "main.py ka code review karo" | Reviews file for quality, bugs, security |
| Output | Score (1-10), good practices, issues, suggestions |

### 190. Auto-Save When Owner Walks Away
| What | Details |
|---|---|
| How | Face detection — when face disappears for >30s, triggers Ctrl+S |
| Toggle | "Auto-save on/off karo" |

### 191. Do Not Disturb Mode
| Command | What Happens |
|---|---|
| "DND on karo" | Enables DND for 60 min |
| "1 hour DND" | Custom duration |
| "DND off" | Disables DND |
| "DND status" | Shows remaining time |

### 192. Focus/Pomodoro Sessions
| Command | What Happens |
|---|---|
| "Focus mode start" | 25-min pomodoro session |
| "45 min focus DSA" | Custom duration + task name |
| "Focus end" | Ends session early |
| Auto | DND enabled during focus, logs session |

### 193. Smart App Suggestions
| What | Details |
|---|---|
| How | Tracks which apps you open at what time |
| Suggest | "Is time pe usually VS Code kholte ho" |
| Command | "App suggest karo" |

### 194. Context Status
| Command | What Happens |
|---|---|
| "Context status" | Shows auto-save, DND, focus, face visibility |

### 195. Add Expense
| Command | What Happens |
|---|---|
| "200 rupees chai pe kharcha" | Logs ₹200 in food category |
| "500 Uber pe" | Logs ₹500 in transport |
| Auto | Categorizes by keywords |

### 196. Add Income
| Command | What Happens |
|---|---|
| "5000 freelance se aaye" | Logs ₹5000 income |

### 197. Today's Expenses
| Command | What Happens |
|---|---|
| "Aaj ka kharcha" | Shows today's expense list with total |

### 198. Weekly Expense Summary
| Command | What Happens |
|---|---|
| "Is hafte ka kharcha" | Category breakdown with progress bars |

### 199. Monthly Expense Summary
| Command | What Happens |
|---|---|
| "Is mahine ka kharcha" | Full report: income, expense, balance, categories |

### 200. Set Monthly Budget
| Command | What Happens |
|---|---|
| "Budget 10000 rakh do" | Sets ₹10,000 monthly budget |
| Track | Shows usage % and remaining budget |
| Alert | Warns when budget >90% used |

### 201. Bill Reminders
| Command | What Happens |
|---|---|
| "Electricity bill 1500, 15 ko due" | Adds recurring bill reminder |
| "Internet bill 999, 1 ko due" | Adds monthly bill |
| Auto | Alerts 3 days before due date |

### 202. List Bills
| Command | What Happens |
|---|---|
| "Bills dikhaao" | Shows all bill reminders with status |

### 203. Pay Bill
| Command | What Happens |
|---|---|
| "Electricity bill paid" | Marks bill as paid |
| Recurring | Auto-resets for next month |

### 204. Finance Status
| Command | What Happens |
|---|---|
| "Finance status" | Monthly expense, budget, pending bills overview |

### 205–210. Proactive Health Triggers
| Feature | What Happens |
|---|---|
| 205. Auto water reminder | Every 30 min notification |
| 206. Auto eye strain alert | 20-20-20 rule every 20 min |
| 207. Auto break suggestion | Exercise suggestion every 45 min |
| 208. Auto posture check | MediaPipe webcam check every 15 min |
| 209. Auto bill alert | Warns 3 days before due bills |
| 210. Focus auto-end | Auto-completes pomodoro with notification |

---

## PHASE 7: Creative Engine (Features 211–240)

### 211. Instagram Text Reel Creator
| Command | What Happens |
|---|---|
| "AI tips pe reel banao" | LLM generates slide script, creates 1080x1920 frames |
| Styles | tech, motivation, coding, fact, tips |
| Output | PNG frames + MP4 video (if ffmpeg installed) |
| Auto | Slide indicators, watermark, styled backgrounds |

### 212. Instagram Carousel Creator
| Command | What Happens |
|---|---|
| "Carousel banao: slide1 \| slide2 \| slide3" | Creates 1080x1080 carousel images |
| Auto | Pipe-separated slides → styled square images |

### 213. Caption Generator
| Command | What Happens |
|---|---|
| "Caption generate karo AI project ke liye" | LLM creates viral caption + hashtags |
| "Instagram caption for tech launch" | Engaging hook, body, CTA + 20 hashtags |

### 214. Hashtag Suggestions
| Command | What Happens |
|---|---|
| "Tech hashtags do" | Curated hashtag set for niche |
| Niches | tech, motivation, coding, ai, tips, fact |

### 215. Instagram Status
| Command | What Happens |
|---|---|
| "Instagram status" | Shows reels, carousels, captions created |

### 216. Mouse Move (Absolute)
| Command | What Happens |
|---|---|
| "Mouse 500, 300 pe le jao" | Moves mouse to (500, 300) |

### 217. Mouse Move (Relative)
| Command | What Happens |
|---|---|
| "Mouse thoda left" | Moves mouse relative to current position |
| "Mouse 200 pixel right" | Moves right by 200px |

### 218. Mouse Move (Region)
| Command | What Happens |
|---|---|
| "Mouse center pe le jao" | Moves to screen center |
| "Mouse top right" | Moves to top-right corner |
| Regions | center, top_left, top_right, bottom_left, bottom_right, etc |

### 219. Mouse Click
| Command | What Happens |
|---|---|
| "Click karo" | Left click at current position |
| "Right click" | Right click |
| "Double click" | Double click |

### 220. Mouse Scroll
| Command | What Happens |
|---|---|
| "Scroll down" | Scroll down by 3 |
| "Upar scroll karo" | Scroll up |
| "10 bar scroll down" | Scroll down by 10 |

### 221. Mouse Drag
| Command | What Happens |
|---|---|
| "Mouse drag 800, 400 pe" | Drag from current to target |

### 222. Mouse Position
| Command | What Happens |
|---|---|
| "Mouse kahan hai" | Shows current (x, y) coordinates |

### 223. Screen Info
| Command | What Happens |
|---|---|
| "Screen info" | Shows screen dimensions + mouse position |

### 224. YouTube Thumbnail Creator
| Command | What Happens |
|---|---|
| "Thumbnail banao Top 5 AI Tools" | Creates 1280x720 styled thumbnail |
| Styles | youtube, twitter, linkedin, blog |
| Auto | Gradient bg, text wrapping, watermark |

### 225. Social Media Post Creator
| Command | What Happens |
|---|---|
| "Instagram post banao" | Creates platform-sized image with text |
| Platforms | instagram (1080x1080), twitter (1200x675), story (1080x1920) |

### 226. Background Removal
| Command | What Happens |
|---|---|
| "Background remove karo photo.jpg" | Removes bg using rembg |
| Output | _nobg.png file |

### 227. Image Filter
| Command | What Happens |
|---|---|
| "Blur karo photo.jpg" | Applies Gaussian blur |
| "Black and white karo" | Converts to grayscale |
| Filters | blur, sharpen, edge, emboss, contour, bright, dark, contrast, bw, sepia |

### 228. Image Resize
| Command | What Happens |
|---|---|
| "Image resize karo 800x600" | Resizes to specified dimensions |

### 229. Creative Status
| Command | What Happens |
|---|---|
| "Creative status" | Shows thumbnails, posts created |

### 230. Reel Script Generation
| Command | What Happens |
|---|---|
| "30 second reel script banao Python tips pe" | LLM writes scroll-stopping slides |
| Auto | Generates script → creates frames → stitches video |

### 231–240. Creative Extras
| Feature | What Happens |
|---|---|
| 231. Auto-watermark on all content | @adityadugar watermark |
| 232. Slide indicators on reels | Dots showing current slide |
| 233. Multiple bg color themes | Gradient backgrounds per style |
| 234. Text shadow effects | Shadow for readability |
| 235. Caption history saved | JSON storage for all captions |
| 236. Sepia filter | Vintage tone effect |
| 237. Contrast enhancement | Auto contrast boost |
| 238. Brightness control | Brighten or darken images |
| 239. Decorative corner accents | Corner design elements |
| 240. Platform-specific sizing | Auto-size for each platform |

---

## PHASE 8: Autonomous Agent Mode (Features 241–270)

### 241. Chrome Multi-Tab Opening
| Command | What Happens |
|---|---|
| "Chrome mein 5 new tabs kholo" | Opens Chrome + creates 5 blank tabs |
| "YouTube, GitHub, Google kholo chrome mein" | Opens each URL in a new tab |
| Auto | Focuses Chrome first, then creates tabs |

### 242. Autonomous Task Execution
| Command | What Happens |
|---|---|
| "Chrome kholo, 3 tabs mein YouTube GitHub Google" | Agent breaks into steps → executes sequentially |
| "Notepad mein report likho aur email karo" | Plans: open notepad → type → open email → send |
| "Research karo AI trends aur notes banao" | Searches → extracts info → writes notes |
| How it works | LLM plans steps → executes each → self-corrects on failure |

### 243. Self-Correction
| Feature | What Happens |
|---|---|
| Step fails | Agent asks LLM for alternative approach |
| Retries | Up to 2 retries per step |
| Logging | All steps and errors saved for learning |

### 244. Automation Pipelines
| Command | What Happens |
|---|---|
| "Morning routine pipeline banao" | LLM creates step-by-step pipeline |
| "Pipeline chalaao morning routine" | Replays saved steps automatically |
| "Pipelines dikhaao" | Lists all saved pipelines |
| "Pipeline delete karo" | Removes a pipeline |

### 245. Browser Automation
| Command | What Happens |
|---|---|
| "Ye URL kholo aur headline nikal lo" | Opens URL → selects all → extracts via LLM |
| Auto | Clipboard-based text extraction |

### 246. Keyboard Shortcuts
| Command | What Happens |
|---|---|
| "Ctrl+C dabao" | Executes keyboard shortcut |
| "Alt+Tab karo" | Switches windows |
| "Ctrl+Shift+N" | Opens incognito/new window |

### 247. Shell Commands
| Command | What Happens |
|---|---|
| "Terminal mein dir chalaao" | Runs shell command safely |
| "Python script run karo" | Executes with 30s timeout |
| Safety | Dangerous commands (format, del /s) blocked |

### 248. Task History
| Command | What Happens |
|---|---|
| "Task history dikhaao" | Shows recent autonomous tasks |
| Shows | Task name, steps, time, success/fail |

### 249. Agent Status
| Command | What Happens |
|---|---|
| "Agent status" | Running task, total tasks, pipelines count |

### 250–270. Agent Capabilities
| Feature | What Happens |
|---|---|
| 250. Multi-step chaining | web → file → app → communicate |
| 251. Step-by-step narration | Speaks each step as it executes |
| 252. JSON task logging | Full execution history with results |
| 253. Error recovery | Self-corrects failed steps via LLM |
| 254. Pipeline persistence | Saved pipelines survive restarts |
| 255. Run count tracking | Tracks how many times pipelines ran |
| 256. Max steps safety | Caps at 15 steps per task |
| 257. Command timeout | Shell commands capped at 30 seconds |
| 258. Concurrent protection | Only one agent task at a time |
| 259. Action callback chain | Agent uses JARVIS's full action system |
| 260. URL opening | Opens any URL in default browser |
| 261. Clipboard integration | Read/write clipboard for data passing |
| 262. Desktop path commands | Shell runs in Desktop directory |
| 263. Pipeline auto-creation | LLM generates pipeline from description |
| 264. Smart URL parsing | Handles comma-separated URL lists |
| 265. Tab count capping | Max 20 tabs for safety |
| 266. Chrome auto-focus | Focuses Chrome before tab operations |
| 267. Step result tracking | Each step's output recorded |
| 268. Task timing | Total execution time measured |
| 269. History limit | Last 100 tasks kept |
| 270. Pipeline deletion | Remove unwanted automations |

---

## PHASE 9: Spatial Computing (Features 271–300)

### 271. Monocular Distance Estimation
| Command | What Happens |
|---|---|
| "Kitna door hoon" | Uses pinhole camera model: distance = (face_width × focal_length) / pixel_width |
| "Distance batao" | Reports distance in cm and meters + proximity status |
| How it works | Detects face → measures face width in pixels → calculates using known average face width (14cm) |

### 272. Hand Pointing Detection
| Command | What Happens |
|---|---|
| "Kahan point kar raha hoon" | Tracks index finger + wrist → calculates pointing angle |
| Output | Direction (up/down/left/right), angle, screen region (3×3 grid) |
| How it works | MediaPipe Hands → landmark 8 (index tip) vs landmark 0 (wrist) → atan2 angle |

### 273. Scene Understanding (LLM Vision)
| Command | What Happens |
|---|---|
| "Room mein kya hai" | Sends camera frame to vision LLM for full scene analysis |
| "Scene analyze karo" | Lists objects, positions, distances, room type, lighting |
| Vision Model | qwen3-vl for detailed spatial understanding |

### 274. Room Mapping
| Command | What Happens |
|---|---|
| "Room map karo" / "Kamra scan karo" | Camera snapshot → LLM analyzes every object and position |
| Storage | Saved to data/spatial/room_map.json with snapshot image |
| "Room map dikha" | Shows previously mapped rooms |

### 275. AR Overlay Mode
| Command | What Happens |
|---|---|
| "AR mode on karo" | Activates real-time AR overlay on camera feed |
| Overlay features | 🟢 Face box + distance | 🖐️ Hand skeleton + pointing ray | 📐 3×3 grid | 📊 HUD clock |
| "AR mode off karo" | Deactivates overlay |

### 276. Object Memory
| Command | What Happens |
|---|---|
| "Phone yaad rakh, desk pe hai" | Saves object name + location + camera snapshot |
| "Phone kahan hai" | Recalls last seen location + timestamp |
| "Remembered objects dikha" | Lists all saved objects with locations |
| Storage | data/spatial/seen_objects.json |

### 277. Body Pose Analysis
| Command | What Happens |
|---|---|
| "Meri position batao" | MediaPipe Pose → body position (left/center/right, standing/sitting) |
| Distance | Shoulder width–based distance estimation |
| Hands | Reports each hand's screen region position |

### 278. Camera Text Reading
| Command | What Happens |
|---|---|
| "Ye kya likha hai" | Camera → LLM OCR → reads all visible text |
| "Sign read karo" | Reads signs, labels, screen text, handwriting |
| "Text padho camera se" | Includes translation of non-English text |

### 279. Spatial Snapshot
| Command | What Happens |
|---|---|
| "Spatial snapshot lo" | Combined report: distance + pose + pointing + saved image |

### 280. Spatial Status
| Command | What Happens |
|---|---|
| "Spatial status" | AR mode, room maps count, remembered objects, capabilities |

### 281–300. Spatial Extras
| Feature | What Happens |
|---|---|
| 281. Face confidence scoring | Shows detection confidence % |
| 282. Proximity alerts | Warns if too close to screen |
| 283. Pointing ray visualization | Extended arrow from wrist through fingertip |
| 284. Hand connection drawing | Full hand skeleton with connections |
| 285. Multi-face distance | Can estimate distance for multiple faces |
| 286. Shoulder-based distance | Alternative distance via shoulder width |
| 287. Screen region mapping | 3×3 grid: top-left to bottom-right |
| 288. Room snapshot saving | JPEG snapshots with timestamps |
| 289. Object search by name | Fuzzy name matching for object lookup |
| 290. Object location updates | Re-seeing updates last known position |
| 291. AR HUD timestamp | Real-time clock on AR overlay |
| 292. Grid overlay for reference | Spatial reference lines on camera |
| 293. Alpha-blended AR | Smooth transparency overlay |
| 294. Sign translation | Non-English text auto-translated |
| 295. Handwriting recognition | LLM reads handwritten text |
| 296. Room type classification | Bedroom/office/living room detection |
| 297. Lighting analysis | Bright/dim/dark assessment |
| 298. Object spatial relationships | Left of, behind, in front of descriptions |
| 299. Distance history | Track distance over time |
| 300. Snapshot gallery | All spatial snapshots saved in data/spatial/ |

---

## PHASE 10: The Singularity (Features 301–340)

### 301–310. Self-Awareness & Reflection
| Feature | What Happens |
|---|---|
| 301. Command tracking | Every action counted, timed, error-tracked in real-time |
| 302. Session stats | Uptime, commands processed, errors, top actions |
| 303. "Reflection de" | Full self-reflection report with performance analysis |
| 304. All-time stats | Total commands, sessions, uptime hours across all sessions |
| 305. Error rate analysis | Percentage + assessment (Excellent/Good/Needs improvement) |
| 306. Average response time | Tracks how fast JARVIS processes each action |
| 307. Top actions ranking | Shows most-used action types (all-time + session) |
| 308. Performance assessment | Automatic Excellent/Good/Needs improvement rating |
| 309. First activation date | Remembers the very first time JARVIS was started |
| 310. Action history counter | Tracks which actions are used most across all sessions |

### 311–320. Dream Mode
| Feature | What Happens |
|---|---|
| 311. Auto dream mode | Activates at night (23:00-06:00) when idle for 30+ min |
| 312. Temp cleanup | Removes old temp files (>1 day old) during idle |
| 313. Memory optimization | Compacts memory DB during dream mode |
| 314. Pattern analysis | Analyzes usage patterns for Digital Twin |
| 315. Stats auto-save | Saves all stats and patterns before sleeping |
| 316. Journal auto-write | Writes daily performance journal entry |
| 317. "Dream report" | Shows what JARVIS did during last dream mode |
| 318. Idle detection | Tracks last interaction time for dream trigger |
| 319. Night detection | Checks if it's 23:00-06:00 for dream eligibility |
| 320. Background processing | Runs overnight tasks without blocking UI |

### 321–330. Digital Twin & Prediction
| Feature | What Happens |
|---|---|
| 321. Hourly patterns | Learns which commands you use at what hour |
| 322. App usage tracking | Tracks which apps you open most frequently |
| 323. Daily command counts | Tracks commands per day for trends |
| 324. "Predict karo" | Suggests what you might need based on patterns |
| 325. Peak hour detection | Identifies your most productive hours |
| 326. Favorite app detection | Identifies your most-used application |
| 327. Time-based suggestions | "Is time pe aap usually Code karte ho" |
| 328. Usage trends | Daily averages and today vs. average comparison |
| 329. Pattern persistence | Patterns saved/loaded across restarts |
| 330. Preference learning | Automatically learns key preferences over time |

### 331–340. Ethical Reasoning + AR Window
| Feature | What Happens |
|---|---|
| 331. Dangerous command blocking | Blocks format, delete system, hack, malware commands |
| 332. Ethical explanation | Explains WHY it refuses instead of just blocking |
| 333. Ethical decision logging | Logs all ethical decisions for accountability |
| 334. Pre-action check | Every command checked before execution |
| 335. Keyword detection | Catches dangerous keywords like "hack into", "spy on" |
| 336. AR fullscreen window | Separate OpenCV fullscreen window (640×480 real-time) |
| 337. AR face + distance | Face bounding boxes with distance and confidence |
| 338. AR hand skeleton | Full hand skeleton with pointing ray (both hands) |
| 339. AR body pose | Full body pose skeleton with shoulder distance |
| 340. AR HUD system | Top bar (JARVIS AR + FPS + clock), bottom bar (status), crosshair, grid, corner brackets, scan lines |

---

## PHASE 11: Telegram Anywhere (Features 341–370)

### 341–355. Remote Control Commands
| Feature | What Happens |
|---|---|
| 341. `/screenshot` | Takes screenshot, sends as photo to Telegram |
| 342. `/camera` | Captures webcam photo, sends to Telegram |
| 343. `/status` | Full system status (CPU, RAM, battery, JARVIS stats) |
| 344. `/lock` | Locks JARVIS remotely from phone |
| 345. `/unlock PIN` | Unlocks JARVIS remotely with PIN |
| 346. `/shell CMD` | Execute safe shell commands (with blacklist) |
| 347. `/files PATH` | Browse and list files on laptop |
| 348. `/download PATH` | Download any file to phone (≤50MB) |
| 349. `/volume N` | Set volume 0-100 remotely |
| 350. `/apps` | List running apps with memory usage |
| 351. `/kill APP` | Kill an app remotely |
| 352. `/history` | Last 10 JARVIS conversations |
| 353. `/reflect` | JARVIS self-reflection report via Telegram |
| 354. `/dream` | Trigger dream mode via Telegram |
| 355. `/start` | Full command menu with examples |

### 356–370. Telegram Intelligence
| Feature | What Happens |
|---|---|
| 356. Text → JARVIS | Any text message → full JARVIS AI pipeline |
| 357. Photo analysis | Send photo → JARVIS vision LLM analysis |
| 358. Mobile data support | Works on mobile data — no WiFi/LAN needed |
| 359. Polling mode | Uses Telegram polling (not webhooks) — works behind NAT |
| 360. Admin-only access | Only authorized user (TELEGRAM_ADMIN_ID) can control |
| 361. Shell safety blacklist | Blocks dangerous shell commands (format, rm -rf, etc.) |
| 362. Long message splitting | Splits responses >4000 chars into multiple messages |
| 363. File size limit | 50MB download limit for safety |
| 364. Processing indicator | Shows "🤔 Processing..." while JARVIS thinks |
| 365. Error reporting | Sends error messages if command fails |
| 366. Photo temp storage | Saves received photos to temp/ for analysis |
| 367. Camera frame reuse | Uses dashboard camera if active, opens new if not |
| 368. JARVIS deep integration | Connected to all JARVIS tools and memory |
| 369. Singularity integration | /reflect and /dream connected to Phase 10 engine |
| 370. Dashboard integration | Connected to dashboard for camera/screenshot access |

---

## PHASE 12: Emotion AI & Wellness (Features 371–400)

### 371–380. Emotion Detection
| Feature | What Happens |
|---|---|
| 371. Facial emotion detection | MediaPipe FaceMesh analyzes 468 landmarks for emotion |
| 372. Smile detection | Mouth corner position determines happy vs sad |
| 373. Eye openness tracking | Detects tiredness from drooping eyelids |
| 374. Eyebrow position analysis | Raised = surprised, lowered = angry |
| 375. Mouth open ratio | Wide open = surprised, tight = angry/stressed |
| 376. Confidence scoring | Each emotion has 0-100% confidence |
| 377. Real-time emotion badge | Live updating mood icon next to camera feed |
| 378. Emotion history (1 hr) | Keeps 360 data points of rolling emotion data |
| 379. "Mera mood kya hai" | Instant emotion check with confidence |
| 380. 6 emotion categories | Happy, sad, angry, surprised, tired, neutral |

### 381–390. Mood Journaling & Posture
| Feature | What Happens |
|---|---|
| 381. Auto mood logging | Emotional state logged every 30 min automatically |
| 382. Daily mood journal | Saved to data/wellness/mood_journal/YYYY-MM-DD.json |
| 383. "Aaj main kaisa tha" | Mood summary with timeline + breakdown bars |
| 384. Mood breakdown charts | Per-emotion percentage with bar visualization |
| 385. Lifetime mood counter | Tracks all-time emotion counts |
| 386. Camera posture check | MediaPipe Pose analyzes shoulder/head/ear alignment |
| 387. Posture score 0-100 | Based on shoulder tilt, head forward, ear alignment |
| 388. Posture alerts | Voice alert after 5+ min sustained bad posture |
| 389. "Posture check karo" | Instant posture score on demand |
| 390. Bad posture streak | Counts consecutive bad frames before alerting |

### 391–400. Screen Time & Burnout
| Feature | What Happens |
|---|---|
| 391. Screen time tracker | Tracks total session time + time since last break |
| 392. Eye strain alert | "2 ghante se screen dekh rahe ho!" after 2 hours |
| 393. Blue light reminder | Warns after 8 PM to reduce brightness |
| 394. Break logging | "Break le raha hoon" → logs break + resets timer |
| 395. "Screen time batao" | Shows hours, break count, time since break |
| 396. Burnout risk score | 0-100% based on mood + screen + breaks + posture |
| 397. Burnout levels | LOW / MODERATE / HIGH with specific suggestions |
| 398. "Health report de" | Full wellness report: mood + screen + posture + burnout |
| 399. Unknown face detection | Camera spots new face → "Ye kaun hai?" after 15 sec |
| 400. Face greeting cooldown | Asks at most once per 2 minutes per unknown face |

---

## PHASE 13: JARVIS OS — Desktop Takeover (Features 401–440)

### 401–410. Floating HUD Overlay
| Feature | What Happens |
|---|---|
| 401. HUD overlay bar | Transparent always-on-top bar at top of screen |
| 402. HUD time display | Shows real-time clock HH:MM:SS |
| 403. HUD CPU monitor | Live CPU % with color coding (green/yellow/red) |
| 404. HUD RAM monitor | Live RAM % with color coding |
| 405. HUD mood badge | Real-time emotion icon from camera |
| 406. HUD mic status | Shows LIVE/MUTED/OFF status |
| 407. HUD drag support | Drag HUD bar to any screen position |
| 408. Win+C hotkey | Global hotkey to toggle HUD show/hide |
| 409. HUD quick screenshot | One-click screenshot from HUD bar |
| 410. HUD quick lock | One-click PC lock from HUD bar |

### 411–420. Focus Mode & Pomodoro
| Feature | What Happens |
|---|---|
| 411. Focus mode start | "Focus mode on karo" → blocks distracting apps |
| 412. Timed focus | "30 min focus" with auto-stop |
| 413. Focus mode stop | "Focus band karo" → session report |
| 414. Focus status | Shows duration, remaining time, blocked count |
| 415. Pomodoro timer | 25 min work / 5 min break Pomodoro |
| 416. Pomodoro status | Shows remaining time in current cycle |
| 417. Focus session log | All sessions logged with duration |
| 418. App blocking | Detects & warns when opening distracting apps |
| 419. Focus on HUD | HUD button toggles focus mode |
| 420. Focus persistence | Sessions saved to data/productivity/ |

### 421–430. Window Manager & Productivity
| Feature | What Happens |
|---|---|
| 421. Save layout | "Layout save karo coding" → saves all window positions |
| 422. Restore layout | "Coding layout lagao" → restores window arrangement |
| 423. List layouts | Shows all saved workspace layouts |
| 424. Delete layout | Remove old layouts |
| 425. App usage tracking | Tracks foreground app every 10 seconds |
| 426. App categorization | Productive 🟢 / Distracting 🔴 / Neutral ⚪ |
| 427. "App usage batao" | Per-app time with bar chart visualization |
| 428. Productivity score | 0-100 based on productive vs distracted ratio |
| 429. "Aaj ka summary de" | Full daily report: apps + score + time |
| 430. Daily data persistence | Usage data saved per-day |

### 431–440. File Intelligence & System Tray
| Feature | What Happens |
|---|---|
| 431. File search | "File dhundho [name]" → recursive search by name |
| 432. Search results | Sorted by date, shows size and age |
| 433. Duplicate finder | Hash-based duplicate file detection |
| 434. Folder size analysis | "Folder sizes batao" → shows biggest folders |
| 435. File encryption | Password-protected zip creation |
| 436. Close to tray | X button → minimizes to tray, stays running |
| 437. System tray icon | Cyan JARVIS icon in system tray |
| 438. Tray menu | Right-click tray → "Show JARVIS" to restore |
| 439. Background running | JARVIS runs even when window hidden |
| 440. Task Manager only | Only way to fully close is via Task Manager |

---

## Phase 14: Coding Copilot & Project Intelligence (35 Features)

### Live Code Assistant
| # | Feature | Details |
|---|---|---|
| 441. File reader | "Ye file padho" → reads and displays code file |
| 442. Bug finder | "Bug dhundho" → AI identifies bugs with line numbers |
| 443. Code explainer | "Explain karo" → line-by-line explanation |
| 444. Code optimizer | "Optimize karo" → AI rewrites for better performance |
| 445. Test generator | "Test likho" → generates comprehensive unit tests |
| 446. Doc generator | "Documentation banao" → creates docstrings/comments |
| 447. Language detection | Auto-detects 20+ programming languages |
| 448. VS Code integration | Attempts to read active VS Code file |

### Git Integration
| # | Feature | Details |
|---|---|---|
| 449. Git status | "Git status" → shows branch + changed files |
| 450. Git commit | "Commit karo 'message'" → stages all + commits |
| 451. Git push | "Push karo" → pushes to remote |
| 452. Git pull | "Pull karo" → pulls latest changes |
| 453. Git log | "Last 5 commits" → oneline graph log |
| 454. Git branch | "Branch banao" → creates + switches branch |
| 455. Git stash | "Stash karo" → stashes current changes |
| 456. Git diff | "Diff dikha" → shows change stats |
| 457. Auto git root | Automatically finds nearest .git directory |

### Project Scaffolding
| # | Feature | Details |
|---|---|---|
| 458. React scaffold | "React project banao" → Vite + React setup |
| 459. Python scaffold | "Python project" → src/, tests/, venv structure |
| 460. Flask scaffold | "Flask API banao" → full REST API boilerplate |
| 461. Django scaffold | "Django project" → complete Django scaffolding |
| 462. Node.js scaffold | "Node project" → package.json + index.js |
| 463. HTML scaffold | "HTML project" → index.html + CSS + JS |
| 464. Auto git init | All scaffolded projects get git init |

### Auto-Deploy & DevOps
| # | Feature | Details |
|---|---|---|
| 465. Auto-run project | "Project run karo" → detects type + launches |
| 466. Dockerfile gen | "Docker image banao" → generates Dockerfile |
| 467. Dockerignore gen | Auto-creates .dockerignore alongside Dockerfile |
| 468. README generator | "README banao" → AI-generated from project analysis |
| 469. Project info | "Project info" → shows type, deps, git branch |

### Code Review & Security
| # | Feature | Details |
|---|---|---|
| 470. Code review | "Review karo" → severity ratings + improvements |
| 471. Security scan | "Security scan" → finds hardcoded secrets, injections |
| 472. Code rating | "Rating do" → 1-10 quality score with breakdown |
| 473. Comment analysis | Checks comment density and documentation |
| 474. Error handling check | Verifies try/catch/error handling presence |
| 475. Type hint check | Validates type annotations in Python code |

---

## Phase 15: JARVIS FINAL — THE COMPLETE FORM (45 Features)

### Vision Mastery
| # | Feature | Details |
|---|---|---|
| 476. QR code scanner | "QR scan karo" → camera reads QR, auto-opens URL |
| 477. QR type detection | Auto-detects URL/email/phone from QR content |
| 478. Barcode scanner | "Barcode scan karo" → reads product barcodes |
| 479. Document scanner | "Document scan karo" → OCR extracts text from paper |
| 480. Receipt scanner | "Receipt scan karo" → extracts items + amounts |
| 481. Business card scanner | "Card scan karo" → extracts name, phone, email |
| 482. Auto-contact extract | Parsed contacts from business card auto-formatted |

### System Intelligence
| # | Feature | Details |
|---|---|---|
| 483. Storage cleanup | "Space free karo" → finds junk in Temp, Cache |
| 484. Temp cleaner | "Temp clean karo" → actually deletes temp files |
| 485. Junk size analysis | Shows MB recoverable per junk folder |
| 486. Startup optimizer | "PC slow hai" → lists startup programs from registry |
| 487. Startup warnings | Alerts when 8+ startup programs detected |
| 488. Network diagnostics | "Internet slow hai" → connectivity, DNS, ping tests |
| 489. WiFi info | Shows SSID, signal strength, speed |
| 490. Ping test | Measures latency to Google DNS (8.8.8.8) |
| 491. Battery info | "Battery kitni hai" → level, charging, time left |
| 492. Battery tips | Suggests charger action based on level |
| 493. Power plan check | Shows active Windows power plan |
| 494. Error log analysis | "Errors dikha" → reads Windows Event Log errors |
| 495. Disk health | "Disk space" → all drives with usage + warnings |
| 496. Drive full warning | Alerts when drive > 90% used |

### Social Intelligence
| # | Feature | Details |
|---|---|---|
| 497. Contact save | "Contact save karo" → saves name/phone/email |
| 498. Contact search | "Rahul ka number" → finds saved contacts |
| 499. Email drafting | "Email likho" → AI drafts formal/casual email |
| 500. Tone control | Formal/casual/friendly/professional email tones |
| 501. Smart reply | "Reply banao" → AI-crafted response to message |
| 502. Caption generator | "Instagram caption" → AI caption with hashtags |
| 503. Platform-aware | Captions optimized for Instagram/Twitter/LinkedIn |
| 504. Meeting summary | "Meeting summarize karo" → key decisions + actions |

### Natural Conversation Engine
| # | Feature | Details |
|---|---|---|
| 505. Story teller | "Kahani sunao" → AI-generated Hinglish stories |
| 506. Themed stories | Stories with custom themes (adventure, horror, etc.) |
| 507. Joke teller | "Joke sunao" → context-aware tech humor |
| 508. Personality evolution | JARVIS learns your favorite topics over time |
| 509. Personality stats | "Kitne din saath hue" → shows days, convos, topics |
| 510. Topic tracking | Tracks and learns from conversation patterns |

### Scrollytelling Web Builder (Default)
| # | Feature | Details |
|---|---|---|
| 511. Default scrollytelling | All websites now default to scrollytelling style |
| 512. Parallax effects | Auto-generated parallax backgrounds |
| 513. Scroll animations | IntersectionObserver-based entrance animations |
| 514. Cinematic typography | 6rem+ headings with editorial serif/sans mix |
| 515. Scroll progress bar | Fixed progress indicator at top of page |
| 516. Glass-morphism | Frosted glass effects on cards and navbars |
| 517. Custom cursor | Optional custom cursor effect |
| 518. Section transitions | CSS clip-path creative section dividers |
| 519. VS Code auto-open | Projects auto-open in VS Code |
| 520. Live server auto-run | Auto-deploys on localhost with browser preview |

---

## PDF Master — All-in-One Document Operations (60 Features)

### Merge / Split / Pages
| # | Feature | Details |
|---|---|---|
| 521. Merge PDF | "PDF merge karo" → combines multiple PDFs into one |
| 522. Split PDF | "PDF split karo" → splits into individual pages |
| 523. Extract pages | "Page 1-3 nikalo" → extracts specific page ranges |
| 524. Delete pages | "Page 3 delete karo" → removes specific pages |
| 525. Rearrange pages | "Pages reorder karo" → custom page order |

### Convert FROM PDF
| # | Feature | Details |
|---|---|---|
| 526. PDF to Word | "PDF ko Word banao" → extracts text to .docx |
| 527. PDF to DOCX | Alias for PDF to Word |
| 528. PDF to Excel | "PDF ko Excel banao" → data extraction to .xlsx |
| 529. PDF to PPT | "PDF ko PowerPoint" → image-based slides |
| 530. PDF to JPG | "PDF ko image banao" → pages as JPG files |
| 531. PDF to PNG | Pages as PNG files |
| 532. PDF to SVG | Pages as SVG vector |
| 533. PDF to GIF | Pages as GIF format |

### Convert TO PDF
| # | Feature | Details |
|---|---|---|
| 534. Word to PDF | "Word ko PDF banao" → via docx2pdf or COM |
| 535. DOCX to PDF | Alias for Word to PDF |
| 536. Excel to PDF | "Excel ko PDF" → via Excel COM |
| 537. PPT to PDF | "PPT ko PDF" → via PowerPoint COM |
| 538. PPTX to PDF | Alias for PPT to PDF |
| 539. JPG to PDF | "Image ko PDF" → Pillow conversion |
| 540. PNG to PDF | PNG to PDF conversion |
| 541. Image to PDF | Multiple images to single PDF |
| 542. HTML to PDF | "HTML ko PDF" → via Chrome/Edge headless |
| 543. TXT to PDF | "Text ko PDF" → via ReportLab |
| 544. URL to PDF | "Website ko PDF" → webpage capture |

### Edit / Modify
| # | Feature | Details |
|---|---|---|
| 545. Compress PDF | "PDF compress karo" → reduces file size |
| 546. Rotate PDF | "PDF rotate karo" → 90/180/270 degree rotation |
| 547. Lock PDF | "PDF lock karo" → password protection |
| 548. Unlock PDF | "PDF unlock karo" → removes password |
| 549. Add watermark | "Watermark lagao" → diagonal text watermark |
| 550. Add page numbers | "Page numbers lagao" → footer page numbers |
| 551. Grayscale PDF | "Black and white banao" → grayscale conversion |
| 552. Repair PDF | "PDF repair karo" → recovers corrupted pages |

### Extract / Metadata
| # | Feature | Details |
|---|---|---|
| 553. Extract text | "PDF ka text nikalo" → full text extraction |
| 554. Extract images | "PDF ki images nikalo" → all embedded images |
| 555. PDF metadata | "PDF info do" → title, author, pages, size |
| 556. Edit metadata | "Title/author change karo" → modifies metadata |
| 557. Remove metadata | "Metadata delete karo" → strips all metadata |

### Smart Features
| # | Feature | Details |
|---|---|---|
| 558. Auto file search | Say file NAME only → auto-searches Desktop/Docs/Downloads |
| 559. Auto-open result | Output files auto-open after conversion |
| 560. Output folder | All results saved to ~/Desktop/JarvisPDF/ |

---

**Total Features: 580 (Phase 1-15 + PDF Master)**