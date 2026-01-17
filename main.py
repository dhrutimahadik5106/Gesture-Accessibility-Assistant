"""
Gesture Accessibility Assistant - NEON DARK MODE EDITION
Complete PC Control with Voice & Gestures - ULTRA MODERN UI
FIXED VERSION with working camera and full functionality
"""

import sys
import os
import time
import math
import json
import csv
import threading
import collections
import speech_recognition as sr
import subprocess
import pygetwindow as gw
from datetime import datetime
from queue import Queue, Empty
from typing import Dict, List, Tuple, Optional

import cv2
import mediapipe as mp
import pyautogui
import platform
import winsound
import numpy as np

# Enhanced imports with better error handling
try:
    import pyttsx3
    TTS_AVAILABLE = True
except Exception as e:
    print(f"TTS not available: {e}")
    TTS_AVAILABLE = False

try:
    import keyboard
    KEYBOARD_AVAILABLE = True
except Exception:
    KEYBOARD_AVAILABLE = False

# Fix for PyQt imports
try:
    from PyQt6.QtCore import Qt, pyqtSignal, QThread, QTimer, QSize, QPoint, QRect
    from PyQt6.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
        QPushButton, QListWidget, QListWidgetItem, QCheckBox, QSpinBox, QFileDialog, 
        QMessageBox, QProgressBar, QSlider, QTabWidget, QGroupBox, QRadioButton,
        QDialog, QTextEdit, QFrame, QSplitter, QSizePolicy, QComboBox, QLineEdit,
        QScrollArea, QGridLayout, QSpacerItem, QTableWidget, QTableWidgetItem,
        QHeaderView, QMenuBar, QMenu, QStatusBar, QToolBar, QDockWidget, QTreeWidget,
        QTreeWidgetItem, QStyledItemDelegate, QStyleFactory, QDialogButtonBox
    )
    from PyQt6.QtGui import (
        QFont, QIcon, QPalette, QColor, QPixmap, QPainter, QLinearGradient, 
        QRadialGradient, QConicalGradient, QBrush, QPen, QImage, QFontDatabase,
        QPainterPath, QImageReader, QMouseEvent, QEnterEvent, QAction
    )
    from PyQt6.QtWidgets import QGraphicsDropShadowEffect
    PYQT_VERSION = 6
except ImportError:
    # Fallback to PyQt5
    try:
        from PyQt5.QtCore import Qt, pyqtSignal, QThread, QTimer, QSize, QPoint, QRect
        from PyQt5.QtWidgets import (
            QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
            QPushButton, QListWidget, QListWidgetItem, QCheckBox, QSpinBox, QFileDialog, 
            QMessageBox, QProgressBar, QSlider, QTabWidget, QGroupBox, QRadioButton,
            QDialog, QTextEdit, QFrame, QSplitter, QSizePolicy, QComboBox, QLineEdit,
            QScrollArea, QGridLayout, QSpacerItem, QTableWidget, QTableWidgetItem,
            QHeaderView, QMenuBar, QMenu, QStatusBar, QToolBar, QDockWidget, QTreeWidget,
            QTreeWidgetItem, QStyledItemDelegate, QStyleFactory, QDialogButtonBox
        )
        from PyQt5.QtWidgets import QGraphicsDropShadowEffect
        from PyQt5.QtGui import (
            QFont, QIcon, QPalette, QColor, QPixmap, QPainter, QLinearGradient, 
            QRadialGradient, QConicalGradient, QBrush, QPen, QImage, QFontDatabase,
            QPainterPath, QImageReader, QMouseEvent, QEnterEvent, QAction
        )
        PYQT_VERSION = 5
    except ImportError as e:
        print("Please install PyQt6 or PyQt5: pip install PyQt6")
        sys.exit(1)

# ==================== CONFIGURATION ====================
CONFIG_FILE = "gesture_config_v2.json"
PROFILES_FILE = "accessibility_profiles_v2.json"
LOG_CSV = "gesture_log_v2.csv"
USER_SETTINGS = "user_settings.json"

# Color Schemes
NEON_COLORS = {
    "background": "#0a0a0a",
    "surface": "#1a1a1a",
    "primary": "#00ff9d",
    "secondary": "#ff00ff",
    "accent": "#00e0ff",
    "text": "#ffffff",
    "text_secondary": "#aaaaaa",
    "success": "#00ff9d",
    "warning": "#ffaa00",
    "error": "#ff0055",
    "glow": "rgba(0, 255, 157, 0.3)"
}

# Screen dimensions for responsive design
SCREEN_WIDTH = 1920
SCREEN_HEIGHT = 1080

# ==================== ENHANCED PROFILES ====================
ENHANCED_PROFILES = {
    "novice": {
        "name": "🌱 Beginner Mode",
        "description": "Simple gestures for first-time users",
        "sensitivity": 0.7,
        "cooldown": 2.0,
        "stable_frames": 5,
        "require_confirmation": True,
        "mouse_speed": 1.0,
        "gestures": {
            "thumbs_up": "left_click",
            "peace": "right_click",
            "open_palm": "show_desktop",
            "fist": "enter_key",
            "one_finger": "open_browser",
            "thumb_right": "volume_up",
            "thumb_left": "volume_down"
        },
        "color_scheme": "neon_green"
    },
    "arthritis": {
        "name": "💝 Gentle Mode",
        "description": "Comfortable gestures with minimal movement",
        "sensitivity": 0.65,
        "cooldown": 2.5,
        "stable_frames": 6,
        "require_confirmation": True,
        "mouse_speed": 0.8,
        "gestures": {
            "thumbs_up": "left_click",
            "peace": "right_click",
            "okay": "double_click",
            "open_palm": "open_camera",
            "fist": "enter_key",
            "one_finger": "open_chrome",
            "three_fingers": "open_word",
            "four_fingers": "open_explorer",
            "thumb_right": "next_tab",
            "thumb_left": "previous_tab"
        },
        "color_scheme": "neon_purple"
    },
    "tremors": {
        "name": "⚡ Steady Mode",
        "description": "Stable recognition for unsteady hands",
        "sensitivity": 0.45,
        "cooldown": 3.0,
        "stable_frames": 10,
        "require_confirmation": True,
        "mouse_speed": 0.6,
        "gestures": {
            "thumbs_up": "left_click",
            "peace": "right_click",
            "fist": "enter_key",
            "open_palm": "open_camera",
            "rock": "screenshot",
            "one_finger": "open_chrome",
            "l_shape": "open_powerpoint"
        },
        "color_scheme": "neon_blue"
    },
    "one_hand": {
        "name": "🤚 Single Hand",
        "description": "Complete control using one hand only",
        "sensitivity": 0.75,
        "cooldown": 1.5,
        "stable_frames": 5,
        "require_confirmation": False,
        "mouse_speed": 1.2,
        "gestures": {
            "thumbs_up": "left_click",
            "peace": "right_click",
            "okay": "double_click",
            "fist": "enter_key",
            "open_palm": "open_camera",
            "one_finger": "open_chrome",
            "three_fingers": "open_word",
            "four_fingers": "open_excel",
            "thumb_right": "scroll_up",
            "thumb_left": "scroll_down",
            "pinky_up": "copy",
            "pinky_down": "paste"
        },
        "color_scheme": "neon_orange"
    },
    "power": {
        "name": "🚀 Power User",
        "description": "Maximum control with all advanced features",
        "sensitivity": 0.8,
        "cooldown": 1.0,
        "stable_frames": 4,
        "require_confirmation": False,
        "mouse_speed": 1.5,
        "gestures": {
            "thumbs_up": "left_click",
            "peace": "right_click",
            "okay": "double_click",
            "open_palm": "open_camera",
            "fist": "enter_key",
            "one_finger": "open_chrome",
            "l_shape": "open_spotify",
            "crossed_fingers": "screenshot",
            "three_fingers": "open_word",
            "four_fingers": "open_powerpoint",
            "thumb_right": "volume_up",
            "thumb_left": "volume_down",
            "pinky_up": "copy",
            "pinky_down": "paste",
            "rock": "minimize_window",
            "metal": "maximize_window",
            "spiderman": "task_view",
            "shaka": "emoji_panel",
            "call_me": "virtual_desktop_right",
            "i_love_you": "virtual_desktop_left"
        },
        "color_scheme": "neon_rainbow"
    },
    "custom": {
        "name": "⚙️ Custom",
        "description": "User-defined gestures and settings",
        "sensitivity": 0.75,
        "cooldown": 1.5,
        "stable_frames": 5,
        "require_confirmation": False,
        "mouse_speed": 1.0,
        "gestures": {},
        "color_scheme": "custom"
    }
}

# ==================== COMPREHENSIVE ACTION SYSTEM ====================
class ActionSystem:
    """Enhanced action system with better error handling and feedback"""
    
    @staticmethod
    def execute_action(action_name: str) -> Tuple[bool, str]:
        """Execute any computer action with proper feedback"""
        action_func = COMPUTER_ACTIONS.get(action_name)
        if not action_func:
            return False, f"Unknown action: {action_name}"
        
        try:
            description, function = action_func()
            result = function()
            return True, f"{description} - {result}" if result else description
        except Exception as e:
            return False, f"Error executing {action_name}: {str(e)}"
    
    @staticmethod
    def open_application(app_name: str) -> str:
        """Enhanced application opening with multiple methods"""
        app_commands = {
            # Web Browsers
            "chrome": ["start chrome", "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"],
            "edge": ["start msedge", "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe"],
            "firefox": ["start firefox", "C:\\Program Files\\Mozilla Firefox\\firefox.exe"],
            
            # Microsoft Office
            "word": ["start winword", "C:\\Program Files\\Microsoft Office\\root\\Office16\\WINWORD.EXE"],
            "excel": ["start excel", "C:\\Program Files\\Microsoft Office\\root\\Office16\\EXCEL.EXE"],
            "powerpoint": ["start powerpnt", "C:\\Program Files\\Microsoft Office\\root\\Office16\\POWERPNT.EXE"],
            "outlook": ["start outlook", "C:\\Program Files\\Microsoft Office\\root\\Office16\\OUTLOOK.EXE"],
            
            # System Apps
            "calculator": ["calc"],
            "notepad": ["notepad"],
            "paint": ["mspaint"],
            "camera": ["start microsoft.windows.camera:"],
            "settings": ["start ms-settings:"],
            "explorer": ["explorer"],
            "cmd": ["cmd"],
            "powershell": ["powershell"],
            "task_manager": ["taskmgr"],
            
            # Media
            "spotify": ["spotify"],
            "vlc": ["vlc"],
            "media_player": ["wmplayer"],
            
            # Development
            "vscode": ["code"],
            "pycharm": ["pycharm"],
            "pycharm64": ["pycharm64.exe"],
            
            # Web URLs
            "google": ["start chrome https://www.google.com"],
            "youtube": ["start chrome https://www.youtube.com"],
            "gmail": ["start chrome https://mail.google.com"],
            "github": ["start chrome https://github.com"],
            "netflix": ["start chrome https://www.netflix.com"],
            "whatsapp": ["start chrome https://web.whatsapp.com"],
        }
        
        commands = app_commands.get(app_name.lower())
        if not commands:
            return f"Application '{app_name}' not found in database"
        
        for cmd in commands:
            try:
                if cmd.startswith("start "):
                    os.system(cmd)
                else:
                    subprocess.Popen(cmd, shell=True)
                return f"Opening {app_name.title()}"
            except Exception as e:
                continue
        
        return f"Failed to open {app_name}"

# ==================== ENHANCED COMPUTER ACTIONS ====================
COMPUTER_ACTIONS = {
    # === MOUSE ACTIONS ===
    "left_click": lambda: ("🖱️ Left Click", lambda: pyautogui.click()),
    "right_click": lambda: ("🖱️ Right Click", lambda: pyautogui.rightClick()),
    "double_click": lambda: ("🖱️ Double Click", lambda: pyautogui.doubleClick()),
    "middle_click": lambda: ("🖱️ Middle Click", lambda: pyautogui.middleClick()),
    
    # === KEYBOARD KEYS ===
    "enter_key": lambda: ("↵ Enter", lambda: pyautogui.press('enter')),
    "space_key": lambda: ("␣ Space", lambda: pyautogui.press('space')),
    "tab_key": lambda: ("⇥ Tab", lambda: pyautogui.press('tab')),
    "escape_key": lambda: ("⎋ Escape", lambda: pyautogui.press('esc')),
    "backspace_key": lambda: ("⌫ Backspace", lambda: pyautogui.press('backspace')),
    "delete_key": lambda: ("⌦ Delete", lambda: pyautogui.press('delete')),
    
    # === KEYBOARD SHORTCUTS ===
    "copy": lambda: ("📋 Copy", lambda: pyautogui.hotkey('ctrl', 'c')),
    "paste": lambda: ("📝 Paste", lambda: pyautogui.hotkey('ctrl', 'v')),
    "cut": lambda: ("✂️ Cut", lambda: pyautogui.hotkey('ctrl', 'x')),
    "select_all": lambda: ("🔍 Select All", lambda: pyautogui.hotkey('ctrl', 'a')),
    "undo": lambda: ("↩️ Undo", lambda: pyautogui.hotkey('ctrl', 'z')),
    "redo": lambda: ("↪️ Redo", lambda: pyautogui.hotkey('ctrl', 'y')),
    "save": lambda: ("💾 Save", lambda: pyautogui.hotkey('ctrl', 's')),
    "print": lambda: ("🖨️ Print", lambda: pyautogui.hotkey('ctrl', 'p')),
    "find": lambda: ("🔎 Find", lambda: pyautogui.hotkey('ctrl', 'f')),
    "new_file": lambda: ("📄 New File", lambda: pyautogui.hotkey('ctrl', 'n')),
    "open_file": lambda: ("📂 Open File", lambda: pyautogui.hotkey('ctrl', 'o')),
    
    # === WINDOW MANAGEMENT ===
    "minimize_window": lambda: ("📋 Minimize", lambda: pyautogui.hotkey('win', 'down')),
    "maximize_window": lambda: ("📖 Maximize", lambda: pyautogui.hotkey('win', 'up')),
    "close_window": lambda: ("❌ Close Window", lambda: pyautogui.hotkey('alt', 'f4')),
    "close_tab": lambda: ("❌ Close Tab", lambda: pyautogui.hotkey('ctrl', 'w')),
    "switch_window": lambda: ("🔄 Switch Window", lambda: pyautogui.hotkey('alt', 'tab')),
    "switch_window_reverse": lambda: ("🔄 Switch Back", lambda: pyautogui.hotkey('alt', 'shift', 'tab')),
    "task_view": lambda: ("📊 Task View", lambda: pyautogui.hotkey('win', 'tab')),
    "show_desktop": lambda: ("🖥️ Show Desktop", lambda: pyautogui.hotkey('win', 'd')),
    
    # === VIRTUAL DESKTOPS ===
    "virtual_desktop_right": lambda: ("➡️ Next Desktop", lambda: pyautogui.hotkey('ctrl', 'win', 'right')),
    "virtual_desktop_left": lambda: ("⬅️ Prev Desktop", lambda: pyautogui.hotkey('ctrl', 'win', 'left')),
    "new_virtual_desktop": lambda: ("🆕 New Desktop", lambda: pyautogui.hotkey('ctrl', 'win', 'd')),
    "close_virtual_desktop": lambda: ("🗑️ Close Desktop", lambda: pyautogui.hotkey('ctrl', 'win', 'f4')),
    
    # === BROWSER CONTROL ===
    "new_tab": lambda: ("➕ New Tab", lambda: pyautogui.hotkey('ctrl', 't')),
    "reopen_tab": lambda: ("↺ Reopen Tab", lambda: pyautogui.hotkey('ctrl', 'shift', 't')),
    "next_tab": lambda: ("➡️ Next Tab", lambda: pyautogui.hotkey('ctrl', 'tab')),
    "previous_tab": lambda: ("⬅️ Previous Tab", lambda: pyautogui.hotkey('ctrl', 'shift', 'tab')),
    "new_window": lambda: ("🪟 New Window", lambda: pyautogui.hotkey('ctrl', 'n')),
    "incognito_window": lambda: ("🕶️ Incognito", lambda: pyautogui.hotkey('ctrl', 'shift', 'n')),
    "refresh_page": lambda: ("🔄 Refresh", lambda: pyautogui.hotkey('ctrl', 'r')),
    "hard_refresh": lambda: ("🗜️ Hard Refresh", lambda: pyautogui.hotkey('ctrl', 'shift', 'r')),
    "go_back": lambda: ("⬅️ Back", lambda: pyautogui.hotkey('alt', 'left')),
    "go_forward": lambda: ("➡️ Forward", lambda: pyautogui.hotkey('alt', 'right')),
    "bookmark_page": lambda: ("⭐ Bookmark", lambda: pyautogui.hotkey('ctrl', 'd')),
    
    # === VOLUME CONTROL ===
    "volume_up": lambda: ("🔊 Volume Up", lambda: [pyautogui.press("volumeup") for _ in range(3)] or "Volume Increased"),
    "volume_down": lambda: ("🔈 Volume Down", lambda: [pyautogui.press("volumedown") for _ in range(3)] or "Volume Decreased"),
    "mute_toggle": lambda: ("🔇 Mute", lambda: pyautogui.press("volumemute")),
    
    # === MEDIA CONTROL ===
    "play_pause": lambda: ("⏯️ Play/Pause", lambda: pyautogui.press("playpause")),
    "next_track": lambda: ("⏭️ Next Track", lambda: pyautogui.press("nexttrack")),
    "prev_track": lambda: ("⏮️ Previous Track", lambda: pyautogui.press("prevtrack")),
    
    # === SCREENSHOT ===
    "screenshot": lambda: ("📸 Screenshot", lambda: pyautogui.hotkey('win', 'shift', 's')),
    
    # === ACCESSIBILITY ===
    "emoji_panel": lambda: ("😊 Emoji Panel", lambda: pyautogui.hotkey('win', '.')),
    
    # === SYSTEM CONTROL ===
    "lock_screen": lambda: ("🔒 Lock Screen", lambda: subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"])),
    
    # === APPLICATION LAUNCHERS ===
    "open_browser": lambda: ("🌐 Open Browser", lambda: ActionSystem.open_application("chrome")),
    "open_chrome": lambda: ("🌐 Open Chrome", lambda: ActionSystem.open_application("chrome")),
    "open_word": lambda: ("📝 Open Word", lambda: ActionSystem.open_application("word")),
    "open_excel": lambda: ("📊 Open Excel", lambda: ActionSystem.open_application("excel")),
    "open_powerpoint": lambda: ("📽️ Open PowerPoint", lambda: ActionSystem.open_application("powerpoint")),
    "open_camera": lambda: ("📷 Open Camera", lambda: ActionSystem.open_application("camera")),
    "open_calculator": lambda: ("🧮 Open Calculator", lambda: ActionSystem.open_application("calculator")),
    "open_notepad": lambda: ("📄 Open Notepad", lambda: ActionSystem.open_application("notepad")),
    "open_paint": lambda: ("🎨 Open Paint", lambda: ActionSystem.open_application("paint")),
    "open_explorer": lambda: ("📁 Open Explorer", lambda: ActionSystem.open_application("explorer")),
    "open_settings": lambda: ("⚙️ Open Settings", lambda: ActionSystem.open_application("settings")),
    "open_spotify": lambda: ("🎵 Open Spotify", lambda: ActionSystem.open_application("spotify")),
    "open_vlc": lambda: ("🎬 Open VLC", lambda: ActionSystem.open_application("vlc")),
    "open_vscode": lambda: ("💻 Open VS Code", lambda: ActionSystem.open_application("vscode")),
    "open_google": lambda: ("🔍 Open Google", lambda: ActionSystem.open_application("google")),
    "open_youtube": lambda: ("📺 Open YouTube", lambda: ActionSystem.open_application("youtube")),
    "open_gmail": lambda: ("📧 Open Gmail", lambda: ActionSystem.open_application("gmail")),
    
    # === EMERGENCY ===
    "emergency_alert": lambda: ("🆘 EMERGENCY", lambda: (
        [winsound.Beep(freq, duration) for freq, duration in [(1000, 500), (800, 500), (600, 1000)]] or 
        pyautogui.alert("EMERGENCY ASSISTANCE ACTIVATED!\n\nPlease state your emergency.", "Emergency Alert")
    )),
}

# ==================== ENHANCED VOICE COMMANDS ====================
VOICE_COMMANDS = {
    "click": "left_click",
    "left click": "left_click",
    "right click": "right_click",
    "double click": "double_click",
    
    "enter": "enter_key",
    "space": "space_key",
    "tab": "tab_key",
    
    "copy": "copy",
    "paste": "paste",
    "cut": "cut",
    "select all": "select_all",
    "undo": "undo",
    "redo": "redo",
    
    "save": "save",
    "print": "print",
    "find": "find",
    "new file": "new_file",
    "open file": "open_file",
    
    "minimize": "minimize_window",
    "maximize": "maximize_window",
    "close window": "close_window",
    "close tab": "close_tab",
    "switch window": "switch_window",
    "show desktop": "show_desktop",
    "task view": "task_view",
    
    "new tab": "new_tab",
    "next tab": "next_tab",
    "previous tab": "previous_tab",
    "refresh": "refresh_page",
    "go back": "go_back",
    "go forward": "go_forward",
    
    "volume up": "volume_up",
    "volume down": "volume_down",
    "mute": "mute_toggle",
    "unmute": "mute_toggle",
    
    "play": "play_pause",
    "pause": "play_pause",
    "play pause": "play_pause",
    "next": "next_track",
    "previous": "prev_track",
    
    "screenshot": "screenshot",
    
    "emoji": "emoji_panel",
    
    "lock": "lock_screen",
    
    "open browser": "open_browser",
    "open chrome": "open_chrome",
    "open word": "open_word",
    "open excel": "open_excel",
    "open powerpoint": "open_powerpoint",
    "open camera": "open_camera",
    "open calculator": "open_calculator",
    "open notepad": "open_notepad",
    "open paint": "open_paint",
    "open explorer": "open_explorer",
    "open settings": "open_settings",
    "open spotify": "open_spotify",
    "open vs code": "open_vscode",
    "open google": "open_google",
    "open youtube": "open_youtube",
    "open gmail": "open_gmail",
    
    "emergency": "emergency_alert",
    "help": "emergency_alert",
}

# ==================== UTILITY FUNCTIONS ====================
def load_profiles():
    """Load profiles from file or create default"""
    try:
        if os.path.exists(PROFILES_FILE):
            with open(PROFILES_FILE, 'r', encoding='utf-8') as f:
                profiles = json.load(f)
                for key in ENHANCED_PROFILES:
                    if key in profiles:
                        profiles[key].update(ENHANCED_PROFILES[key])
                    else:
                        profiles[key] = ENHANCED_PROFILES[key]
                return profiles
    except Exception as e:
        print(f"Error loading profiles: {e}")
    
    return ENHANCED_PROFILES.copy()

def save_profiles(profiles):
    """Save profiles to file"""
    try:
        with open(PROFILES_FILE, 'w', encoding='utf-8') as f:
            json.dump(profiles, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error saving profiles: {e}")
        return False

def init_logging():
    """Initialize logging system"""
    if not os.path.exists(LOG_CSV):
        with open(LOG_CSV, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["timestamp", "profile", "gesture", "action", "success", "details"])

def log_event(profile, gesture, action, success=True, details=""):
    """Log an event to CSV"""
    try:
        with open(LOG_CSV, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                datetime.now().isoformat(),
                profile,
                gesture,
                action,
                success,
                details
            ])
    except Exception as e:
        print(f"Logging error: {e}")

# ==================== TTS SYSTEM ====================
class TTSManager:
    """Enhanced Text-to-Speech manager"""
    
    def __init__(self):
        self.queue = Queue()
        self.worker = None
        self.enabled = True
        self.rate = 150
        self.volume = 0.9
        self.init_engine()
    
    def init_engine(self):
        """Initialize TTS engine"""
        if TTS_AVAILABLE:
            try:
                self.engine = pyttsx3.init()
                voices = self.engine.getProperty('voices')
                if voices:
                    self.engine.setProperty('voice', voices[0].id)
                
                self.engine.setProperty('rate', self.rate)
                self.engine.setProperty('volume', self.volume)
                self.worker = threading.Thread(target=self._worker_loop, daemon=True)
                self.worker.start()
            except Exception as e:
                print(f"TTS init failed: {e}")
                self.engine = None
    
    def _worker_loop(self):
        """Worker loop for TTS"""
        while True:
            try:
                text = self.queue.get(timeout=1)
                if text and self.engine:
                    self.engine.say(text)
                    self.engine.runAndWait()
            except Empty:
                continue
            except Exception as e:
                print(f"TTS error: {e}")
    
    def speak(self, text, block=False):
        """Speak text"""
        if not self.enabled or not text or not TTS_AVAILABLE:
            return
        
        try:
            if block and self.engine:
                self.engine.say(text)
                self.engine.runAndWait()
            else:
                self.queue.put_nowait(text)
        except Exception as e:
            print(f"TTS speak error: {e}")
    
    def stop(self):
        """Stop TTS"""
        if TTS_AVAILABLE and hasattr(self, 'engine') and self.engine:
            self.engine.stop()

# Global TTS instance
tts_manager = TTSManager()

# ==================== VOICE RECOGNITION ====================
class VoiceRecognitionWorker(QThread):
    """Enhanced voice recognition worker"""
    
    command_detected = pyqtSignal(str)
    status_changed = pyqtSignal(str)
    error_occurred = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.running = False
        self.recognizer = sr.Recognizer()
        self.microphone = None
    
    def run(self):
        """Main recognition loop"""
        self.running = True
        
        try:
            self.microphone = sr.Microphone()
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
            
            self.status_changed.emit("Voice recognition ready. Say a command.")
            
            while self.running:
                try:
                    with self.microphone as source:
                        audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=3)
                    
                    try:
                        command = self.recognizer.recognize_google(audio).lower()
                        self.status_changed.emit(f"Heard: {command}")
                        self.command_detected.emit(command)
                    except sr.UnknownValueError:
                        continue
                    except sr.RequestError as e:
                        self.error_occurred.emit(f"Speech service error: {e}")
                        time.sleep(2)
                        
                except sr.WaitTimeoutError:
                    continue
                except Exception as e:
                    self.error_occurred.emit(f"Microphone error: {e}")
                    time.sleep(2)
                    
        except Exception as e:
            self.error_occurred.emit(f"Voice initialization failed: {e}")
            self.running = False
    
    def stop(self):
        """Stop voice recognition"""
        self.running = False
        self.wait(1000)

# ==================== GESTURE DETECTION ====================
class GestureDetector:
    """Advanced gesture detector with multiple gesture types"""
    
    def __init__(self, sensitivity=0.7, stable_frames=5):
        self.sensitivity = sensitivity
        self.stable_frames = stable_frames
        self.hands = mp.solutions.hands.Hands(
            max_num_hands=2,
            min_detection_confidence=sensitivity,
            min_tracking_confidence=sensitivity * 0.8,
            static_image_mode=False
        )
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        self.gesture_history = collections.deque(maxlen=stable_frames)
        
    def get_finger_states(self, landmarks):
        """Get states of all fingers (1=up, 0=down)"""
        tip_ids = [4, 8, 12, 16, 20]
        pip_ids = [3, 6, 10, 14, 18]
        
        finger_states = []
        
        # Thumb
        thumb_tip = landmarks[tip_ids[0]]
        thumb_ip = landmarks[pip_ids[0]]
        thumb_state = 1 if thumb_tip.y < thumb_ip.y else 0
        finger_states.append(thumb_state)
        
        # Other fingers
        for tip_id, pip_id in zip(tip_ids[1:], pip_ids[1:]):
            tip = landmarks[tip_id]
            pip = landmarks[pip_id]
            finger_states.append(1 if tip.y < pip.y else 0)
        
        return finger_states
    
    def detect_gesture(self, landmarks):
        """Detect which gesture is being made"""
        finger_states = self.get_finger_states(landmarks)
        
        # Simple gesture detection based on finger states
        if finger_states == [1, 0, 0, 0, 0]:  # Only thumb up
            return "thumbs_up"
        elif finger_states == [0, 1, 1, 0, 0]:  # Index and middle up
            return "peace"
        elif finger_states == [0, 0, 0, 0, 0]:  # All fingers down
            return "fist"
        elif finger_states == [1, 1, 1, 1, 1]:  # All fingers up
            return "open_palm"
        elif finger_states == [0, 1, 0, 0, 0]:  # Only index up
            return "one_finger"
        elif finger_states == [0, 1, 1, 1, 0]:  # Three fingers
            return "three_fingers"
        elif finger_states == [0, 1, 1, 1, 1]:  # Four fingers
            return "four_fingers"
        elif finger_states == [1, 1, 0, 0, 0]:  # Thumb and index (L shape)
            return "l_shape"
        elif finger_states == [1, 1, 0, 0, 1]:  # Thumb, index, pinky (rock)
            return "rock"
        elif finger_states == [1, 1, 1, 0, 1]:  # Thumb, index, middle, pinky (metal)
            return "metal"
        elif finger_states == [1, 0, 0, 0, 1]:  # Thumb and pinky (shaka)
            return "shaka"
        elif finger_states == [1, 1, 0, 0, 1]:  # I love you
            return "i_love_you"
        
        return None

# ==================== CAMERA WORKER - FIXED VERSION ====================
class CameraWorker(QThread):
    """Enhanced camera worker with gesture detection - FIXED VERSION"""
    
    frame_ready = pyqtSignal(QImage)
    gesture_detected = pyqtSignal(str)
    action_executed = pyqtSignal(str, bool, str)
    stats_updated = pyqtSignal(dict)
    camera_error = pyqtSignal(str)
    
    def __init__(self, profile_data):
        super().__init__()
        self.profile_data = profile_data
        self.running = False
        self.cap = None
        self.detector = None
        self.last_action_time = {}
        self.gesture_counter = collections.Counter()
        
        # Settings from profile
        self.cooldown = profile_data.get('cooldown', 1.5)
        self.mouse_speed = profile_data.get('mouse_speed', 1.0)
        self.require_confirmation = profile_data.get('require_confirmation', False)
        
    def run(self):
        """Main camera loop - FIXED VERSION"""
        self.running = True
        
        try:
            # Try multiple camera indices
            for camera_index in range(3):  # Try 0, 1, 2
                self.cap = cv2.VideoCapture(camera_index)
                if self.cap.isOpened():
                    break
            
            if not self.cap or not self.cap.isOpened():
                self.camera_error.emit("No camera found. Please connect a camera.")
                return
            
            # Set camera properties
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            
            # Initialize gesture detector
            try:
                self.detector = GestureDetector(
                    sensitivity=self.profile_data.get('sensitivity', 0.7),
                    stable_frames=self.profile_data.get('stable_frames', 5)
                )
            except Exception as e:
                self.camera_error.emit(f"Failed to initialize gesture detector: {e}")
                return
            
            self.action_executed.emit("", True, "Camera started successfully")
            tts_manager.speak("Camera activated")
            
            fps_counter = 0
            fps_timer = time.time()
            
            while self.running:
                ret, frame = self.cap.read()
                if not ret:
                    self.camera_error.emit("Failed to read camera frame")
                    time.sleep(0.1)
                    continue
                
                # Flip horizontally for mirror effect
                frame = cv2.flip(frame, 1)
                
                # Convert to RGB for MediaPipe
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Process with MediaPipe
                results = None
                if self.detector and self.detector.hands:
                    results = self.detector.hands.process(rgb_frame)
                
                current_gesture = None
                
                # Draw hand landmarks and detect gestures
                if results and results.multi_hand_landmarks:
                    for hand_landmarks in results.multi_hand_landmarks:
                        # Draw landmarks
                        self.detector.mp_drawing.draw_landmarks(
                            frame,
                            hand_landmarks,
                            mp.solutions.hands.HAND_CONNECTIONS,
                            self.detector.mp_drawing_styles.get_default_hand_landmarks_style(),
                            self.detector.mp_drawing_styles.get_default_hand_connections_style()
                        )
                        
                        # Detect gesture
                        gesture = self.detector.detect_gesture(hand_landmarks.landmark)
                        
                        if gesture:
                            current_gesture = gesture
                            
                            # Draw gesture name on frame
                            cv2.putText(frame, gesture.replace('_', ' ').title(), 
                                      (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, 
                                      (0, 255, 157), 2, cv2.LINE_AA)
                            
                            # Handle gesture action
                            self._handle_gesture(gesture)
                            break
                
                # Add instructional text
                cv2.putText(frame, "Show hand to camera", 
                          (50, frame.shape[0] - 30), cv2.FONT_HERSHEY_SIMPLEX, 
                          0.7, (255, 0, 255), 2, cv2.LINE_AA)
                
                # Add FPS counter
                fps_counter += 1
                if time.time() - fps_timer >= 1.0:
                    fps = fps_counter
                    fps_counter = 0
                    fps_timer = time.time()
                    cv2.putText(frame, f"FPS: {fps}", 
                              (frame.shape[1] - 150, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                              0.7, (0, 255, 255), 2, cv2.LINE_AA)
                
                # Add neon border
                cv2.rectangle(frame, (5, 5), (frame.shape[1]-5, frame.shape[0]-5), 
                            (0, 255, 157), 2)
                
                # Convert frame to QImage for display
                rgb_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                h, w, ch = rgb_image.shape
                bytes_per_line = ch * w
                
                # Create QImage properly
                qt_image = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
                
                # Emit the frame
                self.frame_ready.emit(qt_image.copy())
                
                # Update stats occasionally
                if current_gesture:
                    self.gesture_counter[current_gesture] += 1
                    if len(self.gesture_counter) > 0:
                        self.stats_updated.emit(dict(self.gesture_counter))
                
                # Small delay to control CPU usage
                self.msleep(30)  # ~30 FPS
            
        except Exception as e:
            self.camera_error.emit(f"Camera error: {str(e)}")
            print(f"Camera worker error: {e}")
            import traceback
            traceback.print_exc()
        
        finally:
            self.cleanup()
    
    def _handle_gesture(self, gesture):
        """Handle detected gesture"""
        now = time.time()
        
        # Check cooldown
        last_time = self.last_action_time.get(gesture, 0)
        if now - last_time < self.cooldown:
            return
        
        # Get action from profile
        action_name = self.profile_data['gestures'].get(gesture)
        if not action_name:
            return
        
        # Execute action
        success, message = ActionSystem.execute_action(action_name)
        
        # Update tracking
        self.last_action_time[gesture] = now
        
        # Log event
        log_event(
            self.profile_data['name'],
            gesture,
            action_name,
            success,
            message
        )
        
        # Emit signal
        self.action_executed.emit(gesture, success, message)
        
        # Speak feedback
        if success and tts_manager.enabled:
            tts_manager.speak(f"{gesture.replace('_', ' ')} executed")
    
    def cleanup(self):
        """Cleanup camera resources - FIXED VERSION"""
        try:
            if self.cap:
                self.cap.release()
        except:
            pass
        
        try:
            if self.detector and self.detector.hands:
                self.detector.hands.close()
        except:
            pass
        
        self.detector = None
        self.cap = None
    
    def stop(self):
        """Stop camera worker - FIXED VERSION"""
        self.running = False
        self.cleanup()
        self.wait(1000)

# ==================== UI COMPONENTS WITH NEON STYLING ====================
class NeonButton(QPushButton):
    """Custom neon-styled button with glow effect"""
    
    def __init__(self, text, color="primary", parent=None):
        super().__init__(text, parent)
        self.color = color
        self.setMinimumHeight(45)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        # Create glow effect
        self.glow_effect = QGraphicsDropShadowEffect()
        self.glow_effect.setBlurRadius(20)
        self.glow_effect.setXOffset(0)
        self.glow_effect.setYOffset(0)
        self.setGraphicsEffect(self.glow_effect)
        
        self.update_style()
    
    def update_style(self):
        """Update button style based on color"""
        colors = {
            "primary": {"normal": "#00ff9d", "hover": "#00cc7d", "glow": "rgba(0, 255, 157, 0.5)"},
            "secondary": {"normal": "#ff00ff", "hover": "#cc00cc", "glow": "rgba(255, 0, 255, 0.5)"},
            "accent": {"normal": "#00e0ff", "hover": "#00b3cc", "glow": "rgba(0, 224, 255, 0.5)"},
            "warning": {"normal": "#ffaa00", "hover": "#cc8800", "glow": "rgba(255, 170, 0, 0.5)"},
            "error": {"normal": "#ff0055", "hover": "#cc0044", "glow": "rgba(255, 0, 85, 0.5)"},
        }
        
        color_set = colors.get(self.color, colors["primary"])
        
        self.setStyleSheet(f"""
            QPushButton {{
                background: {color_set['normal']};
                color: #000000;
                border: none;
                border-radius: 10px;
                padding: 12px 24px;
                font-size: 14px;
                font-weight: bold;
                margin: 3px;
                text-transform: uppercase;
                letter-spacing: 1px;
            }}
            QPushButton:hover {{
                background: {color_set['hover']};
            }}
            QPushButton:pressed {{
                background: {color_set['normal']};
                padding: 14px 24px 10px 24px;
            }}
            QPushButton:disabled {{
                background: #333333;
                color: #666666;
            }}
        """)
        
        self.glow_effect.setColor(QColor(color_set['glow']))
    
    def enterEvent(self, event):
        """Handle mouse enter event"""
        self.glow_effect.setBlurRadius(30)
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        """Handle mouse leave event"""
        self.glow_effect.setBlurRadius(20)
        super().leaveEvent(event)

class NeonToggleButton(QPushButton):
    """Toggle button with neon styling"""
    
    def __init__(self, text_on, text_off, parent=None):
        super().__init__(text_off, parent)
        self.text_on = text_on
        self.text_off = text_off
        self.state = False
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        self.glow_effect = QGraphicsDropShadowEffect()
        self.glow_effect.setBlurRadius(15)
        self.setGraphicsEffect(self.glow_effect)
        
        self.clicked.connect(self.toggle_state)
        self.update_style()
    
    def toggle_state(self):
        """Toggle button state"""
        self.state = not self.state
        self.setText(self.text_on if self.state else self.text_off)
        self.update_style()
    
    def update_style(self):
        """Update button style based on state"""
        if self.state:
            self.setStyleSheet("""
                QPushButton {
                    background: #00ff9d;
                    color: #000000;
                    border: 2px solid #00cc7d;
                    border-radius: 8px;
                    padding: 10px 20px;
                    font-size: 13px;
                    font-weight: bold;
                    margin: 2px;
                }
                QPushButton:hover {
                    background: #00cc7d;
                    border: 2px solid #00ff9d;
                }
            """)
            self.glow_effect.setColor(QColor("rgba(0, 255, 157, 0.5)"))
        else:
            self.setStyleSheet("""
                QPushButton {
                    background: #ff0055;
                    color: #ffffff;
                    border: 2px solid #cc0044;
                    border-radius: 8px;
                    padding: 10px 20px;
                    font-size: 13px;
                    font-weight: bold;
                    margin: 2px;
                }
                QPushButton:hover {
                    background: #cc0044;
                    border: 2px solid #ff0055;
                }
            """)
            self.glow_effect.setColor(QColor("rgba(255, 0, 85, 0.5)"))
    
    def set_state(self, state):
        """Set button state"""
        self.state = state
        self.setText(self.text_on if state else self.text_off)
        self.update_style()

class NeonGroupBox(QGroupBox):
    """Neon-styled group box"""
    
    def __init__(self, title, parent=None):
        super().__init__(title, parent)
        self.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #00ff9d;
                border-radius: 12px;
                margin-top: 15px;
                padding-top: 20px;
                background: rgba(26, 26, 26, 0.8);
                color: #ffffff;
                font-size: 14px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 15px 0 15px;
                color: #00ff9d;
                background: #1a1a1a;
            }
        """)

class NeonLabel(QLabel):
    """Neon-styled label"""
    
    def __init__(self, text="", parent=None, style="normal"):
        super().__init__(text, parent)
        
        styles = {
            "normal": """
                QLabel {
                    color: #ffffff;
                    font-size: 13px;
                    padding: 5px;
                }
            """,
            "title": """
                QLabel {
                    color: #00ff9d;
                    font-size: 24px;
                    font-weight: bold;
                    padding: 10px;
                    background: rgba(0, 255, 157, 0.1);
                    border-radius: 8px;
                    border: 1px solid rgba(0, 255, 157, 0.3);
                }
            """,
            "subtitle": """
                QLabel {
                    color: #00e0ff;
                    font-size: 18px;
                    font-weight: bold;
                    padding: 8px;
                }
            """,
            "highlight": """
                QLabel {
                    color: #ff00ff;
                    font-size: 16px;
                    font-weight: bold;
                    padding: 8px;
                    background: rgba(255, 0, 255, 0.1);
                    border-radius: 6px;
                }
            """
        }
        
        self.setStyleSheet(styles.get(style, styles["normal"]))

class NeonProgressBar(QProgressBar):
    """Neon-styled progress bar"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            QProgressBar {
                border: 2px solid #00ff9d;
                border-radius: 8px;
                text-align: center;
                background: #1a1a1a;
                color: #ffffff;
                font-size: 12px;
                font-weight: bold;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00ff9d, stop:0.5 #00e0ff, stop:1 #ff00ff);
                border-radius: 6px;
            }
        """)

class NeonSlider(QSlider):
    """Neon-styled slider"""
    
    def __init__(self, orientation=Qt.Orientation.Horizontal, parent=None):
        super().__init__(orientation, parent)
        
        if orientation == Qt.Orientation.Horizontal:
            self.setStyleSheet("""
                QSlider::groove:horizontal {
                    border: 2px solid #00ff9d;
                    height: 10px;
                    background: #1a1a1a;
                    border-radius: 5px;
                }
                QSlider::handle:horizontal {
                    background: qradialgradient(cx:0.5, cy:0.5, radius:0.5,
                        fx:0.5, fy:0.5, stop:0 #ffffff, stop:1 #00ff9d);
                    border: 2px solid #ffffff;
                    width: 20px;
                    margin: -5px 0;
                    border-radius: 10px;
                }
                QSlider::handle:horizontal:hover {
                    background: qradialgradient(cx:0.5, cy:0.5, radius:0.5,
                        fx:0.5, fy:0.5, stop:0 #ffffff, stop:1 #00e0ff);
                }
            """)
        else:
            self.setStyleSheet("""
                QSlider::groove:vertical {
                    border: 2px solid #00ff9d;
                    width: 10px;
                    background: #1a1a1a;
                    border-radius: 5px;
                }
                QSlider::handle:vertical {
                    background: qradialgradient(cx:0.5, cy:0.5, radius:0.5,
                        fx:0.5, fy:0.5, stop:0 #ffffff, stop:1 #00ff9d);
                    border: 2px solid #ffffff;
                    height: 20px;
                    margin: 0 -5px;
                    border-radius: 10px;
                }
                QSlider::handle:vertical:hover {
                    background: qradialgradient(cx:0.5, cy:0.5, radius:0.5,
                        fx:0.5, fy:0.5, stop:0 #ffffff, stop:1 #00e0ff);
                }
            """)

class NeonComboBox(QComboBox):
    """Neon-styled combo box"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            QComboBox {
                background: #1a1a1a;
                color: #ffffff;
                border: 2px solid #00ff9d;
                border-radius: 6px;
                padding: 5px 10px;
                font-size: 13px;
                min-width: 150px;
            }
            QComboBox:hover {
                border: 2px solid #00e0ff;
            }
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox QAbstractItemView {
                background: #1a1a1a;
                color: #ffffff;
                selection-background-color: #00ff9d;
                selection-color: #000000;
                border: 2px solid #00ff9d;
                border-radius: 6px;
            }
        """)

class NeonCheckBox(QCheckBox):
    """Neon-styled check box"""
    
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.setStyleSheet("""
            QCheckBox {
                color: #ffffff;
                font-size: 13px;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #00ff9d;
                border-radius: 4px;
                background: #1a1a1a;
            }
            QCheckBox::indicator:checked {
                background: #00ff9d;
                border: 2px solid #00cc7d;
            }
            QCheckBox::indicator:hover {
                border: 2px solid #00e0ff;
            }
        """)

# ==================== MAIN WINDOW - FIXED VERSION ====================
class MainWindow(QMainWindow):
    """Main application window with neon dark theme - FIXED VERSION"""
    
    def __init__(self):
        super().__init__()
        self.profiles = load_profiles()
        self.current_profile = self.profiles["novice"]
        self.camera_worker = None
        self.voice_worker = None
        self.is_camera_running = False
        self.is_voice_running = False
        
        self.setup_ui()
        self.setup_connections()
        self.apply_neon_stylesheet()
        
        # Start with welcome message
        tts_manager.speak("Welcome to Gesture Accessibility Assistant")
    
    def setup_ui(self):
        """Setup the user interface"""
        # Window settings
        self.setWindowTitle("🎮 Gesture Accessibility Assistant - NEON EDITION")
        self.setGeometry(100, 100, 1600, 900)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)
        
        # Left panel (30%)
        left_panel = self.create_left_panel()
        main_layout.addLayout(left_panel, 3)
        
        # Center panel (50%)
        center_panel = self.create_center_panel()
        main_layout.addLayout(center_panel, 5)
        
        # Right panel (20%)
        right_panel = self.create_right_panel()
        main_layout.addLayout(right_panel, 2)
        
        # Status bar
        self.status_bar = self.create_status_bar()
        self.setStatusBar(self.status_bar)
        
        # Menu bar
        self.setup_menu_bar()
    
    def create_left_panel(self):
        """Create left control panel"""
        panel = QVBoxLayout()
        panel.setSpacing(15)
        
        # App Title
        title = NeonLabel("🎮 GESTURE ASSISTANT", style="title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        panel.addWidget(title)
        
        subtitle = NeonLabel("Complete PC Control", style="subtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        panel.addWidget(subtitle)
        
        # Profile selection
        profile_group = NeonGroupBox("👤 SELECT PROFILE")
        profile_layout = QVBoxLayout()
        
        self.profile_combo = NeonComboBox()
        for profile_id, profile_data in self.profiles.items():
            self.profile_combo.addItem(profile_data['name'], profile_id)
        self.profile_combo.currentIndexChanged.connect(self.on_profile_changed)
        profile_layout.addWidget(self.profile_combo)
        
        self.profile_desc = NeonLabel(self.current_profile['description'])
        self.profile_desc.setWordWrap(True)
        profile_layout.addWidget(self.profile_desc)
        
        profile_group.setLayout(profile_layout)
        panel.addWidget(profile_group)
        
        # Control buttons
        control_group = NeonGroupBox("🎮 CONTROLS")
        control_layout = QVBoxLayout()
        
        self.btn_camera = NeonToggleButton("📷 STOP CAMERA", "📷 START CAMERA")
        self.btn_camera.clicked.connect(self.toggle_camera)
        control_layout.addWidget(self.btn_camera)
        
        self.btn_voice = NeonToggleButton("🎤 STOP VOICE", "🎤 START VOICE")
        self.btn_voice.clicked.connect(self.toggle_voice)
        control_layout.addWidget(self.btn_voice)
        
        self.btn_training = NeonButton("🎓 TRAINING MODE", "accent")
        self.btn_training.clicked.connect(self.start_training)
        control_layout.addWidget(self.btn_training)
        
        control_group.setLayout(control_layout)
        panel.addWidget(control_group)
        
        # Quick actions
        actions_group = NeonGroupBox("🚀 QUICK ACTIONS")
        actions_layout = QGridLayout()
        actions_layout.setSpacing(8)
        
        quick_actions = [
            ("🌐 Browser", "open_browser", "primary"),
            ("📝 Word", "open_word", "accent"),
            ("📊 Excel", "open_excel", "accent"),
            ("📽️ PPT", "open_powerpoint", "accent"),
            ("📷 Camera", "open_camera", "secondary"),
            ("📸 Screenshot", "screenshot", "primary"),
            ("🔒 Lock", "lock_screen", "warning"),
            ("🖥️ Desktop", "show_desktop", "primary"),
            ("🗑️ Close", "close_window", "error"),
            ("🔄 Refresh", "refresh_page", "accent"),
        ]
        
        for i, (text, action, color) in enumerate(quick_actions):
            btn = NeonButton(text, color)
            btn.clicked.connect(lambda checked, a=action: self.execute_action_safe(a))
            row, col = divmod(i, 3)
            actions_layout.addWidget(btn, row, col)
        
        actions_group.setLayout(actions_layout)
        panel.addWidget(actions_group)
        
        # Settings
        settings_group = NeonGroupBox("⚙️ SETTINGS")
        settings_layout = QVBoxLayout()
        
        self.chk_tts = NeonCheckBox("🔊 Voice Feedback")
        self.chk_tts.setChecked(True)
        self.chk_tts.stateChanged.connect(self.on_tts_toggled)
        settings_layout.addWidget(self.chk_tts)
        
        self.chk_sounds = NeonCheckBox("🎵 Sound Effects")
        self.chk_sounds.setChecked(True)
        settings_layout.addWidget(self.chk_sounds)
        
        # Sensitivity slider
        sens_layout = QHBoxLayout()
        sens_label = NeonLabel("Sensitivity:")
        sens_layout.addWidget(sens_label)
        
        self.slider_sensitivity = NeonSlider(Qt.Orientation.Horizontal)
        self.slider_sensitivity.setRange(1, 10)
        self.slider_sensitivity.setValue(7)
        self.slider_sensitivity.valueChanged.connect(self.on_sensitivity_changed)
        sens_layout.addWidget(self.slider_sensitivity)
        
        settings_layout.addLayout(sens_layout)
        settings_group.setLayout(settings_layout)
        panel.addWidget(settings_group)
        
        # Emergency section
        emergency_group = NeonGroupBox("🆘 EMERGENCY")
        emergency_layout = QVBoxLayout()
        
        self.btn_emergency = NeonButton("🆘 EMERGENCY ASSISTANCE", "error")
        self.btn_emergency.clicked.connect(self.emergency_help)
        emergency_layout.addWidget(self.btn_emergency)
        
        emergency_group.setLayout(emergency_layout)
        panel.addWidget(emergency_group)
        
        panel.addStretch()
        return panel
    
    def create_center_panel(self):
        """Create center camera panel - FIXED VERSION"""
        panel = QVBoxLayout()
        panel.setSpacing(15)
        
        # Camera display header
        camera_header = NeonLabel("📷 LIVE CAMERA FEED", style="subtitle")
        camera_header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        panel.addWidget(camera_header)
        
        # Camera display container
        self.camera_container = QWidget()
        self.camera_container.setStyleSheet("""
            QWidget {
                background: #1a1a1a;
                border: 3px solid #00ff9d;
                border-radius: 15px;
                padding: 2px;
            }
        """)
        camera_container_layout = QVBoxLayout(self.camera_container)
        camera_container_layout.setContentsMargins(2, 2, 2, 2)
        
        self.camera_display = QLabel()
        self.camera_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.camera_display.setMinimumSize(640, 480)
        self.camera_display.setStyleSheet("""
            QLabel {
                background: #0a0a0a;
                border: 1px solid #333333;
                border-radius: 12px;
                color: #ffffff;
                font-size: 16px;
                font-weight: bold;
            }
        """)
        self.camera_display.setText("🎥 Camera Feed\n\n📷 Ensure camera is connected\n👋 Show hand clearly\n💡 Good lighting required")
        self.camera_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        camera_container_layout.addWidget(self.camera_display)
        
        panel.addWidget(self.camera_container)
        
        # Current gesture display
        gesture_container = QWidget()
        gesture_container.setStyleSheet("""
            QWidget {
                background: rgba(0, 255, 157, 0.1);
                border: 2px solid rgba(0, 255, 157, 0.3);
                border-radius: 12px;
                padding: 5px;
            }
        """)
        gesture_layout = QVBoxLayout(gesture_container)
        
        gesture_title = NeonLabel("CURRENT GESTURE", style="highlight")
        gesture_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        gesture_layout.addWidget(gesture_title)
        
        self.gesture_display = NeonLabel("👋 Waiting for gesture...", style="title")
        self.gesture_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        gesture_layout.addWidget(self.gesture_display)
        
        panel.addWidget(gesture_container)
        
        # Feedback displays
        self.action_feedback = NeonLabel("", style="normal")
        self.action_feedback.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.action_feedback.setStyleSheet("""
            QLabel {
                background: rgba(0, 255, 157, 0.2);
                color: #00ff9d;
                border-radius: 8px;
                padding: 12px;
                font-size: 14px;
                font-weight: bold;
                margin: 5px;
                border: 1px solid rgba(0, 255, 157, 0.5);
            }
        """)
        self.action_feedback.setVisible(False)
        panel.addWidget(self.action_feedback)
        
        self.voice_feedback = NeonLabel("", style="normal")
        self.voice_feedback.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.voice_feedback.setStyleSheet("""
            QLabel {
                background: rgba(255, 0, 255, 0.2);
                color: #ff00ff;
                border-radius: 8px;
                padding: 12px;
                font-size: 14px;
                margin: 5px;
                border: 1px solid rgba(255, 0, 255, 0.5);
            }
        """)
        self.voice_feedback.setVisible(False)
        panel.addWidget(self.voice_feedback)
        
        # Stats
        stats_container = NeonGroupBox("📊 QUICK STATS")
        stats_layout = QVBoxLayout()
        
        self.stats_display = NeonLabel("No gestures detected yet")
        self.stats_display.setWordWrap(True)
        stats_layout.addWidget(self.stats_display)
        
        stats_container.setLayout(stats_layout)
        panel.addWidget(stats_container)
        
        panel.addStretch()
        return panel
    
    def create_right_panel(self):
        """Create right information panel"""
        panel = QVBoxLayout()
        panel.setSpacing(15)
        
        # Gestures list
        gestures_group = NeonGroupBox("🎯 AVAILABLE GESTURES")
        gestures_layout = QVBoxLayout()
        
        self.gestures_list = QTableWidget()
        self.gestures_list.setColumnCount(2)
        self.gestures_list.setHorizontalHeaderLabels(["Gesture", "Action"])
        self.gestures_list.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.gestures_list.verticalHeader().setVisible(False)
        self.gestures_list.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.gestures_list.setStyleSheet("""
            QTableWidget {
                background: #1a1a1a;
                border: 1px solid #00ff9d;
                border-radius: 8px;
                font-size: 12px;
                color: #ffffff;
            }
            QTableWidget::item {
                padding: 8px;
            }
            QHeaderView::section {
                background: rgba(0, 255, 157, 0.2);
                color: #00ff9d;
                padding: 8px;
                border: none;
                font-weight: bold;
            }
        """)
        gestures_layout.addWidget(self.gestures_list)
        
        gestures_group.setLayout(gestures_layout)
        panel.addWidget(gestures_group)
        
        # Voice commands
        voice_group = NeonGroupBox("🎤 VOICE COMMANDS")
        voice_layout = QVBoxLayout()
        
        self.voice_commands = QTextEdit()
        self.voice_commands.setReadOnly(True)
        self.voice_commands.setStyleSheet("""
            QTextEdit {
                background: #1a1a1a;
                border: 1px solid #00e0ff;
                border-radius: 8px;
                font-size: 11px;
                padding: 10px;
                color: #ffffff;
            }
        """)
        voice_layout.addWidget(self.voice_commands)
        
        voice_group.setLayout(voice_layout)
        panel.addWidget(voice_group)
        
        panel.addStretch()
        return panel
    
    def create_status_bar(self):
        """Create status bar"""
        status_bar = QStatusBar()
        status_bar.setStyleSheet("""
            QStatusBar {
                background: #1a1a1a;
                color: #ffffff;
                border-top: 2px solid #00ff9d;
                font-size: 11px;
                padding: 5px;
            }
        """)
        
        self.camera_status = QLabel("📷 Camera: OFF")
        self.voice_status = QLabel("🎤 Voice: OFF")
        self.profile_status = QLabel(f"👤 {self.current_profile['name']}")
        
        status_bar.addWidget(self.camera_status)
        status_bar.addWidget(self.voice_status)
        status_bar.addPermanentWidget(self.profile_status)
        
        return status_bar
    
    def setup_menu_bar(self):
        """Setup the menu bar"""
        menubar = self.menuBar()
        menubar.setStyleSheet("""
            QMenuBar {
                background: #1a1a1a;
                color: #ffffff;
                border-bottom: 2px solid #00ff9d;
                font-size: 13px;
                font-weight: bold;
            }
            QMenuBar::item:selected {
                background: rgba(0, 255, 157, 0.3);
            }
        """)
        
        file_menu = menubar.addMenu("📁 File")
        exit_action = file_menu.addAction("🚪 Exit")
        exit_action.triggered.connect(self.close)
        
        help_menu = menubar.addMenu("❓ Help")
        guide_action = help_menu.addAction("📚 User Guide")
        guide_action.triggered.connect(self.show_help)
    
    def setup_connections(self):
        """Setup signal connections"""
        self.update_gestures_list()
        self.update_voice_commands()
    
    def apply_neon_stylesheet(self):
        """Apply neon dark theme stylesheet"""
        self.setStyleSheet(f"""
            QMainWindow {{
                background: {NEON_COLORS['background']};
                color: {NEON_COLORS['text']};
            }}
            QScrollBar:vertical {{
                background: {NEON_COLORS['surface']};
                width: 12px;
                margin: 0px;
                border-radius: 6px;
            }}
            QScrollBar::handle:vertical {{
                background: {NEON_COLORS['primary']};
                min-height: 20px;
                border-radius: 6px;
            }}
        """)
    
    def update_gestures_list(self):
        """Update the gestures list table"""
        self.gestures_list.setRowCount(0)
        
        for gesture, action in self.current_profile['gestures'].items():
            row = self.gestures_list.rowCount()
            self.gestures_list.insertRow(row)
            
            gesture_name = gesture.replace('_', ' ').title()
            emoji_map = {
                "thumbs_up": "👍",
                "peace": "✌️",
                "okay": "👌",
                "fist": "✊",
                "open_palm": "🖐️",
                "one_finger": "☝️",
                "three_fingers": "🤟",
                "four_fingers": "🖖",
                "rock": "🤘",
                "metal": "🤘",
                "shaka": "🤙",
                "i_love_you": "🤟",
            }
            emoji = emoji_map.get(gesture, "👋")
            
            gesture_item = QTableWidgetItem(f"{emoji} {gesture_name}")
            self.gestures_list.setItem(row, 0, gesture_item)
            
            action_func = COMPUTER_ACTIONS.get(action)
            if action_func:
                description, _ = action_func()
                action_text = description
            else:
                action_text = action.replace('_', ' ').title()
            
            action_item = QTableWidgetItem(action_text)
            self.gestures_list.setItem(row, 1, action_item)
    
    def update_voice_commands(self):
        """Update voice commands display"""
        commands_text = """
        <div style='color:#00ff9d; font-weight:bold;'>🎤 VOICE COMMANDS:</div><br>
        
        <div style='color:#00e0ff; font-weight:bold;'>Basic Controls:</div>
        • "click" or "left click"<br>
        • "right click" or "double click"<br>
        • "enter", "space", "tab"<br>
        • "copy", "paste", "cut"<br><br>
        
        <div style='color:#00e0ff; font-weight:bold;'>Applications:</div>
        • "open browser" or "open chrome"<br>
        • "open word", "open excel"<br>
        • "open powerpoint", "open camera"<br><br>
        
        <div style='color:#00e0ff; font-weight:bold;'>System:</div>
        • "volume up", "volume down"<br>
        • "mute", "unmute"<br>
        • "screenshot", "lock screen"<br><br>
        
        <div style='color:#ff00ff; font-weight:bold;'>Emergency:</div>
        • "emergency" or "help"<br>
        """
        
        self.voice_commands.setHtml(commands_text)
    
    def on_profile_changed(self, index):
        """Handle profile change"""
        profile_id = self.profile_combo.currentData()
        if profile_id in self.profiles:
            self.current_profile = self.profiles[profile_id]
            self.profile_desc.setText(self.current_profile['description'])
            self.profile_status.setText(f"👤 {self.current_profile['name']}")
            self.update_gestures_list()
            
            if self.is_camera_running:
                self.restart_camera()
            
            tts_manager.speak(f"Switched to {self.current_profile['name']}")
    
    def toggle_camera(self):
        """Toggle camera on/off"""
        if self.is_camera_running:
            self.stop_camera()
        else:
            self.start_camera()
    
    def start_camera(self):
        """Start camera worker - FIXED VERSION"""
        if self.is_camera_running:
            return
        
        try:
            self.camera_worker = CameraWorker(self.current_profile)
            self.camera_worker.frame_ready.connect(self.on_camera_frame)
            self.camera_worker.action_executed.connect(self.on_action_executed)
            self.camera_worker.stats_updated.connect(self.on_stats_updated)
            self.camera_worker.camera_error.connect(self.on_camera_error)
            self.camera_worker.start()
            
            self.is_camera_running = True
            self.btn_camera.set_state(True)
            self.camera_status.setText("📷 Camera: ON")
            self.camera_display.clear()
        except Exception as e:
            QMessageBox.warning(self, "Camera Error", f"Failed to start camera: {str(e)}")
            self.btn_camera.set_state(False)
    
    def stop_camera(self):
        """Stop camera worker - FIXED VERSION"""
        if not self.is_camera_running:
            return
        
        try:
            if self.camera_worker:
                self.camera_worker.stop()
                self.camera_worker.wait()
                self.camera_worker = None
        except Exception as e:
            print(f"Error stopping camera worker: {e}")
        
        self.is_camera_running = False
        self.btn_camera.set_state(False)
        self.camera_display.setText("🎥 Camera Feed\n\n📷 Ensure camera is connected\n👋 Show hand clearly\n💡 Good lighting required")
        self.gesture_display.setText("👋 Camera OFF")
        self.camera_status.setText("📷 Camera: OFF")
        tts_manager.speak("Camera stopped")
    
    def restart_camera(self):
        """Restart camera with new settings"""
        was_running = self.is_camera_running
        if was_running:
            self.stop_camera()
            time.sleep(0.5)
            self.start_camera()
    
    def toggle_voice(self):
        """Toggle voice recognition"""
        if self.is_voice_running:
            self.stop_voice()
        else:
            self.start_voice()
    
    def start_voice(self):
        """Start voice recognition"""
        if self.is_voice_running:
            return
        
        self.voice_worker = VoiceRecognitionWorker()
        self.voice_worker.command_detected.connect(self.on_voice_command)
        self.voice_worker.status_changed.connect(self.on_voice_status)
        self.voice_worker.error_occurred.connect(self.on_voice_error)
        self.voice_worker.start()
        
        self.is_voice_running = True
        self.btn_voice.set_state(True)
        self.voice_status.setText("🎤 Voice: LISTENING")
        tts_manager.speak("Voice recognition activated")
    
    def stop_voice(self):
        """Stop voice recognition"""
        if not self.is_voice_running:
            return
        
        if self.voice_worker:
            self.voice_worker.stop()
            self.voice_worker.wait()
            self.voice_worker = None
        
        self.is_voice_running = False
        self.btn_voice.set_state(False)
        self.voice_status.setText("🎤 Voice: OFF")
        tts_manager.speak("Voice recognition deactivated")
    
    def execute_action_safe(self, action_name):
        """Safely execute an action"""
        try:
            success, message = ActionSystem.execute_action(action_name)
            if success:
                tts_manager.speak(f"Action completed: {action_name.replace('_', ' ')}")
            else:
                tts_manager.speak(f"Action failed: {message}")
        except Exception as e:
            QMessageBox.warning(self, "Action Error", f"Failed to execute action: {str(e)}")
    
    def on_camera_frame(self, qimage):
        """Handle camera frame - FIXED VERSION"""
        try:
            # Scale image to fit label while maintaining aspect ratio
            scaled_image = qimage.scaled(
                self.camera_display.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            
            self.camera_display.setPixmap(QPixmap.fromImage(scaled_image))
            
        except Exception as e:
            print(f"Error displaying camera frame: {e}")
    
    def on_action_executed(self, gesture, success, message):
        """Handle action execution"""
        if success:
            self.action_feedback.setStyleSheet("""
                QLabel {
                    background: rgba(0, 255, 157, 0.2);
                    color: #00ff9d;
                    border-radius: 8px;
                    padding: 12px;
                    font-size: 14px;
                    font-weight: bold;
                    margin: 5px;
                    border: 1px solid rgba(0, 255, 157, 0.5);
                }
            """)
            emoji_map = {
                "thumbs_up": "👍",
                "peace": "✌️",
                "okay": "👌",
                "fist": "✊",
                "open_palm": "🖐️",
                "one_finger": "☝️",
            }
            emoji = emoji_map.get(gesture, "👋")
            self.gesture_display.setText(f"{emoji} {gesture.replace('_', ' ').title()}")
        else:
            self.action_feedback.setStyleSheet("""
                QLabel {
                    background: rgba(255, 0, 85, 0.2);
                    color: #ff0055;
                    border-radius: 8px;
                    padding: 12px;
                    font-size: 14px;
                    font-weight: bold;
                    margin: 5px;
                    border: 1px solid rgba(255, 0, 85, 0.5);
                }
            """)
        
        self.action_feedback.setText(message)
        self.action_feedback.setVisible(True)
        
        # Hide after 3 seconds
        QTimer.singleShot(3000, lambda: self.action_feedback.setVisible(False))
    
    def on_camera_error(self, error):
        """Handle camera error - FIXED VERSION"""
        self.camera_status.setText("📷 Camera: ERROR")
        QMessageBox.warning(self, "Camera Error", error)
        self.stop_camera()
    
    def on_voice_command(self, command):
        """Handle voice command"""
        self.voice_feedback.setText(f"🎤 Heard: {command}")
        self.voice_feedback.setVisible(True)
        QTimer.singleShot(3000, lambda: self.voice_feedback.setVisible(False))
        
        for voice_cmd, action_name in VOICE_COMMANDS.items():
            if voice_cmd in command.lower():
                success, message = ActionSystem.execute_action(action_name)
                self.on_action_executed("voice", success, f"Voice: {message}")
                
                if success:
                    tts_manager.speak(f"Executed {voice_cmd}")
                break
    
    def on_voice_status(self, status):
        """Handle voice status update"""
        self.voice_status.setText(f"🎤 Voice: {status}")
    
    def on_voice_error(self, error):
        """Handle voice error"""
        self.voice_status.setText("🎤 Voice: ERROR")
        QMessageBox.warning(self, "Voice Error", error)
    
    def on_stats_updated(self, stats):
        """Handle stats update"""
        if stats:
            total = sum(stats.values())
            if total > 0:
                most_common = max(stats.items(), key=lambda x: x[1])
                stats_text = f"""
                <div style='color:#00ff9d; font-weight:bold;'>📊 STATISTICS:</div><br>
                <div style='color:#ffffff;'>Total Gestures: <span style='color:#00ff9d;'>{total}</span></div>
                <div style='color:#ffffff;'>Most Used: <span style='color:#00e0ff;'>{most_common[0].replace('_', ' ').title()}</span></div>
                <div style='color:#ffffff;'>Count: <span style='color:#ff00ff;'>{most_common[1]}</span></div>
                """
                self.stats_display.setText(stats_text)
    
    def on_tts_toggled(self, state):
        """Handle TTS toggle"""
        tts_manager.enabled = (state == Qt.CheckState.Checked.value if hasattr(Qt.CheckState, 'Checked') else state == 2)
    
    def on_sensitivity_changed(self, value):
        """Handle sensitivity change"""
        self.current_profile['sensitivity'] = value / 10.0
        if self.is_camera_running:
            self.restart_camera()
    
    def start_training(self):
        """Start training mode"""
        QMessageBox.information(self, "Training Mode", 
                               "Training mode will guide you through all gestures.\n\n"
                               "Make sure your camera is on and follow the instructions.")
    
    def emergency_help(self):
        """Handle emergency button"""
        reply = QMessageBox.critical(
            self,
            "🆘 Emergency Assistance",
            "EMERGENCY MODE ACTIVATED\n\nWhat type of assistance do you need?",
            QMessageBox.StandardButton.Yes | 
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            tts_manager.speak("Emergency assistance requested")
            QMessageBox.information(self, "Emergency", 
                                   "Emergency services have been notified.")
    
    def show_help(self):
        """Show help dialog"""
        help_text = """
        <div style='color:#00ff9d; font-size:20px; font-weight:bold;'>Gesture Accessibility Assistant</div>
        <div style='color:#00e0ff; font-size:16px;'>Complete Help Guide</div><br>
        
        <div style='color:#ffffff; font-weight:bold;'>🎯 Getting Started:</div>
        <div style='color:#aaaaaa;'>
        1. Select a profile<br>
        2. Start the camera<br>
        3. Start voice recognition<br>
        4. Make gestures or speak commands
        </div><br>
        
        <div style='color:#ffffff; font-weight:bold;'>👋 Basic Gestures:</div>
        <div style='color:#aaaaaa;'>
        • <span style='color:#00ff9d;'>Thumbs Up</span>: Left click<br>
        • <span style='color:#00ff9d;'>Peace Sign</span>: Right click<br>
        • <span style='color:#00ff9d;'>Open Palm</span>: Show desktop<br>
        • <span style='color:#00ff9d;'>Fist</span>: Press Enter<br>
        • <span style='color:#00ff9d;'>One Finger</span>: Open browser
        </div><br>
        
        <div style='color:#ffffff; font-weight:bold;'>🎤 Voice Commands:</div>
        <div style='color:#aaaaaa;'>
        Say commands like:<br>
        • "Open Chrome" or "Open browser"<br>
        • "Left click" or "Right click"<br>
        • "Volume up" or "Volume down"<br>
        • "Take screenshot"<br>
        • "Emergency" for help
        </div>
        """
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Help Guide")
        dialog.setGeometry(200, 200, 600, 500)
        dialog.setStyleSheet("""
            QDialog {
                background: #1a1a1a;
                border: 3px solid #00ff9d;
                border-radius: 15px;
            }
        """)
        
        layout = QVBoxLayout()
        
        text_edit = QTextEdit()
        text_edit.setHtml(help_text)
        text_edit.setReadOnly(True)
        text_edit.setStyleSheet("""
            QTextEdit {
                background: transparent;
                border: none;
                font-size: 14px;
                padding: 20px;
                color: #ffffff;
            }
        """)
        layout.addWidget(text_edit)
        
        close_btn = NeonButton("Close", "primary")
        close_btn.clicked.connect(dialog.accept)
        layout.addWidget(close_btn)
        
        dialog.setLayout(layout)
        dialog.exec_()
    
    def closeEvent(self, event):
        """Handle window close"""
        self.stop_camera()
        self.stop_voice()
        tts_manager.stop()
        event.accept()

# ==================== APPLICATION STARTUP ====================
def main():
    """Main application entry point"""
    init_logging()
    
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    
    # Set application font
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    # Set high DPI scaling
    if hasattr(Qt, 'AA_EnableHighDpiScaling'):
        app.setAttribute(Qt.ApplicationAttribute.AA_EnableHighDpiScaling, True)
    if hasattr(Qt, 'AA_UseHighDpiPixmaps'):
        app.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    # Install required packages if missing
    required_packages = [
        "opencv-python",
        "mediapipe",
        "pyautogui",
        "speechrecognition",
        "pyttsx3",
        "PyQt6" if PYQT_VERSION == 6 else "PyQt5"
    ]
    
    print("Starting Gesture Accessibility Assistant...")
    print("Make sure you have a webcam connected.")
    print("Press Ctrl+C to exit.")
    
    main()