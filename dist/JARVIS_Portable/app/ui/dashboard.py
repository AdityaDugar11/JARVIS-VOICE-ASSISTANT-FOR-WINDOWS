"""
JARVIS // ADVANCED AI SYSTEM — Dashboard v3
Fixes: smooth camera, working sphere, mic mute, camera vision,
       settings persistence, layout gaps.

Run: python ui/dashboard.py
"""

import customtkinter as ctk
import threading
import asyncio
import sys
import os
import time
import queue
import math
import json
import base64
import io
from datetime import datetime

PROJECT_ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, PROJECT_ROOT)

try:
    import psutil
    _PSUTIL = True
except ImportError:
    _PSUTIL = False

try:
    import cv2
    from PIL import Image, ImageTk
    _CAMERA = True
except ImportError:
    _CAMERA = False

# ── Colors ───────────────────────────────────────────────────
BG = "#000000"
BG_PANEL = "#0a0a12"
BG_CARD = "#111118"
BORDER = "#1a1a2a"
CYAN = "#00d4ff"
CYAN_DIM = "#005577"
BLUE = "#4488ff"
MAGENTA = "#ff44cc"
GREEN = "#00ff88"
RED = "#ff3355"
YELLOW = "#ffc107"
ORANGE = "#ff8800"
WHITE = "#e0e8f0"
GREY = "#5a6a7a"
DARK_GREY = "#333340"

SETTINGS_FILE = os.path.join(PROJECT_ROOT, "config", "ui_settings.json")


# ══════════════════════════════════════════════════════════════
# ── ENERGY SPHERE ──
# ══════════════════════════════════════════════════════════════
class EnergySphere(ctk.CTkCanvas):
    """3D wireframe energy orb — cyan/blue to pink/magenta gradient."""

    def __init__(self, parent, size=300, **kwargs):
        super().__init__(parent, width=size, height=size,
                         bg=BG, highlightthickness=0, **kwargs)
        self.size = size
        self.cx = size // 2
        self.cy = size // 2
        self.base_radius = size * 0.35
        self.radius = self.base_radius
        self.target_radius = self.base_radius
        self.angle_x = 0
        self.angle_y = 0
        self.is_speaking = False
        self.is_listening = False  # User is speaking
        self.pulse_phase = 0
        self.listen_phase = 0
        self.num_points = 140
        self.points_3d = self._fibonacci_sphere(self.num_points)
        self.edges = self._compute_edges()
        self._running = True
        self._animate()

    def _fibonacci_sphere(self, n):
        pts = []
        golden = (1 + math.sqrt(5)) / 2
        for i in range(n):
            theta = math.acos(1 - 2 * (i + 0.5) / n)
            phi = 2 * math.pi * i / golden
            pts.append((
                math.sin(theta) * math.cos(phi),
                math.sin(theta) * math.sin(phi),
                math.cos(theta),
            ))
        return pts

    def _compute_edges(self):
        edges = []
        pts = self.points_3d
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                dx = pts[i][0] - pts[j][0]
                dy = pts[i][1] - pts[j][1]
                dz = pts[i][2] - pts[j][2]
                if dx*dx + dy*dy + dz*dz < 0.49:  # threshold^2
                    edges.append((i, j))
        return edges

    def set_speaking(self, state: bool):
        self.is_speaking = state
        if state:
            self.target_radius = self.base_radius * 1.18
        elif not self.is_listening:
            self.target_radius = self.base_radius

    def set_listening(self, state: bool):
        """User is speaking — sphere reacts with gentler pulse."""
        self.is_listening = state
        if state:
            self.target_radius = self.base_radius * 1.08
        elif not self.is_speaking:
            self.target_radius = self.base_radius

    def _draw(self):
        self.delete("all")
        cx, cy = self.cx, self.cy

        # Smooth radius
        self.radius += (self.target_radius - self.radius) * 0.12
        r = self.radius

        # Pulse when JARVIS speaks (strong cyan pulse)
        if self.is_speaking:
            self.pulse_phase += 0.25
            r += math.sin(self.pulse_phase) * self.base_radius * 0.1
        else:
            self.pulse_phase *= 0.9

        # Pulse when user speaks (gentle green pulse)
        if self.is_listening:
            self.listen_phase += 0.15
            r += math.sin(self.listen_phase) * self.base_radius * 0.05
        else:
            self.listen_phase *= 0.9

        ax, ay = self.angle_x, self.angle_y
        cos_y, sin_y = math.cos(ay), math.sin(ay)
        cos_x, sin_x = math.cos(ax), math.sin(ax)

        projected = []
        for px, py, pz in self.points_3d:
            # Rotate Y then X
            x2 = px * cos_y + pz * sin_y
            z2 = -px * sin_y + pz * cos_y
            y2 = py * cos_x - z2 * sin_x
            z3 = py * sin_x + z2 * cos_x

            # Organic distortion when speaking
            if self.is_speaking:
                noise = math.sin(px * 4 + self.pulse_phase * 0.7) * 0.08
                x2 *= (1 + noise)
                y2 *= (1 + noise * 0.6)

            sx = cx + x2 * r
            sy = cy + y2 * r
            depth = (z3 + 1) / 2

            # Color: cyan-blue left → pink-magenta right
            t = max(0.0, min(1.0, (x2 + 1) / 2))  # Clamp to [0, 1]
            cr = int(t * 255)
            cg = int(212 - t * 144)
            cb = int(255 - t * 51)
            fade = 0.25 + 0.75 * max(0.0, min(1.0, depth))
            # Clamp all RGB to valid [0, 255]
            cr = max(0, min(255, int(cr * fade)))
            cg = max(0, min(255, int(cg * fade)))
            cb = max(0, min(255, int(cb * fade)))
            color = f"#{cr:02x}{cg:02x}{cb:02x}"

            projected.append((sx, sy, color, depth))

        # Draw edges
        for i, j in self.edges:
            d1, d2 = projected[i][3], projected[j][3]
            if d1 > 0.3 and d2 > 0.3:
                c = projected[i][2] if d1 > d2 else projected[j][2]
                self.create_line(
                    projected[i][0], projected[i][1],
                    projected[j][0], projected[j][1],
                    fill=c, width=1,
                )

        # Draw dots
        for sx, sy, color, depth in projected:
            if depth > 0.15:
                dr = 1.2 + depth * 2.5
                self.create_oval(sx - dr, sy - dr, sx + dr, sy + dr,
                                 fill=color, outline="")

        # Glow ring
        glow_r = r * 1.05
        self.create_oval(cx - glow_r, cy - glow_r, cx + glow_r, cy + glow_r,
                         outline="#0a2a3a", width=1)

    def _animate(self):
        if not self._running:
            return
        # Spin faster when active
        speed = 1.0
        if self.is_speaking:
            speed = 2.0
        elif self.is_listening:
            speed = 1.5
        self.angle_y += 0.015 * speed
        self.angle_x += 0.006 * speed
        self._draw()
        self.after(40, self._animate)

    def stop(self):
        self._running = False


# ══════════════════════════════════════════════════════════════
# ── DASHBOARD ──
# ══════════════════════════════════════════════════════════════
class JarvisDashboard(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("JARVIS // ADVANCED AI SYSTEM")
        self.geometry("1300x780")
        self.minsize(1100, 650)
        self.configure(fg_color=BG)

        # State
        self._jarvis = None
        self._jarvis_thread = None
        self._jarvis_loop = None
        self._engine_ready = False
        self._event_queue = queue.Queue()
        self._mic_muted = False

        # Camera state
        self._camera_active = False
        self._camera_cap = None
        self._camera_photo = None
        self._latest_frame = None  # Latest raw BGR frame for vision

        # Security state
        self._biometric = None  # Set after engine starts
        self._is_locked = True  # Start locked
        self._lock_overlay = None  # Lock screen overlay frame
        self._pin_entered = ""
        self._screen_share_active = False

        # Load settings
        self.settings = self._load_settings()

        self._build_ui()
        self._build_lock_screen()  # Build lock overlay on top
        self._process_event_queue()
        self._update_stats_loop()

        # Phase 13: Override close button → minimize to system tray
        self.protocol("WM_DELETE_WINDOW", self._minimize_to_tray)

        # Phase 13: Start system tray icon in background
        self._tray_icon = None
        self._start_tray_icon()

        # Phase 13: App usage tracking timer (every 10 seconds)
        self._start_app_tracking()

        self.after(500, self._ignition)

    # ══════════════════════════════════════════════════════════
    # ── SETTINGS PERSISTENCE ──
    # ══════════════════════════════════════════════════════════
    def _load_settings(self):
        defaults = {
            "user_name": "Boss",
            "language": "Hinglish",
            "tts_speed": 1.0,
            "accent_color": "Cyan",
            "sphere_size": 300,
        }
        try:
            if os.path.exists(SETTINGS_FILE):
                with open(SETTINGS_FILE, 'r') as f:
                    saved = json.load(f)
                defaults.update(saved)
        except Exception:
            pass
        return defaults

    def _save_settings_to_file(self):
        os.makedirs(os.path.dirname(SETTINGS_FILE), exist_ok=True)
        with open(SETTINGS_FILE, 'w') as f:
            json.dump(self.settings, f, indent=2)

    # ══════════════════════════════════════════════════════════
    # ── BUILD UI ──
    # ══════════════════════════════════════════════════════════
    def _build_ui(self):
        self.main = ctk.CTkFrame(self, fg_color=BG)
        self.main.pack(fill="both", expand=True, padx=6, pady=6)
        self.main.grid_columnconfigure(0, weight=2)
        self.main.grid_columnconfigure(1, weight=3)
        self.main.grid_columnconfigure(2, weight=3)  # Wider right column
        self.main.grid_rowconfigure(0, weight=1)

        self._build_left()
        self._build_center()
        self._build_right()

    # ── LEFT COLUMN ──────────────────────────────────────────
    def _build_left(self):
        left = ctk.CTkFrame(self.main, fg_color="transparent")
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 3))
        left.grid_rowconfigure(2, weight=2)   # Process list gets more space
        left.grid_rowconfigure(3, weight=3)   # Camera gets most space

        # ── SYSTEM MONITOR ──
        stats = ctk.CTkFrame(left, fg_color=BG_PANEL, corner_radius=6,
                              border_width=1, border_color=BORDER)
        stats.grid(row=0, column=0, sticky="ew", pady=(0, 4))

        ctk.CTkLabel(stats, text="SYSTEM MONITOR",
                      font=("Consolas", 11, "bold"),
                      text_color=CYAN).pack(anchor="w", padx=10, pady=(6, 2))

        self.stat_bars = {}
        for name in ["Memory", "CPU", "Disk", "System Health"]:
            row = ctk.CTkFrame(stats, fg_color="transparent")
            row.pack(fill="x", padx=10, pady=1)

            ctk.CTkLabel(row, text=name, font=("Consolas", 9),
                          text_color=GREY, width=95, anchor="w").pack(side="left")

            bar = ctk.CTkProgressBar(row, height=10, corner_radius=3,
                                      progress_color=CYAN, fg_color=DARK_GREY)
            bar.pack(side="left", fill="x", expand=True, padx=4)
            bar.set(0)

            val = ctk.CTkLabel(row, text="—", font=("Consolas", 9),
                                text_color=WHITE, width=35, anchor="e")
            val.pack(side="right")
            self.stat_bars[name] = {"bar": bar, "val": val}

        ctk.CTkFrame(stats, fg_color="transparent", height=4).pack()

        # ── START/STOP ──
        self.start_btn = ctk.CTkButton(
            left, text="⏻  STARTING...",
            font=("Consolas", 12, "bold"),
            fg_color=YELLOW, text_color="#000",
            hover_color="#ccaa00", height=36, corner_radius=6,
            command=self._toggle_jarvis, state="disabled",
        )
        self.start_btn.grid(row=1, column=0, sticky="ew", pady=(0, 4))

        # ── TOP PROCESSES ──
        proc_frame = ctk.CTkFrame(left, fg_color=BG_PANEL, corner_radius=6,
                                    border_width=1, border_color=BORDER)
        proc_frame.grid(row=2, column=0, sticky="nsew", pady=(0, 4))

        ph = ctk.CTkFrame(proc_frame, fg_color="transparent")
        ph.pack(fill="x", padx=10, pady=(6, 2))
        ctk.CTkLabel(ph, text="TOP PROCESSES", font=("Consolas", 11, "bold"),
                      text_color=CYAN).pack(side="left")
        ctk.CTkButton(ph, text="↻", width=22, height=22,
                       font=("Consolas", 11), fg_color=DARK_GREY,
                       hover_color=CYAN_DIM, text_color=WHITE,
                       command=self._refresh_processes).pack(side="right")

        self.process_list = ctk.CTkScrollableFrame(
            proc_frame, fg_color=BG_CARD, corner_radius=3,
            scrollbar_button_color=DARK_GREY,
        )
        self.process_list.pack(fill="both", expand=True, padx=6, pady=(0, 6))
        self._refresh_processes()

        # ── LIVE CAMERA ──
        cam_frame = ctk.CTkFrame(left, fg_color=BG_PANEL, corner_radius=6,
                                   border_width=1, border_color=BORDER)
        cam_frame.grid(row=3, column=0, sticky="nsew")

        cam_header = ctk.CTkFrame(cam_frame, fg_color="transparent")
        cam_header.pack(fill="x", padx=10, pady=(6, 2))
        ctk.CTkLabel(cam_header, text="LIVE CAMERA", font=("Consolas", 11, "bold"),
                      text_color=CYAN).pack(side="left")

        # Phase 12: Emotion badge (updates in real-time from camera loop)
        self._emotion_label = ctk.CTkLabel(
            cam_header, text="😐 Neutral",
            font=("Consolas", 10), text_color=YELLOW,
        )
        self._emotion_label.pack(side="right")

        self.camera_label = ctk.CTkLabel(
            cam_frame, text="📷 Camera Off",
            font=("Consolas", 10), text_color=GREY,
            fg_color=BG_CARD, corner_radius=4,
        )
        self.camera_label.pack(fill="both", expand=True, padx=6, pady=(0, 6))

    # ── CENTER COLUMN ────────────────────────────────────────
    def _build_center(self):
        center = ctk.CTkFrame(self.main, fg_color="transparent")
        center.grid(row=0, column=1, sticky="nsew", padx=3)
        center.grid_rowconfigure(1, weight=1)

        # Title
        ctk.CTkLabel(center, text="JARVIS // ADVANCED AI SYSTEM",
                      font=("Consolas", 14, "bold"),
                      text_color=CYAN).pack(pady=(8, 0))

        self.mic_label = ctk.CTkLabel(
            center, text="⏳ INITIALIZING...",
            font=("Consolas", 11), text_color=YELLOW,
        )
        self.mic_label.pack(pady=(2, 4))

        # ── ENERGY SPHERE ──
        sphere_size = self.settings.get("sphere_size", 300)
        self.energy_sphere = EnergySphere(center, size=sphere_size)
        self.energy_sphere.pack(pady=5, expand=True)

        self.sphere_status = ctk.CTkLabel(
            center, text="SYSTEM STATUS: STARTING",
            font=("Consolas", 10), text_color=GREY,
        )
        self.sphere_status.pack(pady=(0, 4))

        # ── COMMAND INPUT ──
        inp = ctk.CTkFrame(center, fg_color=BG_PANEL, corner_radius=6,
                             border_width=1, border_color=BORDER)
        inp.pack(fill="x", padx=8, pady=(4, 4))

        inner = ctk.CTkFrame(inp, fg_color="transparent")
        inner.pack(fill="x", padx=6, pady=6)
        inner.grid_columnconfigure(0, weight=1)

        self.command_input = ctk.CTkEntry(
            inner, placeholder_text="Type a command to JARVIS...",
            font=("Consolas", 12), height=34, corner_radius=5,
            fg_color=BG_CARD, border_color=CYAN_DIM, border_width=1,
            text_color=WHITE,
        )
        self.command_input.grid(row=0, column=0, sticky="ew", padx=(0, 4))
        self.command_input.bind("<Return>", self._on_command_enter)

        ctk.CTkButton(
            inner, text="SEND ▶", font=("Consolas", 11, "bold"),
            fg_color=CYAN, text_color="#000", hover_color=CYAN_DIM,
            width=75, height=34, corner_radius=5,
            command=self._send_command,
        ).grid(row=0, column=1)

    # ── RIGHT COLUMN ─────────────────────────────────────────
    def _build_right(self):
        right = ctk.CTkFrame(self.main, fg_color="transparent")
        right.grid(row=0, column=2, sticky="nsew", padx=(3, 0))
        right.grid_rowconfigure(1, weight=1)

        # ── CONTROLS: Camera, Mic, Settings ──
        ctrl = ctk.CTkFrame(right, fg_color=BG_PANEL, corner_radius=6,
                              border_width=1, border_color=BORDER)
        ctrl.grid(row=0, column=0, sticky="ew", pady=(0, 4))

        ci = ctk.CTkFrame(ctrl, fg_color="transparent")
        ci.pack(fill="x", padx=8, pady=6)

        self.cam_btn = ctk.CTkButton(
            ci, text="📷 Camera", font=("Consolas", 10),
            width=90, height=28, fg_color=DARK_GREY,
            hover_color=CYAN_DIM, text_color=WHITE, corner_radius=5,
            command=self._toggle_camera,
        )
        self.cam_btn.pack(side="left", padx=(0, 4))

        self.mic_btn = ctk.CTkButton(
            ci, text="🎤 Mic ON", font=("Consolas", 10),
            width=80, height=28, fg_color=GREEN,
            hover_color="#00cc70", text_color="#000", corner_radius=5,
            command=self._toggle_mic,
        )
        self.mic_btn.pack(side="left", padx=(0, 4))

        self.screen_share_btn = ctk.CTkButton(
            ci, text="🖥️ Screen", font=("Consolas", 10),
            width=90, height=28, fg_color=DARK_GREY,
            hover_color=CYAN_DIM, text_color=WHITE, corner_radius=5,
            command=self._toggle_screen_share,
        )
        self.screen_share_btn.pack(side="left", padx=(0, 4))

        self.lock_btn = ctk.CTkButton(
            ci, text="🔐", font=("Consolas", 10),
            width=32, height=28, fg_color=DARK_GREY,
            hover_color=RED, text_color=WHITE, corner_radius=5,
            command=self._lock_jarvis,
        )
        self.lock_btn.pack(side="left", padx=(0, 4))

        ctk.CTkLabel(ci, text="ADITYA DUGAR",
                      font=("Consolas", 9, "bold"),
                      text_color=CYAN).pack(side="right")

        # ── COMMUNICATIONS LOG (fills rest of right column) ──
        log_frame = ctk.CTkFrame(right, fg_color=BG_PANEL, corner_radius=6,
                                   border_width=1, border_color=BORDER)
        log_frame.grid(row=1, column=0, sticky="nsew")

        ctk.CTkLabel(log_frame, text="COMMUNICATIONS LOG",
                      font=("Consolas", 11, "bold"),
                      text_color=CYAN).pack(anchor="w", padx=10, pady=(6, 2))

        self.history_text = ctk.CTkTextbox(
            log_frame, font=("Consolas", 11),
            fg_color=BG_CARD, text_color=WHITE,
            corner_radius=3, wrap="word",
            border_width=1, border_color=BORDER,
        )
        self.history_text.pack(fill="both", expand=True, padx=6, pady=(0, 6))

    # ══════════════════════════════════════════════════════════
    # ── PROCESS MANAGER ──
    # ══════════════════════════════════════════════════════════
    def _refresh_processes(self):
        for w in self.process_list.winfo_children():
            w.destroy()

        if not _PSUTIL:
            ctk.CTkLabel(self.process_list, text="psutil not installed",
                          font=("Consolas", 9), text_color=GREY).pack()
            return

        try:
            procs = []
            for p in psutil.process_iter(['pid', 'name', 'memory_percent']):
                try:
                    info = p.info
                    if info.get('memory_percent') and info['memory_percent'] > 0.1:
                        procs.append(info)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass

            procs.sort(key=lambda x: x.get('memory_percent', 0), reverse=True)

            for proc in procs[:12]:
                name = proc['name'][:20]
                mem = proc.get('memory_percent', 0)
                pid = proc['pid']

                row = ctk.CTkFrame(self.process_list, fg_color="transparent", height=22)
                row.pack(fill="x", pady=1)
                row.pack_propagate(False)

                ctk.CTkLabel(row, text=name, font=("Consolas", 9),
                              text_color=WHITE, anchor="w", width=130).pack(side="left")

                color = GREEN if mem < 5 else (YELLOW if mem < 15 else RED)
                ctk.CTkLabel(row, text=f"{mem:.1f}%", font=("Consolas", 9),
                              text_color=color, width=40).pack(side="left")

                ctk.CTkButton(
                    row, text="✕", width=18, height=18,
                    font=("Consolas", 8), fg_color=DARK_GREY,
                    hover_color=RED, text_color=GREY, corner_radius=3,
                    command=lambda p=pid: self._kill_process(p),
                ).pack(side="right", padx=2)
        except Exception:
            pass

    def _kill_process(self, pid):
        try:
            p = psutil.Process(pid)
            name = p.name()
            p.terminate()
            self._log(f"Killed: {name} (PID {pid})")
            self.after(500, self._refresh_processes)
        except Exception as e:
            self._log(f"Kill failed: {e}")

    # ══════════════════════════════════════════════════════════
    # ── CAMERA (smooth live feed using after()) ──
    # ══════════════════════════════════════════════════════════
    def _toggle_camera(self):
        if self._camera_active:
            self._stop_camera()
        else:
            self._start_camera()

    def _start_camera(self):
        if not _CAMERA:
            self._log("Install: pip install opencv-python pillow")
            return

        try:
            self._camera_cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
            if not self._camera_cap.isOpened():
                self._camera_cap = cv2.VideoCapture(0)
            if not self._camera_cap.isOpened():
                self._log("Camera not available")
                return

            self._camera_cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
            self._camera_cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
            self._camera_cap.set(cv2.CAP_PROP_FPS, 30)

            self._camera_active = True
            self.cam_btn.configure(text="📷 ON", fg_color=GREEN, text_color="#000")
            self._log("Camera started")
            self._update_camera_frame()  # Start main-thread update loop
        except Exception as e:
            self._log(f"Camera error: {e}")

    def _update_camera_frame(self):
        """Update camera frame on MAIN THREAD using after() — no blinking."""
        if not self._camera_active or not self._camera_cap:
            return

        ret, frame = self._camera_cap.read()
        if ret:
            # Store raw frame for vision queries
            self._latest_frame = frame.copy()

            # Phase 3: Ambient vision analysis (async, periodic)
            if self._jarvis and hasattr(self._jarvis, 'omniscient_vision'):
                ov = self._jarvis.omniscient_vision
                if ov.is_active and self._jarvis_loop and not self._jarvis_loop.is_closed():
                    asyncio.run_coroutine_threadsafe(
                        ov.analyze_frame(frame.copy()),
                        self._jarvis_loop,
                    )
                # Gesture detection (sync, fast)
                if ov._gesture_enabled:
                    gesture = ov.detect_gesture(frame)
                    if gesture:
                        self._log(f"🤚 Gesture: {gesture}")

            # Phase 9: AR overlay if active
            display_frame = frame
            if self._jarvis and hasattr(self._jarvis, 'spatial'):
                if self._jarvis.spatial.is_ar_active:
                    try:
                        ar_frame = self._jarvis.spatial.generate_ar_frame(frame)
                        if ar_frame is not None:
                            display_frame = ar_frame
                    except Exception as e:
                        print(f"[AR ERROR] {e}")
                        display_frame = frame

            # Intruder detection: lock Windows if unknown face while locked
            # Use sync _detect_faces (OpenCV Haar cascade) — NOT async recognize_face
            if (self._jarvis and hasattr(self._jarvis, '_biometric') and
                    self._is_locked and hasattr(self._jarvis, 'face_memory')):
                try:
                    fm = self._jarvis.face_memory
                    if hasattr(fm, '_detect_faces'):
                        faces = fm._detect_faces(frame)
                        if faces:
                            # Face detected while locked — count frames
                            if not hasattr(self, '_intruder_count'):
                                self._intruder_count = 0
                            self._intruder_count += 1
                            if self._intruder_count > 300:  # ~10 sec at 30fps
                                self._intruder_count = 0
                                self._log("🚨 Unknown presence detected! Locking Windows...")
                                import ctypes
                                ctypes.windll.user32.LockWorkStation()
                        else:
                            self._intruder_count = 0
                except Exception:
                    pass

            # Phase 12: Real-time emotion detection (every 30 frames)
            if (self._jarvis and hasattr(self._jarvis, 'emotion_ai')
                    and not self._is_locked):
                if not hasattr(self, '_emotion_frame_count'):
                    self._emotion_frame_count = 0
                self._emotion_frame_count += 1
                if self._emotion_frame_count >= 30:  # ~1 second
                    self._emotion_frame_count = 0
                    try:
                        result = self._jarvis.emotion_ai.detect_emotion(frame)
                        if result["emotion"] != "unknown":
                            icon = result["icon"]
                            # Update emotion badge on dashboard (if label exists)
                            if hasattr(self, '_emotion_label'):
                                self._emotion_label.configure(
                                    text=f"{icon} {result['emotion'].capitalize()}")

                        # Posture check (every 5 seconds = 150 frames)
                        if not hasattr(self, '_posture_frame_count'):
                            self._posture_frame_count = 0
                        self._posture_frame_count += 1
                        if self._posture_frame_count >= 5:
                            self._posture_frame_count = 0
                            posture = self._jarvis.emotion_ai.check_posture(frame)
                            if posture.get("alert"):
                                self._log(f"🧘 {posture['alert']}")
                                if (self._jarvis_loop and
                                        not self._jarvis_loop.is_closed()):
                                    asyncio.run_coroutine_threadsafe(
                                        self._jarvis._speak(posture['alert']),
                                        self._jarvis_loop)

                        # Screen time check (every 60 seconds = ~60 emotion ticks)
                        if not hasattr(self, '_screen_check_count'):
                            self._screen_check_count = 0
                        self._screen_check_count += 1
                        if self._screen_check_count >= 60:
                            self._screen_check_count = 0
                            screen = self._jarvis.emotion_ai.check_screen_time()
                            if screen.get("alert"):
                                self._log(f"🖥 {screen['alert']}")
                                if (self._jarvis_loop and
                                        not self._jarvis_loop.is_closed()):
                                    asyncio.run_coroutine_threadsafe(
                                        self._jarvis._speak(screen['alert']),
                                        self._jarvis_loop)

                    except Exception as e:
                        pass  # Silent fail for emotion detection

            # Unknown face greeting: ask "who is this?" for new faces
            if (self._jarvis and hasattr(self._jarvis, 'face_memory')
                    and not self._is_locked):
                if not hasattr(self, '_unknown_face_counter'):
                    self._unknown_face_counter = 0
                    self._last_face_ask = 0
                    self._face_check_frame = 0
                self._face_check_frame += 1
                if self._face_check_frame >= 90:  # Check every ~3 seconds
                    self._face_check_frame = 0
                    try:
                        fm = self._jarvis.face_memory
                        faces = fm._detect_faces(frame)
                        if faces and fm._db:
                            # Face detected AND we have known faces to compare
                            largest = max(faces, key=lambda f: f[2] * f[3])
                            crop = fm._extract_face_crop(frame, largest)
                            hist = fm._compute_histogram(crop)
                            # Check against all known faces
                            best_score = 0.0
                            for key, person in fm._db.items():
                                if "histogram" in person:
                                    score = fm._compare_histograms(hist, person["histogram"])
                                    best_score = max(best_score, score)
                            if best_score < 0.65:
                                # Unknown face!
                                self._unknown_face_counter += 1
                                now = time.time()
                                # Ask after seeing unknown face 5 times (~15 sec)
                                # and at most once per 2 minutes
                                if (self._unknown_face_counter >= 5 and
                                        now - self._last_face_ask > 120):
                                    self._unknown_face_counter = 0
                                    self._last_face_ask = now
                                    self._log("👤 Unknown face detected! Asking who it is...")
                                    if (self._jarvis_loop and
                                            not self._jarvis_loop.is_closed()):
                                        asyncio.run_coroutine_threadsafe(
                                            self._jarvis._speak(
                                                "Boss, ek naya chehra dikh raha hai camera mein. "
                                                "Ye kaun hai? Batao toh yaad rakh lunga."),
                                            self._jarvis_loop)
                            else:
                                self._unknown_face_counter = 0
                        elif faces and not fm._db:
                            # Faces detected but no known faces at all — skip
                            pass
                    except Exception:
                        pass

            # Convert BGR → RGB → PIL → CTkImage (no HiDPI warning)
            frame_rgb = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
            frame_resized = cv2.resize(frame_rgb, (280, 210))
            img = Image.fromarray(frame_resized)
            photo = ctk.CTkImage(light_image=img, dark_image=img, size=(280, 210))

            # Update label (keep reference to prevent garbage collection)
            self._camera_photo = photo
            self.camera_label.configure(image=photo, text="")

        # Schedule next frame (33ms = ~30 FPS)
        if self._camera_active:
            self.after(33, self._update_camera_frame)

    def _stop_camera(self):
        self._camera_active = False
        if self._camera_cap:
            self._camera_cap.release()
            self._camera_cap = None

        self._latest_frame = None
        self._camera_photo = None
        self.cam_btn.configure(text="📷 Camera", fg_color=DARK_GREY, text_color=WHITE)
        self.camera_label.configure(image="", text="📷 Camera Off")
        self._log("Camera stopped")

    def capture_frame_base64(self) -> str:
        """Capture current camera frame as base64 JPEG for vision queries."""
        if self._latest_frame is None:
            return ""
        try:
            _, buf = cv2.imencode('.jpg', self._latest_frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
            return base64.b64encode(buf).decode('utf-8')
        except Exception:
            return ""

    # ══════════════════════════════════════════════════════════
    # ── MIC TOGGLE (actually mutes/unmutes) ──
    # ══════════════════════════════════════════════════════════
    def _toggle_mic(self):
        if self._mic_muted:
            # Unmute
            self._mic_muted = False
            self.mic_btn.configure(text="🎤 Mic ON", fg_color=GREEN, text_color="#000")
            self.mic_label.configure(text="🎤 LISTENING...", text_color=GREEN)
            if self._jarvis:
                self._jarvis._mic_muted = False
            self._log("Mic unmuted")
        else:
            # Mute
            self._mic_muted = True
            self.mic_btn.configure(text="🎤 Mic OFF", fg_color=RED, text_color=WHITE)
            self.mic_label.configure(text="🔇 MIC MUTED", text_color=RED)
            if self._jarvis:
                self._jarvis._mic_muted = True
            self._log("Mic muted")

    # ══════════════════════════════════════════════════════════
    # ── SETTINGS (persistent) ──
    # ══════════════════════════════════════════════════════════
    def _open_settings(self):
        win = ctk.CTkToplevel(self)
        win.title("JARVIS Settings")
        win.geometry("450x520")
        win.configure(fg_color=BG_PANEL)
        win.transient(self)
        win.grab_set()

        ctk.CTkLabel(win, text="⚙️  JARVIS SETTINGS",
                      font=("Consolas", 16, "bold"),
                      text_color=CYAN).pack(pady=(15, 12))

        # ── User Profile ──
        s1 = ctk.CTkFrame(win, fg_color=BG_CARD, corner_radius=6)
        s1.pack(fill="x", padx=16, pady=4)
        ctk.CTkLabel(s1, text="USER PROFILE", font=("Consolas", 10, "bold"),
                      text_color=CYAN).pack(anchor="w", padx=10, pady=(6, 2))

        r1 = ctk.CTkFrame(s1, fg_color="transparent")
        r1.pack(fill="x", padx=10, pady=2)
        ctk.CTkLabel(r1, text="Name:", font=("Consolas", 10),
                      text_color=GREY).pack(side="left")
        name_entry = ctk.CTkEntry(r1, font=("Consolas", 10),
                                    fg_color=BG_PANEL, border_color=BORDER, width=180)
        name_entry.pack(side="right")
        name_entry.insert(0, self.settings.get("user_name", "Boss"))

        r2 = ctk.CTkFrame(s1, fg_color="transparent")
        r2.pack(fill="x", padx=10, pady=2)
        ctk.CTkLabel(r2, text="Language:", font=("Consolas", 10),
                      text_color=GREY).pack(side="left")
        lang_menu = ctk.CTkOptionMenu(
            r2, values=["Hinglish", "English", "Hindi"],
            font=("Consolas", 10), fg_color=BG_PANEL,
            button_color=CYAN_DIM, dropdown_fg_color=BG_CARD, width=140,
        )
        lang_menu.pack(side="right")
        lang_menu.set(self.settings.get("language", "Hinglish"))
        ctk.CTkFrame(s1, fg_color="transparent", height=4).pack()

        # ── Voice ──
        s2 = ctk.CTkFrame(win, fg_color=BG_CARD, corner_radius=6)
        s2.pack(fill="x", padx=16, pady=4)
        ctk.CTkLabel(s2, text="VOICE", font=("Consolas", 10, "bold"),
                      text_color=CYAN).pack(anchor="w", padx=10, pady=(6, 2))

        r3 = ctk.CTkFrame(s2, fg_color="transparent")
        r3.pack(fill="x", padx=10, pady=2)
        ctk.CTkLabel(r3, text="TTS Speed:", font=("Consolas", 10),
                      text_color=GREY).pack(side="left")
        speed_slider = ctk.CTkSlider(r3, from_=0.5, to=2.0, number_of_steps=15,
                                       progress_color=CYAN, button_color=CYAN,
                                       fg_color=DARK_GREY, width=140)
        speed_slider.pack(side="right")
        speed_slider.set(self.settings.get("tts_speed", 1.0))

        speed_val = ctk.CTkLabel(r3, text=f"{self.settings.get('tts_speed', 1.0):.1f}x",
                                   font=("Consolas", 9), text_color=WHITE, width=30)
        speed_val.pack(side="right", padx=4)

        def update_speed_label(val):
            speed_val.configure(text=f"{val:.1f}x")
        speed_slider.configure(command=update_speed_label)
        ctk.CTkFrame(s2, fg_color="transparent", height=4).pack()

        # ── UI ──
        s3 = ctk.CTkFrame(win, fg_color=BG_CARD, corner_radius=6)
        s3.pack(fill="x", padx=16, pady=4)
        ctk.CTkLabel(s3, text="UI CUSTOMIZATION", font=("Consolas", 10, "bold"),
                      text_color=CYAN).pack(anchor="w", padx=10, pady=(6, 2))

        r4 = ctk.CTkFrame(s3, fg_color="transparent")
        r4.pack(fill="x", padx=10, pady=2)
        ctk.CTkLabel(r4, text="Accent:", font=("Consolas", 10),
                      text_color=GREY).pack(side="left")
        accent_menu = ctk.CTkOptionMenu(
            r4, values=["Cyan", "Green", "Gold", "Purple", "Red"],
            font=("Consolas", 10), fg_color=BG_PANEL,
            button_color=CYAN_DIM, dropdown_fg_color=BG_CARD, width=140,
        )
        accent_menu.pack(side="right")
        accent_menu.set(self.settings.get("accent_color", "Cyan"))

        r5 = ctk.CTkFrame(s3, fg_color="transparent")
        r5.pack(fill="x", padx=10, pady=2)
        ctk.CTkLabel(r5, text="Sphere Size:", font=("Consolas", 10),
                      text_color=GREY).pack(side="left")
        sphere_slider = ctk.CTkSlider(r5, from_=200, to=400, number_of_steps=8,
                                        progress_color=CYAN, button_color=CYAN,
                                        fg_color=DARK_GREY, width=140)
        sphere_slider.pack(side="right")
        sphere_slider.set(self.settings.get("sphere_size", 300))
        ctk.CTkFrame(s3, fg_color="transparent", height=4).pack()

        # ── Save button ──
        def save_and_close():
            self.settings["user_name"] = name_entry.get()
            self.settings["language"] = lang_menu.get()
            self.settings["tts_speed"] = round(speed_slider.get(), 1)
            self.settings["accent_color"] = accent_menu.get()
            self.settings["sphere_size"] = int(sphere_slider.get())
            self._save_settings_to_file()
            self._log(f"Settings saved: {self.settings}")
            win.destroy()

        ctk.CTkButton(
            win, text="💾  SAVE SETTINGS",
            font=("Consolas", 12, "bold"),
            fg_color=CYAN, text_color="#000", hover_color=CYAN_DIM,
            height=36, corner_radius=6,
            command=save_and_close,
        ).pack(pady=12)

        ctk.CTkLabel(win, text="Settings are saved to config/ui_settings.json",
                      font=("Consolas", 9), text_color=GREY).pack()

    # ══════════════════════════════════════════════════════════
    # ── LOCK SCREEN OVERLAY ──
    # ══════════════════════════════════════════════════════════
    def _build_lock_screen(self):
        """Build the lock screen overlay that covers the entire dashboard."""
        self._lock_overlay = ctk.CTkFrame(self, fg_color="#000000", corner_radius=0)

        # Title
        ctk.CTkLabel(self._lock_overlay, text="🔒  JARVIS LOCKED",
                      font=("Consolas", 28, "bold"),
                      text_color=RED).pack(pady=(60, 5))
        ctk.CTkLabel(self._lock_overlay, text="Biometric Security Active",
                      font=("Consolas", 12),
                      text_color=GREY).pack(pady=(0, 20))

        # Camera preview for face unlock
        self._lock_camera_label = ctk.CTkLabel(
            self._lock_overlay, text="📷 Camera OFF",
            width=280, height=210, corner_radius=6,
            fg_color=BG_CARD, font=("Consolas", 11), text_color=GREY,
        )
        self._lock_camera_label.pack(pady=(0, 5))

        self._lock_face_status = ctk.CTkLabel(
            self._lock_overlay, text="Scanning for face...",
            font=("Consolas", 10), text_color=CYAN,
        )
        self._lock_face_status.pack(pady=(0, 10))

        # Keyboard PIN entry (hidden entry for keyboard input)
        pin_input_frame = ctk.CTkFrame(self._lock_overlay, fg_color="transparent")
        pin_input_frame.pack(pady=(0, 5))

        ctk.CTkLabel(pin_input_frame, text="Enter PIN:",
                      font=("Consolas", 11), text_color=WHITE).pack(side="left", padx=(0, 8))

        self._pin_keyboard_entry = ctk.CTkEntry(
            pin_input_frame, font=("Consolas", 16), width=160, height=36,
            fg_color=BG_CARD, border_color=CYAN, text_color=CYAN,
            show="●", justify="center",
        )
        self._pin_keyboard_entry.pack(side="left")
        self._pin_keyboard_entry.bind("<Return>", lambda e: self._attempt_pin_unlock())
        self._pin_keyboard_entry.bind("<KeyRelease>", self._on_pin_key)

        # PIN dot display (for numpad)
        self._pin_display = ctk.CTkLabel(
            self._lock_overlay, text="○ ○ ○ ○ ○ ○",
            font=("Consolas", 20, "bold"), text_color=CYAN,
        )
        self._pin_display.pack(pady=(5, 5))

        # Number pad with backspace
        numpad = ctk.CTkFrame(self._lock_overlay, fg_color="transparent")
        numpad.pack(pady=(0, 5))

        for row_nums in [(1,2,3), (4,5,6), (7,8,9), ("CLR",0,"⌫"), ("", "✓", "")]:
            row_frame = ctk.CTkFrame(numpad, fg_color="transparent")
            row_frame.pack()
            for num in row_nums:
                if num == "":
                    # Spacer
                    ctk.CTkFrame(row_frame, fg_color="transparent",
                                  width=60, height=40).pack(side="left", padx=3, pady=2)
                    continue
                btn_text = str(num)
                if num == "CLR":
                    fg = ORANGE
                elif num == "✓":
                    fg = GREEN
                    btn_text = "✓ UNLOCK"
                elif num == "⌫":
                    fg = RED
                else:
                    fg = DARK_GREY
                w = 60 if num != "✓" else 132
                btn = ctk.CTkButton(
                    row_frame, text=btn_text, width=w, height=40,
                    font=("Consolas", 14, "bold"), fg_color=fg,
                    hover_color=CYAN_DIM, text_color=WHITE, corner_radius=8,
                    command=lambda n=num: self._pin_button_press(n),
                )
                btn.pack(side="left", padx=3, pady=2)

        # Status messages
        self._lock_msg = ctk.CTkLabel(
            self._lock_overlay, text="",
            font=("Consolas", 11, "bold"), text_color=YELLOW,
        )
        self._lock_msg.pack(pady=(5, 0))

        self._lock_attempts = ctk.CTkLabel(
            self._lock_overlay, text="Type PIN or use numpad • Face unlock active",
            font=("Consolas", 9), text_color=GREY,
        )
        self._lock_attempts.pack()

        # Show lock screen
        self._show_lock_screen()

    def _pin_button_press(self, key):
        """Handle PIN pad button press."""
        if key == "CLR":
            self._pin_entered = ""
            self._pin_keyboard_entry.delete(0, "end")
        elif key == "⌫":
            # Backspace
            if self._pin_entered:
                self._pin_entered = self._pin_entered[:-1]
                self._pin_keyboard_entry.delete(0, "end")
                self._pin_keyboard_entry.insert(0, self._pin_entered)
        elif key == "✓":
            self._attempt_pin_unlock()
            return
        else:
            if len(self._pin_entered) < 6:
                self._pin_entered += str(key)
                self._pin_keyboard_entry.delete(0, "end")
                self._pin_keyboard_entry.insert(0, self._pin_entered)

        self._update_pin_dots()

        # Auto-submit when 6 digits entered
        if len(self._pin_entered) == 6:
            self.after(300, self._attempt_pin_unlock)

    def _on_pin_key(self, event):
        """Handle keyboard PIN entry — sync with numpad display."""
        text = self._pin_keyboard_entry.get()
        # Filter to digits only, max 6
        filtered = ''.join(c for c in text if c.isdigit())[:6]
        if filtered != text:
            self._pin_keyboard_entry.delete(0, "end")
            self._pin_keyboard_entry.insert(0, filtered)
        self._pin_entered = filtered
        self._update_pin_dots()

        # Auto-submit when 6 digits entered via keyboard
        if len(self._pin_entered) == 6:
            self.after(300, self._attempt_pin_unlock)

    def _update_pin_dots(self):
        """Update the dot display based on _pin_entered."""
        dots = ""
        for i in range(6):
            if i < len(self._pin_entered):
                dots += "● "
            else:
                dots += "○ "
        self._pin_display.configure(text=dots.strip())

    def _attempt_pin_unlock(self):
        """Try to unlock with entered PIN."""
        if not self._biometric:
            # First time / no security setup — unlock directly
            self._hide_lock_screen()
            return

        if not self._biometric.is_setup_complete:
            # No setup yet — show setup dialog after engine starts
            self._hide_lock_screen()
            return

        # Get PIN from keyboard entry (preferred) or numpad
        pin = self._pin_keyboard_entry.get().strip()
        if not pin:
            pin = self._pin_entered
        # Filter to digits only
        pin = ''.join(c for c in pin if c.isdigit())

        # Reset inputs
        self._pin_entered = ""
        self._pin_keyboard_entry.delete(0, "end")
        self._pin_display.configure(text="○ ○ ○ ○ ○ ○")

        if not pin:
            self._lock_msg.configure(text="PIN enter karo!", text_color=YELLOW)
            return

        if self._biometric.verify_pin(pin):
            self._biometric.wrong_pin_count = 0
            self._biometric.unlock()
            self._lock_msg.configure(text="✅ Welcome back, Boss!", text_color=GREEN)
            self.after(500, self._hide_lock_screen)
        else:
            self._biometric.wrong_pin_count += 1
            remaining = self._biometric.max_wrong_attempts - self._biometric.wrong_pin_count

            if self._biometric.wrong_pin_count >= self._biometric.max_wrong_attempts:
                # INTRUDER!
                self._lock_msg.configure(text="🚨 INTRUDER DETECTED! Photo captured!", text_color=RED)
                self._biometric.wrong_pin_count = 0
                # Capture intruder in background
                if self._jarvis_loop and not self._jarvis_loop.is_closed():
                    asyncio.run_coroutine_threadsafe(
                        self._biometric._capture_intruder(self),
                        self._jarvis_loop,
                    )
            else:
                self._lock_msg.configure(
                    text=f"❌ Wrong PIN! {remaining} attempts left.",
                    text_color=RED,
                )
                self._lock_attempts.configure(
                    text=f"⚠️ {self._biometric.wrong_pin_count}/3 wrong attempts",
                )

    def _attempt_face_unlock(self):
        """Try face unlock using camera feed — pass frame directly."""
        if not self._biometric or not self._biometric.is_setup_complete:
            return
        if not self._is_locked:
            return

        # Get a fresh frame — try lock camera first, then main camera
        frame = None
        if hasattr(self, '_lock_cam_cap') and self._lock_cam_cap and self._lock_cam_cap.isOpened():
            ret, f = self._lock_cam_cap.read()
            if ret and f is not None:
                frame = f
                self._latest_frame = f.copy()
        if frame is None and self._latest_frame is not None:
            frame = self._latest_frame.copy()

        if frame is None:
            self._lock_face_status.configure(
                text="📷 Camera frame not available", text_color=YELLOW)
            return

        if self._jarvis_loop and not self._jarvis_loop.is_closed():
            future = asyncio.run_coroutine_threadsafe(
                self._biometric.attempt_face_unlock(frame=frame, dashboard=self),
                self._jarvis_loop,
            )
            try:
                result = future.result(timeout=8)
                if result.get("success"):
                    self._lock_face_status.configure(
                        text=f"✅ {result.get('person', 'Owner')} recognized!",
                        text_color=GREEN,
                    )
                    self.after(500, self._hide_lock_screen)
                else:
                    self._lock_face_status.configure(
                        text=result.get("message", "Face not recognized."),
                        text_color=YELLOW,
                    )
            except TimeoutError:
                self._lock_face_status.configure(
                    text="⏳ Retrying face scan...", text_color=CYAN)
            except Exception as e:
                self._lock_face_status.configure(
                    text=f"⚠️ Scan error, retrying...", text_color=YELLOW)

    def _show_lock_screen(self):
        """Show the lock screen overlay."""
        self._is_locked = True
        if self._lock_overlay:
            self._lock_overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
            self._lock_overlay.lift()
            # Focus keyboard entry for typing
            self.after(100, lambda: self._pin_keyboard_entry.focus_set())
            # Start lock camera for face unlock
            self._start_lock_camera()

    def _hide_lock_screen(self):
        """Hide the lock screen and unlock."""
        self._is_locked = False
        if self._lock_overlay:
            self._lock_overlay.place_forget()
        self._stop_lock_camera()
        self._pin_entered = ""
        self._pin_keyboard_entry.delete(0, "end")
        self._pin_display.configure(text="○ ○ ○ ○ ○ ○")
        self._lock_msg.configure(text="")
        self._lock_attempts.configure(text="Type PIN or use numpad • Face unlock active")
        self._log("🔓 JARVIS unlocked")

    def _start_lock_camera(self):
        """Start camera on lock screen for face unlock."""
        # If main camera is already active, re-use it
        if self._camera_active and self._camera_cap and self._camera_cap.isOpened():
            self._lock_cam_running = True
            self._lock_cam_cap = None  # Use main camera via _latest_frame
            self._lock_face_timer = 0
            self._lock_camera_loop()
            return

        if not _CAMERA:
            return

        try:
            self._lock_cam_cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
            if not self._lock_cam_cap.isOpened():
                self._lock_cam_cap = cv2.VideoCapture(0)
            if self._lock_cam_cap.isOpened():
                self._lock_cam_running = True
                self._lock_face_timer = 0
                self._lock_camera_loop()
        except Exception as e:
            self._lock_face_status.configure(text=f"Camera error: {e}", text_color=RED)

    def _stop_lock_camera(self):
        """Stop lock screen camera."""
        self._lock_cam_running = False
        if hasattr(self, '_lock_cam_cap') and self._lock_cam_cap:
            try:
                self._lock_cam_cap.release()
            except Exception:
                pass
            self._lock_cam_cap = None

    def _lock_camera_loop(self):
        """Camera loop for lock screen face detection."""
        if not self._is_locked or not self._lock_cam_running:
            return

        try:
            frame = None

            # Try lock camera first, then main camera
            if hasattr(self, '_lock_cam_cap') and self._lock_cam_cap and self._lock_cam_cap.isOpened():
                ret, frame = self._lock_cam_cap.read()
                if ret and frame is not None:
                    self._latest_frame = frame.copy()
            elif self._latest_frame is not None:
                frame = self._latest_frame

            if frame is not None:
                # Convert for display — always update the preview
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                rgb = cv2.resize(rgb, (280, 210))
                img = Image.fromarray(rgb)
                photo = ctk.CTkImage(light_image=img, dark_image=img, size=(280, 210))
                self._lock_camera_label.configure(image=photo, text="")
                self._lock_camera_photo = photo

                # Try face unlock every ~1.5 seconds (45 frames at 30fps)
                if not hasattr(self, '_lock_face_timer'):
                    self._lock_face_timer = 0
                self._lock_face_timer += 1
                if self._lock_face_timer % 45 == 0:
                    self._lock_face_status.configure(
                        text="🔍 Scanning face...", text_color=CYAN,
                    )
                    self._attempt_face_unlock()
        except Exception:
            pass

        if self._is_locked:
            self.after(33, self._lock_camera_loop)  # ~30fps

    def _lock_jarvis(self):
        """Lock JARVIS from UI button."""
        if self._biometric and self._biometric.is_setup_complete:
            self._biometric.lock()
            self._show_lock_screen()
            self._log("🔒 JARVIS locked by user")
        else:
            self._log("⚠️ Security not set up. Say 'JARVIS, set up security' to enable.")

    # ══════════════════════════════════════════════════════════
    # ── SCREEN SHARE ──
    # ══════════════════════════════════════════════════════════
    def _toggle_screen_share(self):
        """Toggle live screen sharing ON/OFF."""
        self._screen_share_active = not self._screen_share_active

        if self._screen_share_active:
            self.screen_share_btn.configure(
                text="🖥️ Share ON", fg_color=GREEN,
                text_color="#000",
            )
            self._log("🖥️ Screen sharing ON — JARVIS can see your screen")

            # Start screen share if engine is running
            if self._jarvis and hasattr(self._jarvis, 'screen_share'):
                if self._jarvis_loop and not self._jarvis_loop.is_closed():
                    asyncio.run_coroutine_threadsafe(
                        self._jarvis.screen_share.start(),
                        self._jarvis_loop,
                    )
        else:
            self.screen_share_btn.configure(
                text="🖥️ Screen", fg_color=DARK_GREY,
                text_color=WHITE,
            )
            self._log("🖥️ Screen sharing OFF")

            if self._jarvis and hasattr(self._jarvis, 'screen_share'):
                if self._jarvis_loop and not self._jarvis_loop.is_closed():
                    asyncio.run_coroutine_threadsafe(
                        self._jarvis.screen_share.stop(),
                        self._jarvis_loop,
                    )

    # ══════════════════════════════════════════════════════════
    # ── SECURITY SETUP DIALOG ──
    # ══════════════════════════════════════════════════════════
    def _show_security_setup(self):
        """Show first-time security setup dialog."""
        win = ctk.CTkToplevel(self)
        win.title("JARVIS Security Setup")
        win.geometry("400x350")
        win.configure(fg_color=BG_PANEL)
        win.transient(self)
        win.grab_set()

        ctk.CTkLabel(win, text="🔐  SECURITY SETUP",
                      font=("Consolas", 18, "bold"),
                      text_color=CYAN).pack(pady=(20, 5))

        ctk.CTkLabel(win, text="Set your 6-digit PIN to lock JARVIS",
                      font=("Consolas", 11),
                      text_color=GREY).pack(pady=(0, 15))

        # PIN entry
        pin_frame = ctk.CTkFrame(win, fg_color="transparent")
        pin_frame.pack(pady=5)
        ctk.CTkLabel(pin_frame, text="PIN:", font=("Consolas", 11),
                      text_color=WHITE, width=50).pack(side="left")
        pin_entry = ctk.CTkEntry(pin_frame, font=("Consolas", 14),
                                   fg_color=BG_CARD, border_color=BORDER,
                                   width=150, show="●")
        pin_entry.pack(side="left", padx=5)

        # Confirm PIN
        confirm_frame = ctk.CTkFrame(win, fg_color="transparent")
        confirm_frame.pack(pady=5)
        ctk.CTkLabel(confirm_frame, text="Confirm:", font=("Consolas", 11),
                      text_color=WHITE, width=50).pack(side="left")
        confirm_entry = ctk.CTkEntry(confirm_frame, font=("Consolas", 14),
                                       fg_color=BG_CARD, border_color=BORDER,
                                       width=150, show="●")
        confirm_entry.pack(side="left", padx=5)

        # Owner name
        name_frame = ctk.CTkFrame(win, fg_color="transparent")
        name_frame.pack(pady=5)
        ctk.CTkLabel(name_frame, text="Name:", font=("Consolas", 11),
                      text_color=WHITE, width=50).pack(side="left")
        name_entry = ctk.CTkEntry(name_frame, font=("Consolas", 14),
                                    fg_color=BG_CARD, border_color=BORDER, width=150)
        name_entry.pack(side="left", padx=5)
        name_entry.insert(0, "Aditya Dugar")

        status_label = ctk.CTkLabel(win, text="", font=("Consolas", 10),
                                      text_color=RED)
        status_label.pack(pady=5)

        def do_setup():
            pin = pin_entry.get()
            confirm = confirm_entry.get()
            name = name_entry.get().strip()

            if len(pin) != 6 or not pin.isdigit():
                status_label.configure(text="PIN must be 6 digits!")
                return
            if pin != confirm:
                status_label.configure(text="PINs don't match!")
                return
            if not name:
                status_label.configure(text="Name required!")
                return

            # Setup security
            if self._biometric and self._jarvis_loop:
                asyncio.run_coroutine_threadsafe(
                    self._biometric.setup(pin, name, dashboard=self),
                    self._jarvis_loop,
                )
                status_label.configure(text="✅ Security setup complete!", text_color=GREEN)
                self._log(f"🔐 Security setup complete for {name}")
                self.after(1500, win.destroy)

        ctk.CTkButton(
            win, text="🔐  SET UP SECURITY",
            font=("Consolas", 13, "bold"),
            fg_color=CYAN, text_color="#000", hover_color=CYAN_DIM,
            height=40, corner_radius=6, command=do_setup,
        ).pack(pady=15)

        ctk.CTkLabel(win, text="📸 Make sure your face is visible to camera!",
                      font=("Consolas", 9), text_color=YELLOW).pack()

    # ══════════════════════════════════════════════════════════
    # ── AUTO-LOCK CHECK ──
    # ══════════════════════════════════════════════════════════
    def _auto_lock_check(self):
        """Periodic check: auto-lock if owner absent too long."""
        if self._biometric and self._biometric.is_setup_complete and not self._is_locked:
            if self._biometric.check_auto_lock():
                self._show_lock_screen()
                self._log("🔒 Auto-locked: owner absent")
        # Check every 10 minutes (auto-lock timeout is 1 hour)
        self.after(600000, self._auto_lock_check)

    def _dream_mode_check(self):
        """Periodic check: enter dream mode if idle at night."""
        if (self._jarvis and hasattr(self._jarvis, 'singularity')
                and self._jarvis.singularity):
            s = self._jarvis.singularity
            if s.should_enter_dream_mode() and not s._dream_active:
                self._log("💤 Dream mode activating (idle + nighttime)...")
                if self._jarvis_loop and not self._jarvis_loop.is_closed():
                    asyncio.run_coroutine_threadsafe(
                        s.enter_dream_mode(), self._jarvis_loop)
        # Check every 5 minutes
        self.after(300000, self._dream_mode_check)

    # ══════════════════════════════════════════════════════════
    # ── STATS ──
    # ══════════════════════════════════════════════════════════
    def _update_stats_loop(self):
        if _PSUTIL:
            try:
                cpu = psutil.cpu_percent(interval=0)
                ram = psutil.virtual_memory().percent
                disk = psutil.disk_usage("C:\\").percent
                health = max(0, 100 - int(max(cpu, ram) * 0.7))

                for name, val in [("Memory", ram), ("CPU", cpu),
                                   ("Disk", disk), ("System Health", health)]:
                    self.stat_bars[name]["bar"].set(val / 100)
                    self.stat_bars[name]["val"].configure(text=f"{val:.0f}%")
                    if name == "System Health":
                        c = GREEN if val > 60 else (YELLOW if val > 30 else RED)
                    else:
                        c = GREEN if val < 60 else (YELLOW if val < 85 else RED)
                    self.stat_bars[name]["bar"].configure(progress_color=c)
                    self.stat_bars[name]["val"].configure(text_color=c)
            except Exception:
                pass
        self.after(2000, self._update_stats_loop)

    # ══════════════════════════════════════════════════════════
    # ── ENGINE ──
    # ══════════════════════════════════════════════════════════
    def _ignition(self):
        self._log("🔑 Ignition sequence...")
        self.start_btn.configure(text="⏻  STARTING...", state="disabled", fg_color=YELLOW)
        self._jarvis_thread = threading.Thread(target=self._engine_thread, daemon=True)
        self._jarvis_thread.start()

    def _engine_thread(self):
        try:
            self._jarvis_loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self._jarvis_loop)
            self._jarvis_loop.run_until_complete(self._start_engine())
        except Exception as e:
            self._queue_event("error", f"Engine crashed: {e}")
        finally:
            if self._jarvis_loop and not self._jarvis_loop.is_closed():
                self._jarvis_loop.close()

    async def _start_engine(self):
        from main import JarvisAssistant

        self._queue_event("status", "Initializing Ollama...")
        jarvis = JarvisAssistant()

        jarvis.set_ui_callbacks(
            on_user=lambda t: self._queue_event("user", t),
            on_reply=lambda t: self._queue_event("reply", t),
            on_status=lambda t: self._queue_event("status", t),
            on_mic=lambda s: self._queue_event("mic", s),
        )

        try:
            await jarvis.initialize()
        except SystemExit:
            self._queue_event("error", "Ollama not available.")
            return
        except Exception as e:
            self._queue_event("error", f"Init failed: {e}")
            return

        self._jarvis = jarvis
        # Give JARVIS access to camera for vision queries
        jarvis._dashboard = self
        self._engine_ready = True

        # Connect biometric security
        from security.biometric import BiometricSecurity
        self._biometric = BiometricSecurity(
            face_memory=jarvis.face_memory,
            telegram_bot=jarvis.telegram_bot,
        )
        jarvis._biometric = self._biometric

        # Handle lock screen
        if self._biometric.is_setup_complete:
            # Security is set up — keep lock screen, let user authenticate
            self._queue_event("status", "locked")
        else:
            # No security yet — unlock and prompt setup later
            self._queue_event("status", "online")
            self._queue_event("setup_security", True)

        # Start auto-lock timer (checks every 10 min, locks after 1 hour idle)
        self.after(600000, self._auto_lock_check)

        # Connect Telegram bot to dashboard for remote camera/screenshot
        if jarvis.telegram_bot:
            jarvis.telegram_bot.set_jarvis(jarvis)
            jarvis.telegram_bot.set_dashboard(self)

        # Start dream mode checker (every 5 minutes)
        self.after(300000, self._dream_mode_check)

        # Phase 13: Start HUD Overlay with jarvis reference
        try:
            from ui.hud_overlay import HUDOverlay
            jarvis.hud = HUDOverlay(jarvis=jarvis)
            jarvis.hud.start()
        except Exception as e:
            print(f"HUD start skipped: {e}")

        await jarvis._startup_greeting()
        jarvis._running = True
        await jarvis._run_voice_mode()

    def _queue_event(self, et, data):
        self._event_queue.put((et, data))

    def _process_event_queue(self):
        while not self._event_queue.empty():
            try:
                et, data = self._event_queue.get_nowait()
                self._handle_event(et, data)
            except queue.Empty:
                break
        self.after(100, self._process_event_queue)

    def _handle_event(self, et, data):
        if et == "user":
            self._add_msg(f"🎤 You: {data}")
            # Pulse sphere when user speaks
            self.energy_sphere.set_listening(True)
            # Stop pulsing after 2 seconds
            self.after(2000, lambda: self.energy_sphere.set_listening(False))

        elif et == "reply":
            self._add_msg(f"🤖 JARVIS: {data}")
            self.energy_sphere.set_speaking(False)
            self.energy_sphere.set_listening(False)

        elif et == "mic":
            if self._mic_muted:
                return  # Don't update UI if muted
            if data == "listening":
                self.mic_label.configure(text="🎤 LISTENING...", text_color=GREEN)
                self.energy_sphere.set_speaking(False)
            elif data == "speaking":
                self.mic_label.configure(text="🔊 SPEAKING...", text_color=CYAN)
                self.energy_sphere.set_speaking(True)
                self.energy_sphere.set_listening(False)

        elif et == "status":
            if data == "online":
                self.sphere_status.configure(text="SYSTEM STATUS: ONLINE")
                self.mic_label.configure(text="🎤 LISTENING...", text_color=GREEN)
                self.start_btn.configure(
                    text="■  SHUTDOWN", fg_color=RED,
                    hover_color="#cc2244", state="normal",
                )
                # Hide lock screen if shown during first-time (no security)
                if self._is_locked and (not self._biometric or not self._biometric.is_setup_complete):
                    self._hide_lock_screen()
            elif data == "locked":
                self.sphere_status.configure(text="SYSTEM STATUS: 🔒 LOCKED")
                self.start_btn.configure(
                    text="■  SHUTDOWN", fg_color=RED,
                    hover_color="#cc2244", state="normal",
                )
                self._log("🔒 JARVIS is locked. Authenticate to unlock.")
            else:
                self._log(data)

        elif et == "setup_security":
            # First time — prompt security setup after a delay
            self.after(5000, self._show_security_setup)

        elif et == "error":
            self._log(f"❌ {data}")
            self.sphere_status.configure(text="SYSTEM STATUS: ERROR")
            self.start_btn.configure(
                text="▶  RETRY", fg_color=ORANGE,
                hover_color="#cc6600", state="normal",
            )

    # ══════════════════════════════════════════════════════════
    # ── COMMANDS ──
    # ══════════════════════════════════════════════════════════
    def _on_command_enter(self, event):
        self._send_command()

    def _send_command(self):
        text = self.command_input.get().strip()
        if not text:
            return
        self.command_input.delete(0, "end")
        self._add_msg(f"⌨️ You: {text}")

        if self._jarvis and self._engine_ready:
            threading.Thread(target=self._run_cmd, args=(text,), daemon=True).start()
        else:
            self._add_msg("🤖 JARVIS: Engine not ready yet, Boss!")

    def _run_cmd(self, text):
        try:
            future = asyncio.run_coroutine_threadsafe(
                self._jarvis.process_text_input(text), self._jarvis_loop,
            )
            future.result(timeout=120)
        except Exception as e:
            self._queue_event("error", f"Command error: {e}")

    def _add_msg(self, text):
        ts = datetime.now().strftime("%H:%M")
        self.history_text.insert("end", f"[{ts}] {text}\n")
        self.history_text.see("end")

    def _log(self, text):
        ts = datetime.now().strftime("%H:%M:%S")
        self.history_text.insert("end", f"[{ts}] ⚙ {text}\n")
        self.history_text.see("end")

    # ══════════════════════════════════════════════════════════
    # ── JARVIS CONTROL ──
    # ══════════════════════════════════════════════════════════
    def _toggle_jarvis(self):
        if self._engine_ready:
            self._stop_jarvis()
        else:
            self._ignition()

    def _stop_jarvis(self):
        self._log("Stopping JARVIS...")
        self._engine_ready = False
        if self._jarvis:
            self._jarvis._running = False
            try:
                future = asyncio.run_coroutine_threadsafe(
                    self._jarvis.shutdown(), self._jarvis_loop,
                )
                future.result(timeout=10)
            except Exception:
                pass
            self._jarvis = None

        self.start_btn.configure(text="▶  START", fg_color=GREEN,
                                  hover_color="#00cc70", state="normal")
        self.sphere_status.configure(text="SYSTEM STATUS: OFFLINE")
        self.mic_label.configure(text="🔇 OFFLINE", text_color=RED)
        self.energy_sphere.set_speaking(False)
        self._log("JARVIS shutdown complete")

    def _on_close(self):
        self.energy_sphere.stop()
        self._stop_camera()
        self._stop_lock_camera()
        if self._engine_ready and self._jarvis:
            self._jarvis._running = False
            try:
                future = asyncio.run_coroutine_threadsafe(
                    self._jarvis.shutdown(), self._jarvis_loop,
                )
                future.result(timeout=5)
            except Exception:
                pass
        self.destroy()

    # ══════════════════════════════════════════════════════════
    # ── PHASE 13: SYSTEM TRAY & CLOSE-TO-TRAY ──
    # ══════════════════════════════════════════════════════════
    def _minimize_to_tray(self):
        """Close button → hide window, keep running in background.
        Only closable via Task Manager."""
        self.withdraw()  # Hide window
        self._log("JARVIS minimized to tray — still running in background")

    def _show_from_tray(self):
        """Restore window from system tray."""
        self.after(0, self._restore_window)

    def _restore_window(self):
        self.deiconify()
        self.lift()
        self.focus_force()

    def _start_tray_icon(self):
        """Start system tray icon in background thread."""
        try:
            import pystray
            from PIL import Image as PILImage
        except ImportError:
            self._log("pystray not found — tray icon disabled. pip install pystray")
            return

        def _create_icon():
            try:
                # Create a simple JARVIS icon (cyan circle on dark bg)
                img = PILImage.new("RGB", (64, 64), "#0a0e14")
                # Draw a simple cyan circle
                for x in range(64):
                    for y in range(64):
                        dx, dy = x - 32, y - 32
                        dist = (dx*dx + dy*dy) ** 0.5
                        if 20 < dist < 28:
                            img.putpixel((x, y), (0, 229, 255))
                        elif dist <= 20:
                            img.putpixel((x, y), (0, 100, 120))

                menu = pystray.Menu(
                    pystray.MenuItem("Show JARVIS", lambda: self._show_from_tray()),
                    pystray.MenuItem("JARVIS is running...", lambda: None, enabled=False),
                )
                self._tray_icon = pystray.Icon("JARVIS", img, "JARVIS AI", menu)
                self._tray_icon.run()
            except Exception as e:
                pass  # Silently fail if tray not available

        t = threading.Thread(target=_create_icon, daemon=True)
        t.start()

    # ══════════════════════════════════════════════════════════
    # ── PHASE 13: APP USAGE TRACKING ──
    # ══════════════════════════════════════════════════════════
    def _start_app_tracking(self):
        """Track foreground app usage every 10 seconds."""
        if self._jarvis and hasattr(self._jarvis, 'productivity'):
            try:
                self._jarvis.productivity.track_active_app()
            except Exception:
                pass
        self.after(10000, self._start_app_tracking)


if __name__ == "__main__":
    app = JarvisDashboard()
    app.mainloop()
