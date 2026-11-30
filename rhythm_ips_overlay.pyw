import ctypes
import bisect
import json
import math
import os
import queue
import random
import threading
import time
import tkinter as tk
import tkinter.font as tkfont
from tkinter import filedialog, messagebox
from tkinter import ttk
from collections import deque
from ctypes import wintypes


APP_TITLE = "Rhythm IPS"
APP_FONT_FAMILY = "KoPubWorld Dotum"
WINDOW_WIDTH = 420
WINDOW_HEIGHT = 275
HISTORY_SECONDS = 30
POLL_MS = 50
GRAPH_SAMPLE_SECONDS = 0.5
GRAPH_FADE_SECONDS = 4.0
AUTOSAVE_MS = 5000
GRAPH_BG = "#111827"
KPS_COLOR_STOPS = [
    (30, (255, 153, 51)),
    (40, (255, 0, 0)),
    (50, (255, 51, 255)),
    (60, (51, 255, 255)),
    (70, (0, 0, 153)),
    (80, (0, 102, 51)),
    (90, (0, 204, 102)),
    (100, (204, 255, 204)),
]
TEXTS = {
    "ko": {
        "window_title": "리듬게임 KPS 오버레이", "pause": "일시정지", "resume": "계속",
        "reset": "초기화", "settings": "설정", "total": "누적",
        "current_caption": "현재 KPS  ·  최근 1초 입력",
        "run_average": "실행 평균 {value:.1f} KPS", "reset_average": "초기화 평균 {value:.1f} KPS",
        "max_average": "최대 {value} KPS", "confirm_title": "초기화 확인",
        "confirm_body": "그래프와 카운터를 모두 초기화합니다.\n단, 키 설정은 초기화되지 않습니다.",
        "confirm_question": "계속하시겠습니까?", "cancel": "취소", "confirm_reset": "초기화",
        "tab_general": "일반", "tab_keys": "키 설정", "tab_effects": "이펙트",
        "keys_heading": "인식할 키 목록", "keys_examples": "예: A, S, D, F, Space, Left, F1",
        "filter_keys": "목록에 있는 키만 인식", "invalid_key": "키 이름을 확인해 주세요. 예: A, Space, Left",
        "duplicate_key": "이미 목록에 있는 키입니다.", "capture_wait": "키를 눌러주세요",
        "capture_prompt": "추가할 키를 한 번 누르세요.", "capture_button": "키 캡처",
        "added_key": "{key} 키를 추가했습니다.", "add": "추가", "delete_selected": "선택 키 삭제",
        "average_heading": "평균 KPS 표시", "average_run_option": "프로그램 실행 후",
        "average_reset_option": "초기화 이후", "window_size": "실행 시 창 크기",
        "width": "가로", "height": "세로", "apply": "적용", "size_error_title": "크기 확인",
        "size_error": "가로와 세로에 숫자를 입력해 주세요.", "file_import": "파일 불러오기",
        "file_export": "다른 파일로 저장", "effect_heading": "KPS 기반 효과",
        "effect_description": "각 효과를 개별적으로 켜고 끌 수 있습니다.",
        "edge_effect": "테두리 이펙트 (30 KPS부터)", "aura_effect": "파란 파티클 상승 효과 (40 KPS 초과)",
        "number_glow": "KPS 숫자 외곽 광택 (50 KPS 이상)",
        "aura_speed": "KPS가 높아질수록 파란 파티클 움직임이 빨라집니다.",
        "shine_speed": "흰색·회색 빛이 숫자 바깥을 지나며, 10 KPS마다 약 1.5배 빨라집니다.",
        "chart_30_ago": "30초 전", "chart_15_ago": "15초 전", "chart_now": "현재",
        "bad_file": "지원하지 않는 저장 파일 형식입니다.", "bad_stats": "통계 데이터가 올바르지 않습니다.",
        "load_failed": "불러오기 실패", "save_data_title": "리듬게임 데이터 저장",
        "json_files": "JSON 파일", "all_files": "모든 파일", "saved": "저장 완료",
        "saved_message": "데이터 파일을 저장했습니다.", "save_failed": "저장 실패",
        "load_data_title": "리듬게임 데이터 불러오기", "loaded": "불러오기 완료",
        "loaded_message": "키 설정과 통계를 불러왔습니다.", "language": "언어",
    },
    "en": {
        "window_title": "Rhythm Game KPS Overlay", "pause": "Pause", "resume": "Resume",
        "reset": "Reset", "settings": "Settings", "total": "Total",
        "current_caption": "Current KPS  ·  Inputs in the last second",
        "run_average": "Session avg {value:.1f} KPS", "reset_average": "Since reset {value:.1f} KPS",
        "max_average": "Max {value} KPS", "confirm_title": "Confirm reset",
        "confirm_body": "This resets the graph and counters.\nYour key settings will be kept.",
        "confirm_question": "Continue?", "cancel": "Cancel", "confirm_reset": "Reset",
        "tab_general": "General", "tab_keys": "Keys", "tab_effects": "Effects",
        "keys_heading": "Recognized keys", "keys_examples": "Examples: A, S, D, F, Space, Left, F1",
        "filter_keys": "Only count keys in this list", "invalid_key": "Enter a valid key, e.g. A, Space, or Left.",
        "duplicate_key": "That key is already in the list.", "capture_wait": "Press a key",
        "capture_prompt": "Press the key you want to add once.", "capture_button": "Capture key",
        "added_key": "Added {key}.", "add": "Add", "delete_selected": "Delete selected keys",
        "average_heading": "Average KPS display", "average_run_option": "Since app launch",
        "average_reset_option": "Since last reset", "window_size": "Startup window size",
        "width": "Width", "height": "Height", "apply": "Apply", "size_error_title": "Invalid size",
        "size_error": "Enter numeric width and height values.", "file_import": "Load file",
        "file_export": "Save as...", "effect_heading": "KPS effects",
        "effect_description": "Each effect can be enabled or disabled separately.",
        "edge_effect": "Border glow (from 30 KPS)", "aura_effect": "Blue rising particles (above 40 KPS)",
        "number_glow": "KPS number glow (from 50 KPS)",
        "aura_speed": "The blue particles move faster as KPS increases.",
        "shine_speed": "White and gray light sweeps around the number, 1.5× faster per 10 KPS.",
        "chart_30_ago": "30s ago", "chart_15_ago": "15s ago", "chart_now": "Now",
        "bad_file": "Unsupported save file format.", "bad_stats": "The statistics data is invalid.",
        "load_failed": "Load failed", "save_data_title": "Save rhythm game data",
        "json_files": "JSON files", "all_files": "All files", "saved": "Saved",
        "saved_message": "The data file was saved.", "save_failed": "Save failed",
        "load_data_title": "Load rhythm game data", "loaded": "Loaded",
        "loaded_message": "Key settings and statistics were loaded.", "language": "Language",
    },
}

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32
WH_KEYBOARD_LL = 13
WM_KEYDOWN = 0x0100
WM_KEYUP = 0x0101
WM_SYSKEYDOWN = 0x0104
WM_SYSKEYUP = 0x0105
HC_ACTION = 0
LLKHF_INJECTED = 0x10


class KBDLLHOOKSTRUCT(ctypes.Structure):
    _fields_ = [
        ("vkCode", wintypes.DWORD),
        ("scanCode", wintypes.DWORD),
        ("flags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong)),
    ]


HOOKPROC = ctypes.WINFUNCTYPE(
    ctypes.c_ssize_t, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM
)

user32.SetWindowsHookExW.argtypes = [ctypes.c_int, HOOKPROC, ctypes.c_void_p, wintypes.DWORD]
user32.SetWindowsHookExW.restype = ctypes.c_void_p
user32.CallNextHookEx.argtypes = [ctypes.c_void_p, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM]
user32.CallNextHookEx.restype = ctypes.c_ssize_t
kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
kernel32.GetModuleHandleW.restype = ctypes.c_void_p
user32.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT]
user32.GetMessageW.restype = ctypes.c_int
user32.TranslateMessage.argtypes = [ctypes.POINTER(wintypes.MSG)]
user32.DispatchMessageW.argtypes = [ctypes.POINTER(wintypes.MSG)]
user32.VkKeyScanW.argtypes = [wintypes.WCHAR]
user32.VkKeyScanW.restype = ctypes.c_short
user32.MapVirtualKeyW.argtypes = [wintypes.UINT, wintypes.UINT]
user32.MapVirtualKeyW.restype = wintypes.UINT

KEY_NAMES = {
    "space": ("Space", 0x20), "스페이스": ("Space", 0x20),
    "enter": ("Enter", 0x0D), "return": ("Enter", 0x0D), "엔터": ("Enter", 0x0D),
    "tab": ("Tab", 0x09), "esc": ("Esc", 0x1B), "escape": ("Esc", 0x1B),
    "backspace": ("Backspace", 0x08), "delete": ("Delete", 0x2E),
    "shift": ("Shift", 0x10), "ctrl": ("Ctrl", 0x11), "control": ("Ctrl", 0x11),
    "alt": ("Alt", 0x12), "up": ("Up", 0x26), "위": ("Up", 0x26),
    "down": ("Down", 0x28), "아래": ("Down", 0x28),
    "left": ("Left", 0x25), "왼쪽": ("Left", 0x25),
    "right": ("Right", 0x27), "오른쪽": ("Right", 0x27),
}


def parse_key_name(value):
    name = value.strip()
    if not name:
        return None
    normalized = name.casefold()
    if normalized in KEY_NAMES:
        return KEY_NAMES[normalized]
    if len(name) == 1:
        if name.isascii() and name.isalnum():
            return name.upper(), ord(name.upper())
        mapped = user32.VkKeyScanW(name)
        if mapped != -1:
            return name, mapped & 0xFF
    if normalized.startswith("f") and normalized[1:].isdigit():
        number = int(normalized[1:])
        if 1 <= number <= 24:
            return f"F{number}", 0x70 + number - 1
    if normalized.startswith("numpad") and normalized[6:].isdigit():
        number = int(normalized[6:])
        if 0 <= number <= 9:
            return f"Numpad{number}", 0x60 + number
    if normalized.startswith("vk_"):
        try:
            vk = int(normalized[3:], 16)
            if 0 <= vk <= 0xFF:
                return f"VK_{vk:02X}", vk
        except ValueError:
            pass
    return None


def key_name_from_vk(vk):
    for label, code in (
        ("Space", 0x20), ("Enter", 0x0D), ("Tab", 0x09), ("Esc", 0x1B),
        ("Backspace", 0x08), ("Delete", 0x2E), ("Shift", 0x10),
        ("Ctrl", 0x11), ("Alt", 0x12), ("Left", 0x25), ("Up", 0x26),
        ("Right", 0x27), ("Down", 0x28),
    ):
        if vk == code:
            return label
    if vk in (0xA0, 0xA1):
        return "Shift"
    if vk in (0xA2, 0xA3):
        return "Ctrl"
    if vk in (0xA4, 0xA5):
        return "Alt"
    if 0x30 <= vk <= 0x39 or 0x41 <= vk <= 0x5A:
        return chr(vk)
    if 0x60 <= vk <= 0x69:
        return f"Numpad{vk - 0x60}"
    if 0x70 <= vk <= 0x87:
        return f"F{vk - 0x70 + 1}"
    char_code = user32.MapVirtualKeyW(vk, 2) & 0xFFFF
    if char_code and chr(char_code).isprintable():
        return chr(char_code)
    return f"VK_{vk:02X}"


def kps_color(kps):
    if kps < KPS_COLOR_STOPS[0][0]:
        return (56, 189, 248)
    for (low_kps, low_rgb), (high_kps, high_rgb) in zip(KPS_COLOR_STOPS, KPS_COLOR_STOPS[1:]):
        if kps <= high_kps:
            ratio = (kps - low_kps) / (high_kps - low_kps)
            return tuple(round(a + (b - a) * ratio) for a, b in zip(low_rgb, high_rgb))
    return KPS_COLOR_STOPS[-1][1]


def rgb_hex(rgb):
    return "#" + "".join(f"{channel:02x}" for channel in rgb)


def enable_dpi_awareness():
    """Ask Windows to render the overlay at the monitor's native DPI."""
    try:
        set_context = user32.SetProcessDpiAwarenessContext
        set_context.argtypes = [ctypes.c_void_p]
        set_context.restype = wintypes.BOOL
        set_context(ctypes.c_void_p(-4))  # PER_MONITOR_AWARE_V2
    except (AttributeError, OSError):
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except (AttributeError, OSError):
            pass


def register_private_font():
    """Load the bundled font for this process without installing it system-wide."""
    font_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "KoPubWorld Dotum Bold.ttf")
    if not os.path.isfile(font_path):
        return False
    try:
        gdi32 = ctypes.windll.gdi32
        gdi32.AddFontResourceExW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, ctypes.c_void_p]
        gdi32.AddFontResourceExW.restype = wintypes.INT
        return gdi32.AddFontResourceExW(font_path, 0x10, None) > 0  # FR_PRIVATE
    except (AttributeError, OSError):
        return False


class DigitRoller:
    """A clipped digit slot that rolls upward through 0..9."""

    def __init__(self, parent, font, bg):
        self.font = font
        self.height = font.metrics("linespace") + 2
        self.width = font.measure("0") + 2
        self.canvas = tk.Canvas(parent, width=self.width, height=self.height, bg=bg,
                                highlightthickness=0, bd=0)
        self.position = 0.0
        self.start_position = 0.0
        self.target_position = 0.0
        self.start_time = 0.0
        self.duration = 0.0
        self.ready = False
        self._draw()

    def set_target(self, target, now, animate=True):
        if not self.ready:
            self.position = float(target)
            self.start_position = self.target_position = self.position
            self.ready = True
            self._draw()
            return
        if target == self.target_position:
            return
        self.position = self._position_at(now)
        self.start_position = self.position
        self.target_position = float(target)
        self.start_time = now
        distance = abs(self.target_position - self.start_position)
        self.duration = min(0.34, 0.11 + 0.025 * max(0.0, distance - 1)) if animate else 0
        if self.duration == 0:
            self.position = self.target_position
        self._draw()

    def _position_at(self, now):
        if self.duration <= 0:
            return self.target_position
        progress = min(1.0, max(0.0, (now - self.start_time) / self.duration))
        eased = 1 - (1 - progress) ** 3
        return self.start_position + (self.target_position - self.start_position) * eased

    def animate(self, now):
        if not self.ready or self.duration <= 0:
            return False
        self.position = self._position_at(now)
        if now - self.start_time >= self.duration:
            self.position = self.target_position
            self.duration = 0
        self._draw()
        return self.duration > 0

    def _draw(self):
        self.canvas.delete("all")
        whole = math.floor(self.position)
        fraction = self.position - whole
        digit = whole % 10
        center = self.height / 2
        self.canvas.create_text(self.width / 2, center - fraction * self.height,
                                text=str(digit), fill="#e2e8f0", font=self.font)
        self.canvas.create_text(self.width / 2, center + (1 - fraction) * self.height,
                                text=str((digit + 1) % 10), fill="#e2e8f0", font=self.font)


class RollingNumber(tk.Frame):
    """Thousands-separated count whose individual digits roll upward."""

    def __init__(self, parent, bg):
        super().__init__(parent, bg=bg)
        self.bg = bg
        self.font = tkfont.Font(root=self, family=APP_FONT_FAMILY, size=20, weight="bold")
        self.digits = {}
        self.commas = {}
        self.last_value = None

    def set_value(self, value):
        value = max(0, int(value))
        previous = self.last_value
        if value == previous:
            return
        now = time.monotonic()
        digit_count = max(1, len(str(value)))

        for place in range(digit_count):
            if place not in self.digits:
                roller = DigitRoller(self, self.font, self.bg)
                roller.canvas.pack_forget()
                self.digits[place] = roller

        animate = previous is not None and value >= previous
        for place in range(digit_count):
            if previous is None:
                old_place_value = value // (10 ** place)
            else:
                old_place_value = previous // (10 ** place)
            new_place_value = value // (10 ** place)
            roller = self.digits[place]
            if not roller.ready:
                roller.set_target(old_place_value, now, animate=False)
            if new_place_value != old_place_value:
                roller.set_target(new_place_value, now, animate=animate)

        for child in self.winfo_children():
            child.pack_forget()
        for place in range(digit_count - 1, -1, -1):
            self.digits[place].canvas.pack(side="left")
            if place > 0 and place % 3 == 0:
                if place not in self.commas:
                    self.commas[place] = tk.Label(
                        self, text=",", bg=self.bg, fg="#e2e8f0", font=self.font
                    )
                self.commas[place].pack(side="left")

        self.last_value = value

    def animate(self):
        now = time.monotonic()
        for roller in self.digits.values():
            roller.animate(now)


def enable_dpi_awareness():
    """Ask Windows to render the overlay at the monitor's native DPI."""
    try:
        set_context = user32.SetProcessDpiAwarenessContext
        set_context.argtypes = [ctypes.c_void_p]
        set_context.restype = wintypes.BOOL
        set_context(ctypes.c_void_p(-4))  # PER_MONITOR_AWARE_V2
    except (AttributeError, OSError):
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except (AttributeError, OSError):
            pass


class KeyboardCounter:
    """Counts physical key-down transitions through a Windows low-level hook."""

    def __init__(self):
        self.events = deque()
        self.rate_window = deque()
        self.lock = threading.Lock()
        self.down = set()
        self.total_count = 0
        self.run_count = 0
        self.max_rate = 0
        self.elapsed_before = 0.0
        self.started_at = time.monotonic()
        self.run_started_at = self.started_at
        self.filter_enabled = False
        self.selected_keys = set()
        self.capture_requested = False
        self.captured_keys = queue.Queue()
        self.hook = None
        self.callback = HOOKPROC(self._callback)
        self.thread = threading.Thread(target=self._message_loop, daemon=True)
        self.thread.start()

    def _callback(self, code, message, data):
        if code == HC_ACTION and message in (WM_KEYDOWN, WM_SYSKEYDOWN, WM_KEYUP, WM_SYSKEYUP):
            info = ctypes.cast(data, ctypes.POINTER(KBDLLHOOKSTRUCT)).contents
            vk = int(info.vkCode)
            is_down = message in (WM_KEYDOWN, WM_SYSKEYDOWN)
            if is_down:
                # Ignore OS key-repeat events while a key remains held.
                if vk not in self.down:
                    self.down.add(vk)
                    if not (info.flags & LLKHF_INJECTED):
                        with self.lock:
                            if self.capture_requested:
                                self.capture_requested = False
                                self.captured_keys.put(vk)
                            elif not self.filter_enabled or vk in self.selected_keys:
                                now = time.monotonic()
                                self.events.append(now)
                                self.rate_window.append(now)
                                self.total_count += 1
                                self.run_count += 1
                                while self.rate_window and self.rate_window[0] <= now - 1.0:
                                    self.rate_window.popleft()
                                self.max_rate = max(self.max_rate, len(self.rate_window))
            else:
                self.down.discard(vk)
        return user32.CallNextHookEx(self.hook, code, message, data)

    def _message_loop(self):
        self.hook = user32.SetWindowsHookExW(
            WH_KEYBOARD_LL, self.callback, kernel32.GetModuleHandleW(None), 0
        )
        if not self.hook:
            return
        msg = wintypes.MSG()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))

    def snapshot(self):
        now = time.monotonic()
        cutoff = now - HISTORY_SECONDS - 1.0
        with self.lock:
            while self.events and self.events[0] < cutoff:
                self.events.popleft()
            while self.rate_window and self.rate_window[0] <= now - 1.0:
                self.rate_window.popleft()
            reset_elapsed = max(1.0, self.elapsed_before + now - self.started_at)
            run_elapsed = max(1.0, now - self.run_started_at)
            reset_average = self.total_count / reset_elapsed
            run_average = self.run_count / run_elapsed
            return list(self.events), now, self.total_count, run_average, reset_average, self.max_rate

    def clear(self):
        with self.lock:
            self.events.clear()
            self.rate_window.clear()
            self.total_count = 0
            self.max_rate = 0
            self.elapsed_before = 0.0
            self.started_at = time.monotonic()

    def set_key_filter(self, enabled, key_codes):
        with self.lock:
            self.filter_enabled = enabled
            self.selected_keys = set(key_codes)

    def begin_key_capture(self):
        with self.lock:
            while True:
                try:
                    self.captured_keys.get_nowait()
                except queue.Empty:
                    break
            self.capture_requested = True

    def cancel_key_capture(self):
        with self.lock:
            self.capture_requested = False
            while True:
                try:
                    self.captured_keys.get_nowait()
                except queue.Empty:
                    break

    def take_captured_key(self):
        try:
            return self.captured_keys.get_nowait()
        except queue.Empty:
            return None

    def persistence_state(self):
        with self.lock:
            elapsed = self.elapsed_before + time.monotonic() - self.started_at
            return {
                "total_count": self.total_count,
                "max_rate": self.max_rate,
                "elapsed_seconds": max(0.0, elapsed),
            }

    def restore_state(self, state):
        now = time.monotonic()
        with self.lock:
            self.events.clear()
            self.rate_window.clear()
            self.total_count = max(0, int(state.get("total_count", 0)))
            self.run_count = 0
            self.max_rate = max(0, int(state.get("max_rate", 0)))
            self.elapsed_before = max(0.0, float(state.get("elapsed_seconds", 0.0)))
            self.started_at = now
            self.run_started_at = now


class Overlay:
    def __init__(self, root):
        self.root = root
        self.language = "ko"
        self.counter = KeyboardCounter()
        self.selected_keys = {}
        self.show_run_average = True
        self.show_reset_average = True
        self.enable_edge_effect = True
        self.enable_aura = True
        self.enable_number_glow = True
        self.window_width = WINDOW_WIDTH
        self.window_height = WINDOW_HEIGHT
        self.aura_last_update = time.monotonic()
        self.aura_visibility = 0.0
        self.aura_particles = []
        self.shine_phase = 0.0
        self.data_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rhythm_ips_data.json")
        self.data_dirty = True
        self.last_saved_at = time.monotonic()
        self.last_seen_total = 0
        self.load_data_file(self.data_path, quiet=True)
        self.paused = False
        self.drag_origin = None

        root.title(self.t("window_title"))
        root.geometry(f"{self.window_width}x{self.window_height}")
        root.resizable(True, True)
        root.minsize(320, 220)
        root.attributes("-topmost", True)
        root.attributes("-alpha", 0.92)
        root.configure(bg=GRAPH_BG)
        root.protocol("WM_DELETE_WINDOW", self.close)

        self.shell = tk.Frame(root, bg=GRAPH_BG, highlightthickness=3,
                              highlightbackground=GRAPH_BG, highlightcolor=GRAPH_BG)
        self.shell.pack(fill="both", expand=True)

        titlebar = tk.Frame(self.shell, bg="#111827")
        titlebar.pack(fill="x", padx=12, pady=(9, 0))
        title = tk.Label(
            titlebar, text="RHYTHM  /  KPS", bg="#111827",
            fg="#94a3b8", font=(APP_FONT_FAMILY, 8, "bold")
        )
        title.pack(side="left")

        buttons = tk.Frame(titlebar, bg="#111827")
        buttons.pack(side="right")
        self.pause_button = tk.Button(
            buttons, text=self.t("pause"), command=self.toggle_pause,
            bg="#263244", fg="#e2e8f0", activebackground="#334155",
            activeforeground="white", relief="flat", bd=0,
            font=(APP_FONT_FAMILY, 8), padx=7, pady=3, cursor="hand2"
        )
        self.pause_button.pack(side="left", padx=(0, 5))
        self.reset_button = tk.Button(
            buttons, text=self.t("reset"), command=self.reset,
            bg="#263244", fg="#e2e8f0", activebackground="#334155",
            activeforeground="white", relief="flat", bd=0,
            font=(APP_FONT_FAMILY, 8), padx=7, pady=3, cursor="hand2"
        )
        self.reset_button.pack(side="left")
        self.settings_button = tk.Button(
            buttons, text=self.t("settings"), command=self.open_key_settings,
            bg="#263244", fg="#e2e8f0", activebackground="#334155",
            activeforeground="white", relief="flat", bd=0,
            font=(APP_FONT_FAMILY, 8), padx=7, pady=3, cursor="hand2"
        )
        self.settings_button.pack(side="left", padx=(5, 0))

        headline = tk.Frame(self.shell, bg="#111827")
        headline.pack(fill="x", padx=12, pady=(2, 0))
        self.kps_font = tkfont.Font(root=root, family=APP_FONT_FAMILY, size=29, weight="bold")
        self.rate_label = tk.Canvas(
            headline, width=45, height=50, bg="#111827", highlightthickness=0, bd=0
        )
        self.rate_label.pack(side="left")
        total_display = tk.Frame(headline, bg="#111827")
        total_display.pack(side="right", padx=(8, 0))
        self.total_caption_label = tk.Label(total_display, text=self.t("total"), bg="#111827", fg="#94a3b8",
                 font=(APP_FONT_FAMILY, 8), anchor="e")
        self.total_caption_label.pack(side="left", padx=(0, 5))
        self.total_counter = RollingNumber(total_display, bg="#111827")
        self.total_counter.pack(side="left")
        self.current_caption_label = tk.Label(
            self.shell, text=self.t("current_caption"), bg="#111827", fg="#94a3b8",
            font=(APP_FONT_FAMILY, 8), anchor="w"
        )
        self.current_caption_label.pack(fill="x", padx=14, pady=(0, 4))

        stats = tk.Frame(self.shell, bg="#111827")
        stats.pack(fill="x", padx=13, pady=(0, 4))
        self.run_average_label = tk.Label(stats, text=self.t("run_average", value=0), bg="#111827", fg="#cbd5e1",
                                          font=(APP_FONT_FAMILY, 8), anchor="w")
        self.reset_average_label = tk.Label(stats, text=self.t("reset_average", value=0), bg="#111827", fg="#cbd5e1",
                                            font=(APP_FONT_FAMILY, 8), anchor="center")
        self.max_label = tk.Label(stats, text=self.t("max_average", value=0), bg="#111827", fg="#cbd5e1",
                                  font=(APP_FONT_FAMILY, 8), anchor="e")
        self.apply_average_visibility()
        self.chart = tk.Canvas(self.shell, height=128, bg=GRAPH_BG, highlightthickness=0)
        self.chart.pack(fill="both", expand=True, padx=12, pady=(0, 9))

        # Dragging the small header moves the overlay without affecting its bottom-right default.
        for widget in (titlebar, title):
            widget.bind("<ButtonPress-1>", self.start_drag)
            widget.bind("<B1-Motion>", self.drag)

        self.place_bottom_right()
        root.bind("<Configure>", self.on_main_configure, add="+")
        root.lift()
        self.update_view()
        self.animate_counter()
        self.root.after(AUTOSAVE_MS, self.autosave)

    def t(self, key, **values):
        return TEXTS[self.language][key].format(**values)

    def set_language(self, language):
        if language not in TEXTS or language == self.language:
            return
        self.language = language
        self.data_dirty = True
        self.root.title(self.t("window_title"))
        self.pause_button.configure(text=self.t("resume" if self.paused else "pause"))
        self.reset_button.configure(text=self.t("reset"))
        self.settings_button.configure(text=self.t("settings"))
        self.total_caption_label.configure(text=self.t("total"))
        self.current_caption_label.configure(text=self.t("current_caption"))

    def place_bottom_right(self):
        self.root.update_idletasks()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = max(0, sw - self.window_width - 24)
        y = max(0, sh - self.window_height - 70)
        self.root.geometry(f"{self.window_width}x{self.window_height}+{x}+{y}")

    def on_main_configure(self, event):
        if event.widget is not self.root:
            return
        width, height = event.width, event.height
        if width >= 320 and height >= 220 and (width != self.window_width or height != self.window_height):
            self.window_width = width
            self.window_height = height
            self.data_dirty = True

    def set_window_size(self, width, height):
        width = max(320, min(2560, int(width)))
        height = max(220, min(2160, int(height)))
        self.window_width, self.window_height = width, height
        self.root.geometry(f"{width}x{height}")
        self.data_dirty = True

    def start_drag(self, event):
        self.drag_origin = (event.x_root - self.root.winfo_x(), event.y_root - self.root.winfo_y())

    def drag(self, event):
        if self.drag_origin:
            x = event.x_root - self.drag_origin[0]
            y = event.y_root - self.drag_origin[1]
            self.root.geometry(f"+{x}+{y}")

    def toggle_pause(self):
        self.paused = not self.paused
        self.pause_button.configure(text=self.t("resume" if self.paused else "pause"))

    def reset(self):
        dialog = tk.Toplevel(self.root)
        dialog.title(self.t("confirm_title"))
        dialog.geometry("370x190")
        dialog.resizable(False, False)
        dialog.configure(bg=GRAPH_BG)
        dialog.transient(self.root)
        dialog.attributes("-topmost", True)

        tk.Label(
            dialog,
            text=self.t("confirm_body"),
            bg=GRAPH_BG, fg="#e2e8f0", justify="center",
            font=(APP_FONT_FAMILY, 10),
        ).pack(fill="x", padx=16, pady=(28, 12))
        tk.Label(
            dialog, text=self.t("confirm_question"), bg=GRAPH_BG, fg="#facc15",
            font=(APP_FONT_FAMILY, 11, "bold")
        ).pack(pady=(0, 16))

        buttons = tk.Frame(dialog, bg=GRAPH_BG)
        buttons.pack()

        def cancel():
            dialog.grab_release()
            dialog.destroy()

        def confirm():
            self.counter.clear()
            self.data_dirty = True
            cancel()

        tk.Button(
            buttons, text=self.t("cancel"), command=cancel,
            bg="#263244", fg="#e2e8f0", activebackground="#334155",
            activeforeground="white", relief="flat", bd=0,
            font=(APP_FONT_FAMILY, 9), padx=18, pady=6, cursor="hand2"
        ).pack(side="left", padx=6)
        tk.Button(
            buttons, text=self.t("confirm_reset"), command=confirm,
            bg="#b91c1c", fg="white", activebackground="#991b1b",
            activeforeground="white", relief="flat", bd=0,
            font=(APP_FONT_FAMILY, 9, "bold"), padx=18, pady=6, cursor="hand2"
        ).pack(side="left", padx=6)

        dialog.protocol("WM_DELETE_WINDOW", cancel)
        self.root.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - 370) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 190) // 2
        dialog.geometry(f"370x190+{x}+{y}")
        dialog.grab_set()
        dialog.focus_set()

    def apply_average_visibility(self):
        for label in (self.run_average_label, self.reset_average_label, self.max_label):
            label.pack_forget()
        visible = []
        if self.show_run_average:
            visible.append(self.run_average_label)
        if self.show_reset_average:
            visible.append(self.reset_average_label)
        visible.append(self.max_label)
        for label in visible:
            label.pack(side="left", expand=True, fill="x")

    def open_key_settings(self):
        dialog = tk.Toplevel(self.root)
        dialog.title(self.t("settings"))
        dialog.geometry("430x500")
        dialog.resizable(False, False)
        dialog.configure(bg=GRAPH_BG)
        dialog.transient(self.root)
        dialog.attributes("-topmost", True)

        style = ttk.Style(dialog)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TNotebook", background=GRAPH_BG, borderwidth=0)
        style.configure("TNotebook.Tab", background="#263244", foreground="#cbd5e1",
                         padding=(14, 7), font=(APP_FONT_FAMILY, 9))
        style.map("TNotebook.Tab", background=[("selected", "#334155")],
                  foreground=[("selected", "white")])

        notebook = ttk.Notebook(dialog)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)
        general_page = tk.Frame(notebook, bg=GRAPH_BG)
        keys_page = tk.Frame(notebook, bg=GRAPH_BG)
        effects_page = tk.Frame(notebook, bg=GRAPH_BG)
        notebook.add(general_page, text=self.t("tab_general"))
        notebook.add(keys_page, text=self.t("tab_keys"))
        notebook.add(effects_page, text=self.t("tab_effects"))

        filter_var = tk.BooleanVar(value=self.counter.filter_enabled)
        run_average_var = tk.BooleanVar(value=self.show_run_average)
        reset_average_var = tk.BooleanVar(value=self.show_reset_average)
        edge_effect_var = tk.BooleanVar(value=self.enable_edge_effect)
        aura_var = tk.BooleanVar(value=self.enable_aura)
        shine_var = tk.BooleanVar(value=self.enable_number_glow)
        width_var = tk.StringVar(value=str(self.root.winfo_width()))
        height_var = tk.StringVar(value=str(self.root.winfo_height()))

        tk.Label(general_page, text=self.t("language"), bg=GRAPH_BG, fg="#e2e8f0",
                 font=(APP_FONT_FAMILY, 9, "bold"), anchor="w").pack(fill="x", padx=12, pady=(12, 3))
        language_var = tk.StringVar(value="한국어" if self.language == "ko" else "English")
        language_picker = ttk.Combobox(general_page, state="readonly", width=18,
                                       values=("한국어", "English"), textvariable=language_var)
        language_picker.pack(anchor="w", padx=12, pady=(0, 8))

        def change_language(_event=None):
            new_language = "ko" if language_var.get() == "한국어" else "en"
            if new_language == self.language:
                return
            self.counter.cancel_key_capture()
            self.set_language(new_language)
            dialog.destroy()
            self.open_key_settings()

        language_picker.bind("<<ComboboxSelected>>", change_language)

        tk.Label(keys_page, text=self.t("keys_heading"), bg=GRAPH_BG, fg="#e2e8f0",
                 font=(APP_FONT_FAMILY, 11, "bold"), anchor="w").pack(fill="x", padx=12, pady=(12, 4))
        tk.Label(keys_page, text=self.t("keys_examples"), bg=GRAPH_BG,
                 fg="#94a3b8", font=(APP_FONT_FAMILY, 8), anchor="w").pack(fill="x", padx=12)

        def apply_filter():
            self.counter.set_key_filter(filter_var.get(), self.selected_keys.keys())
            self.data_dirty = True

        tk.Checkbutton(
            keys_page, text=self.t("filter_keys"), variable=filter_var, command=apply_filter,
            bg=GRAPH_BG, fg="#e2e8f0", activebackground=GRAPH_BG,
            activeforeground="#e2e8f0", selectcolor="#263244",
            font=(APP_FONT_FAMILY, 9), anchor="w"
        ).pack(fill="x", padx=10, pady=(8, 8))

        entry_row = tk.Frame(keys_page, bg=GRAPH_BG)
        entry_row.pack(fill="x", padx=12)
        key_entry = tk.Entry(entry_row, bg="#1e293b", fg="#f8fafc",
                             insertbackground="#f8fafc", relief="flat", font=(APP_FONT_FAMILY, 10))
        key_entry.pack(side="left", fill="x", expand=True, ipady=5)
        error_label = tk.Label(keys_page, text="", bg=GRAPH_BG, fg="#fca5a5",
                               font=(APP_FONT_FAMILY, 8), anchor="w")
        error_label.pack(fill="x", padx=12, pady=(3, 2))

        key_list_frame = tk.Frame(keys_page, bg=GRAPH_BG)
        key_list_frame.pack(fill="both", expand=True, padx=12, pady=(2, 4))
        key_list = tk.Listbox(
            key_list_frame, selectmode=tk.EXTENDED, bg="#0f172a", fg="#e2e8f0",
            selectbackground="#2563eb", selectforeground="white",
            highlightthickness=0, relief="flat", font=(APP_FONT_FAMILY, 10), height=5
        )
        key_list.pack(side="left", fill="both", expand=True)
        key_scrollbar = tk.Scrollbar(key_list_frame, orient="vertical", command=key_list.yview)
        key_scrollbar.pack(side="right", fill="y")
        key_list.configure(yscrollcommand=key_scrollbar.set)

        def refresh_list():
            key_list.delete(0, tk.END)
            for label in sorted(self.selected_keys.values(), key=str.casefold):
                key_list.insert(tk.END, label)

        def add_key(_event=None):
            parsed = parse_key_name(key_entry.get())
            if parsed is None:
                error_label.configure(text=self.t("invalid_key"))
                return
            label, vk = parsed
            if vk in self.selected_keys:
                error_label.configure(text=self.t("duplicate_key"))
                return
            self.selected_keys[vk] = label
            self.data_dirty = True
            key_entry.delete(0, tk.END)
            error_label.configure(text="")
            refresh_list()
            apply_filter()
            key_entry.focus_set()

        def remove_keys():
            selected = set(key_list.get(index) for index in key_list.curselection())
            if not selected:
                return
            for vk, label in list(self.selected_keys.items()):
                if label in selected:
                    del self.selected_keys[vk]
            self.data_dirty = True
            error_label.configure(text="")
            refresh_list()
            apply_filter()

        def delete_selected_with_key(_event=None):
            remove_keys()
            return "break"

        key_list.bind("<Delete>", delete_selected_with_key)

        def start_key_capture():
            self.counter.begin_key_capture()
            capture_button.configure(text=self.t("capture_wait"))
            error_label.configure(text=self.t("capture_prompt"), fg="#93c5fd")
            dialog.after(25, poll_key_capture)

        def poll_key_capture():
            vk = self.counter.take_captured_key()
            if vk is None:
                if dialog.winfo_exists():
                    dialog.after(25, poll_key_capture)
                return
            label = key_name_from_vk(vk)
            key_entry.delete(0, tk.END)
            key_entry.insert(0, label)
            capture_button.configure(text=self.t("capture_button"))
            already_present = vk in self.selected_keys
            add_key()
            if not already_present and vk in self.selected_keys:
                error_label.configure(text=self.t("added_key", key=label), fg="#86efac")

        tk.Button(
            entry_row, text=self.t("add"), command=add_key,
            bg="#2563eb", fg="white", activebackground="#1d4ed8",
            activeforeground="white", relief="flat", bd=0,
            font=(APP_FONT_FAMILY, 9, "bold"), padx=12, pady=5, cursor="hand2"
        ).pack(side="left", padx=(7, 0))
        capture_button = tk.Button(
            entry_row, text=self.t("capture_button"), command=start_key_capture,
            bg="#263244", fg="#e2e8f0", activebackground="#334155",
            activeforeground="white", relief="flat", bd=0,
            font=(APP_FONT_FAMILY, 8), padx=9, pady=5, cursor="hand2"
        )
        capture_button.pack(side="left", padx=(5, 0))
        key_entry.bind("<Return>", add_key)
        tk.Button(
            keys_page, text=self.t("delete_selected"), command=remove_keys,
            bg="#7f1d1d", fg="#fee2e2", activebackground="#991b1b",
            activeforeground="white", relief="flat", bd=0,
            font=(APP_FONT_FAMILY, 9), padx=10, pady=5, cursor="hand2"
        ).pack(anchor="e", padx=12, pady=(0, 12))

        tk.Label(general_page, text=self.t("average_heading"), bg=GRAPH_BG, fg="#e2e8f0",
                 font=(APP_FONT_FAMILY, 9, "bold"), anchor="w").pack(fill="x", padx=12, pady=(5, 3))

        def apply_average_options():
            self.show_run_average = run_average_var.get()
            self.show_reset_average = reset_average_var.get()
            self.apply_average_visibility()
            self.data_dirty = True

        tk.Checkbutton(
            general_page, text=self.t("average_run_option"), variable=run_average_var,
            command=apply_average_options, bg=GRAPH_BG, fg="#e2e8f0",
            activebackground=GRAPH_BG, activeforeground="#e2e8f0", selectcolor="#263244",
            font=(APP_FONT_FAMILY, 9), anchor="w"
        ).pack(fill="x", padx=10, pady=3)
        tk.Checkbutton(
            general_page, text=self.t("average_reset_option"), variable=reset_average_var,
            command=apply_average_options, bg=GRAPH_BG, fg="#e2e8f0",
            activebackground=GRAPH_BG, activeforeground="#e2e8f0", selectcolor="#263244",
            font=(APP_FONT_FAMILY, 9), anchor="w"
        ).pack(fill="x", padx=10, pady=3)

        tk.Label(general_page, text=self.t("window_size"), bg=GRAPH_BG, fg="#e2e8f0",
                 font=(APP_FONT_FAMILY, 9, "bold"), anchor="w").pack(fill="x", padx=12, pady=(14, 3))
        size_row = tk.Frame(general_page, bg=GRAPH_BG)
        size_row.pack(fill="x", padx=12)
        tk.Label(size_row, text=self.t("width"), bg=GRAPH_BG, fg="#94a3b8",
                 font=(APP_FONT_FAMILY, 8)).pack(side="left")
        tk.Spinbox(size_row, from_=320, to=2560, increment=20, width=6,
                   textvariable=width_var, bg="#1e293b", fg="#f8fafc",
                   buttonbackground="#334155", insertbackground="#f8fafc",
                   relief="flat", font=(APP_FONT_FAMILY, 9)).pack(side="left", padx=(5, 12))
        tk.Label(size_row, text=self.t("height"), bg=GRAPH_BG, fg="#94a3b8",
                 font=(APP_FONT_FAMILY, 8)).pack(side="left")
        tk.Spinbox(size_row, from_=220, to=2160, increment=20, width=6,
                   textvariable=height_var, bg="#1e293b", fg="#f8fafc",
                   buttonbackground="#334155", insertbackground="#f8fafc",
                   relief="flat", font=(APP_FONT_FAMILY, 9)).pack(side="left", padx=(5, 10))

        def apply_window_size():
            try:
                width = int(width_var.get())
                height = int(height_var.get())
            except ValueError:
                messagebox.showerror(self.t("size_error_title"), self.t("size_error"), parent=dialog)
                return
            self.set_window_size(width, height)
            width_var.set(str(self.window_width))
            height_var.set(str(self.window_height))

        tk.Button(
            size_row, text=self.t("apply"), command=apply_window_size,
            bg="#2563eb", fg="white", activebackground="#1d4ed8",
            activeforeground="white", relief="flat", bd=0,
            font=(APP_FONT_FAMILY, 8, "bold"), padx=8, pady=4, cursor="hand2"
        ).pack(side="right")

        def import_data():
            previous_language = self.language
            if self.import_data_file(dialog):
                if self.language != previous_language:
                    self.counter.cancel_key_capture()
                    dialog.destroy()
                    self.open_key_settings()
                    return
                filter_var.set(self.counter.filter_enabled)
                run_average_var.set(self.show_run_average)
                reset_average_var.set(self.show_reset_average)
                edge_effect_var.set(self.enable_edge_effect)
                aura_var.set(self.enable_aura)
                shine_var.set(self.enable_number_glow)
                width_var.set(str(self.window_width))
                height_var.set(str(self.window_height))
                self.apply_average_visibility()
                self.root.geometry(f"{self.window_width}x{self.window_height}")
                refresh_list()

        file_row = tk.Frame(general_page, bg=GRAPH_BG)
        file_row.pack(fill="x", padx=12, pady=(22, 12))
        tk.Button(
            file_row, text=self.t("file_import"), command=import_data,
            bg="#263244", fg="#e2e8f0", activebackground="#334155",
            activeforeground="white", relief="flat", bd=0,
            font=(APP_FONT_FAMILY, 8), padx=9, pady=5, cursor="hand2"
        ).pack(side="left")
        tk.Button(
            file_row, text=self.t("file_export"), command=lambda: self.export_data_file(dialog),
            bg="#263244", fg="#e2e8f0", activebackground="#334155",
            activeforeground="white", relief="flat", bd=0,
            font=(APP_FONT_FAMILY, 8), padx=9, pady=5, cursor="hand2"
        ).pack(side="right")

        tk.Label(effects_page, text=self.t("effect_heading"), bg=GRAPH_BG, fg="#e2e8f0",
                 font=(APP_FONT_FAMILY, 11, "bold"), anchor="w").pack(fill="x", padx=12, pady=(14, 8))
        tk.Label(effects_page, text=self.t("effect_description"), bg=GRAPH_BG,
                 fg="#94a3b8", font=(APP_FONT_FAMILY, 8), anchor="w").pack(fill="x", padx=12, pady=(0, 8))

        def apply_effect_options():
            self.enable_edge_effect = edge_effect_var.get()
            self.enable_aura = aura_var.get()
            self.enable_number_glow = shine_var.get()
            self.data_dirty = True

        tk.Checkbutton(
            effects_page, text=self.t("edge_effect"), variable=edge_effect_var,
            command=apply_effect_options, bg=GRAPH_BG, fg="#e2e8f0",
            activebackground=GRAPH_BG, activeforeground="#e2e8f0", selectcolor="#263244",
            font=(APP_FONT_FAMILY, 9), anchor="w"
        ).pack(fill="x", padx=10, pady=5)
        tk.Checkbutton(
            effects_page, text=self.t("aura_effect"), variable=aura_var,
            command=apply_effect_options, bg=GRAPH_BG, fg="#e2e8f0",
            activebackground=GRAPH_BG, activeforeground="#e2e8f0", selectcolor="#263244",
            font=(APP_FONT_FAMILY, 9), anchor="w"
        ).pack(fill="x", padx=10, pady=5)
        tk.Checkbutton(
            effects_page, text=self.t("number_glow"), variable=shine_var,
            command=apply_effect_options, bg=GRAPH_BG, fg="#e2e8f0",
            activebackground=GRAPH_BG, activeforeground="#e2e8f0", selectcolor="#263244",
            font=(APP_FONT_FAMILY, 9), anchor="w"
        ).pack(fill="x", padx=10, pady=5)
        tk.Label(effects_page, text=self.t("aura_speed"),
                 bg=GRAPH_BG, fg="#94a3b8", font=(APP_FONT_FAMILY, 8),
                 anchor="w", justify="left", wraplength=360).pack(
                     fill="x", padx=12, pady=(5, 0))
        tk.Label(effects_page, text=self.t("shine_speed"),
                 bg=GRAPH_BG, fg="#94a3b8", font=(APP_FONT_FAMILY, 8),
                 anchor="w", justify="left", wraplength=360).pack(
                     fill="x", padx=12, pady=(3, 0))

        refresh_list()
        key_entry.focus_set()
        def close_settings():
            self.counter.cancel_key_capture()
            dialog.destroy()

        dialog.protocol("WM_DELETE_WINDOW", close_settings)
        dialog.grab_set()
        dialog.focus_set()

    def update_view(self):
        events, now, total, run_average, reset_average, maximum = self.counter.snapshot()
        if total != self.last_seen_total:
            self.last_seen_total = total
            self.data_dirty = True
        if self.paused:
            current = 0
            series = self.make_series(events, now, paused=True)
        else:
            current = sum(1 for stamp in events if now - 1.0 < stamp <= now)
            series = self.make_series(events, now)

        aura_elapsed = max(0.0, now - self.aura_last_update)
        aura_target = 1.0 if self.enable_aura and current > 40 else 0.0
        aura_fade_step = min(1.0, aura_elapsed / 0.3)
        if self.aura_visibility < aura_target:
            self.aura_visibility = min(aura_target, self.aura_visibility + aura_fade_step)
        elif self.aura_visibility > aura_target:
            self.aura_visibility = max(aura_target, self.aura_visibility - aura_fade_step)
        if self.enable_number_glow and current >= 50:
            shine_speed_multiplier = 1.5 ** ((current - 50) / 10)
            self.shine_phase = (self.shine_phase + aura_elapsed * (2 * math.pi / 1.5) * shine_speed_multiplier) % (2 * math.pi)
        self.aura_last_update = now

        self.draw_kps_number(current)
        self.run_average_label.configure(text=self.t("run_average", value=run_average))
        self.reset_average_label.configure(text=self.t("reset_average", value=reset_average))
        self.max_label.configure(text=self.t("max_average", value=maximum))
        self.total_counter.set_value(total)
        self.update_local_glow(current)
        self.draw_chart(series, now, current, aura_elapsed)
        self.root.after(POLL_MS, self.update_view)

    def make_persisted_data(self):
        return {
            "version": 1,
            "stats": self.counter.persistence_state(),
            "filter_enabled": bool(self.counter.filter_enabled),
            "selected_keys": sorted(self.selected_keys.values(), key=str.casefold),
            "display_settings": {
                "run_average": self.show_run_average,
                "reset_average": self.show_reset_average,
                "window_width": self.window_width,
                "window_height": self.window_height,
                "edge_effect": self.enable_edge_effect,
                "aura": self.enable_aura,
                "number_glow": self.enable_number_glow,
                "language": self.language,
            },
        }

    def write_data_file(self, path):
        path = os.path.abspath(path)
        temporary_path = path + ".tmp"
        with open(temporary_path, "w", encoding="utf-8") as data_file:
            json.dump(self.make_persisted_data(), data_file, ensure_ascii=False, indent=2)
        os.replace(temporary_path, path)
        return path

    def load_data_file(self, path, quiet=False):
        if not os.path.isfile(path):
            return False
        try:
            with open(path, "r", encoding="utf-8") as data_file:
                data = json.load(data_file)
            if not isinstance(data, dict) or data.get("version") != 1:
                raise ValueError(self.t("bad_file"))
            stats = data.get("stats", {})
            if not isinstance(stats, dict):
                raise ValueError(self.t("bad_stats"))
            keys = {}
            for item in data.get("selected_keys", []):
                parsed = parse_key_name(str(item))
                if parsed:
                    label, vk = parsed
                    keys[vk] = label
            display_settings = data.get("display_settings", {})
            if isinstance(display_settings, dict):
                self.show_run_average = bool(display_settings.get("run_average", self.show_run_average))
                self.show_reset_average = bool(display_settings.get("reset_average", self.show_reset_average))
                self.window_width = max(320, min(2560, int(display_settings.get("window_width", self.window_width))))
                self.window_height = max(220, min(2160, int(display_settings.get("window_height", self.window_height))))
                self.enable_edge_effect = bool(display_settings.get("edge_effect", self.enable_edge_effect))
                self.enable_aura = bool(display_settings.get("aura", self.enable_aura))
                self.enable_number_glow = bool(display_settings.get("number_glow", self.enable_number_glow))
                language = display_settings.get("language", self.language)
                self.language = language if language in TEXTS else "ko"
            self.counter.restore_state(stats)
            self.selected_keys = keys
            self.counter.set_key_filter(bool(data.get("filter_enabled", False)), keys.keys())
            self.last_seen_total = self.counter.total_count
            self.data_dirty = False
            self.last_saved_at = time.monotonic()
            return True
        except (OSError, ValueError, TypeError, json.JSONDecodeError) as error:
            if not quiet:
                messagebox.showerror(self.t("load_failed"), str(error), parent=self.root)
            return False

    def export_data_file(self, parent):
        path = filedialog.asksaveasfilename(
            parent=parent, title=self.t("save_data_title"), defaultextension=".json",
            initialfile="rhythm_ips_data.json",
            filetypes=[(self.t("json_files"), "*.json"), (self.t("all_files"), "*.*")]
        )
        if not path:
            return
        try:
            self.write_data_file(path)
            messagebox.showinfo(self.t("saved"), self.t("saved_message"), parent=parent)
        except OSError as error:
            messagebox.showerror(self.t("save_failed"), str(error), parent=parent)

    def import_data_file(self, parent):
        path = filedialog.askopenfilename(
            parent=parent, title=self.t("load_data_title"),
            filetypes=[(self.t("json_files"), "*.json"), (self.t("all_files"), "*.*")]
        )
        if not path:
            return False
        if self.load_data_file(path):
            self.data_dirty = True
            messagebox.showinfo(self.t("loaded"), self.t("loaded_message"), parent=parent)
            return True
        return False

    def autosave(self):
        now = time.monotonic()
        if self.data_dirty or now - self.last_saved_at >= 30:
            try:
                self.write_data_file(self.data_path)
                self.data_dirty = False
                self.last_saved_at = now
                self.last_seen_total = self.counter.total_count
            except OSError:
                pass
        self.root.after(AUTOSAVE_MS, self.autosave)

    def close(self):
        try:
            self.write_data_file(self.data_path)
        except OSError:
            pass
        self.root.destroy()

    def animate_counter(self):
        self.total_counter.animate()
        self.root.after(16, self.animate_counter)

    def update_local_glow(self, kps):
        if not self.enable_edge_effect or kps < 30:
            strength = 0.0
        else:
            progress = min(1.0, max(0.0, (kps - 30) / 30.0))
            eased_progress = progress * progress * (3 - 2 * progress)
            strength = 0.88 * eased_progress
        base = (17, 24, 39)
        blue = (0, 90, 255)
        tint = tuple(round(a + (b - a) * strength) for a, b in zip(base, blue))
        color = rgb_hex(tint)
        # The glow is clipped to this app window; it never covers the game/screen.
        self.root.configure(bg=color)
        self.shell.configure(bg=color, highlightbackground=color, highlightcolor=color)

    def make_series(self, events, now, paused=False):
        """Sample rolling one-second KPS windows on a fixed half-second time grid."""
        first_tick = math.ceil((now - HISTORY_SECONDS) / GRAPH_SAMPLE_SECONDS)
        last_tick = math.floor(now / GRAPH_SAMPLE_SECONDS)
        samples = []
        for tick in range(first_tick, last_tick + 1):
            sample_time = tick * GRAPH_SAMPLE_SECONDS
            if paused:
                value = 0
            else:
                end = bisect.bisect_right(events, sample_time)
                start = bisect.bisect_right(events, sample_time - 1.0)
                value = end - start
            samples.append((sample_time, value))

        # Pin the newest point to the current time so the trace reaches the right edge.
        if paused:
            current_value = 0
        else:
            end = bisect.bisect_right(events, now)
            start = bisect.bisect_right(events, now - 1.0)
            current_value = end - start
        if not samples or now - samples[-1][0] > 0.02:
            samples.append((now, current_value))
        else:
            samples[-1] = (now, current_value)
        return samples

    def draw_chart(self, series, now, current_kps, aura_elapsed=0.0):
        c = self.chart
        c.delete("all")
        width = max(c.winfo_width(), 100)
        height = max(c.winfo_height(), 70)
        # Conventional time-series plot: seconds on X, inputs per second on Y.
        left, right, top, bottom = 34, width - 7, 8, height - 23
        plot_w = max(1, right - left)
        plot_h = max(1, bottom - top)
        values = [value for _, value in series]
        max_value = max(5, max(values, default=0))
        y_max = int(math.ceil(max_value / 5) * 5)

        self.draw_aura(left, right, top, bottom, current_kps, aura_elapsed)

        for tick in range(5):
            ratio = tick / 4
            y = bottom - ratio * plot_h
            label = int(round(ratio * y_max))
            c.create_line(left, y, right, y, fill="#263449", width=1)
            c.create_text(left - 5, y, text=str(label), anchor="e", fill="#64748b", font=(APP_FONT_FAMILY, 7))

        c.create_line(left, bottom, right, bottom, fill="#475569", width=1)
        points = []
        window_start = now - HISTORY_SECONDS
        for sample_time, value in series:
            progress = (sample_time - window_start) / HISTORY_SECONDS
            x = left + min(1.0, max(0.0, progress)) * plot_w
            y = bottom - (min(value, y_max) / y_max) * plot_h
            points.append((sample_time, x, y, value))

        bg_rgb = tuple(int(GRAPH_BG[i:i + 2], 16) for i in (1, 3, 5))

        # Fade the oldest four seconds into the background so samples leaving the
        # left edge do not appear to vanish at a hard boundary. Catmull-Rom
        # interpolation adds intermediate vector points between 0.5s samples.
        for index in range(len(points) - 1):
            previous = points[index]
            point = points[index + 1]
            segment_time = (previous[0] + point[0]) / 2
            age_in_window = segment_time - window_start
            fade = min(1.0, max(0.0, age_in_window / GRAPH_FADE_SECONDS))
            fade = fade * fade * (3 - 2 * fade)
            line_rgb = kps_color((previous[3] + point[3]) / 2)
            faded_rgb = tuple(round(bg + (line - bg) * fade)
                              for bg, line in zip(bg_rgb, line_rgb))
            p0 = points[max(0, index - 1)]
            p3 = points[min(len(points) - 1, index + 2)]
            curve = []
            for step in range(7):
                t = step / 6
                t2, t3 = t * t, t * t * t
                for coord in (1, 2):
                    value = 0.5 * (
                        2 * previous[coord]
                        + (-p0[coord] + point[coord]) * t
                        + (2 * p0[coord] - 5 * previous[coord] + 4 * point[coord] - p3[coord]) * t2
                        + (-p0[coord] + 3 * previous[coord] - 3 * point[coord] + p3[coord]) * t3
                    )
                    if coord == 1:
                        value = min(right, max(left, value))
                    else:
                        value = min(bottom, max(top, value))
                    curve.append(value)
            c.create_line(*curve, fill=rgb_hex(faded_rgb), width=2.5,
                          capstyle=tk.ROUND, joinstyle=tk.ROUND)

        if points:
            marker = points[-1]
            c.create_oval(marker[1] - 3, marker[2] - 3, marker[1] + 3, marker[2] + 3,
                          fill=rgb_hex(kps_color(marker[3])), outline="")

        c.create_text(left, height - 3, text=self.t("chart_30_ago"), anchor="sw", fill="#64748b", font=(APP_FONT_FAMILY, 7))
        c.create_text(left + plot_w / 2, height - 3, text=self.t("chart_15_ago"), anchor="s", fill="#64748b", font=(APP_FONT_FAMILY, 7))
        c.create_text(right, height - 3, text=self.t("chart_now"), anchor="se", fill="#64748b", font=(APP_FONT_FAMILY, 7))

    def draw_aura(self, left, right, top, bottom, current_kps, elapsed):
        c = self.chart
        plot_width = right - left
        plot_height = bottom - top
        intensity = min(0.82, 0.34 + (max(40, current_kps) - 40) * 0.008)
        rise_height = plot_height * min(0.92, 0.48 + (max(40, current_kps) - 40) * 0.008)
        base = tuple(int(GRAPH_BG[i:i + 2], 16) for i in (1, 3, 5))
        particle_count = max(24, min(72, int(plot_width / 9)))
        while len(self.aura_particles) < particle_count:
            self.aura_particles.append({
                "x": random.random(),
                "progress": random.random(),
                "speed": random.uniform(0.20, 0.38),
                "size": random.uniform(0.9, 1.9),
            })
        if len(self.aura_particles) > particle_count:
            del self.aura_particles[particle_count:]

        # Keep each particle's own position and speed to avoid a synchronized loop.
        speed_scale = (1.6 + max(0, current_kps - 40) * 0.20) / 1.6
        frame_step = min(0.1, max(0.0, elapsed))
        for particle_state in self.aura_particles:
            particle_state["progress"] += particle_state["speed"] * speed_scale * frame_step
            if particle_state["progress"] >= 1.0:
                particle_state["progress"] -= 1.0
                particle_state["x"] = random.random()
                particle_state["speed"] = random.uniform(0.20, 0.38)
                particle_state["size"] = random.uniform(0.9, 1.9)

        if self.aura_visibility <= 0.005:
            return

        for particle_state in self.aura_particles:
            progress = particle_state["progress"]
            edge_fade = min(1.0, progress / 0.12, (1.0 - progress) / 0.12)
            if edge_fade <= 0.0:
                continue

            # X stays fixed for each ascent: particles travel vertically only.
            x = left + particle_state["x"] * plot_width
            y = bottom - progress * rise_height
            radius = particle_state["size"] * (0.72 + edge_fade * 0.45)
            brightness = intensity * self.aura_visibility * edge_fade

            # Tk has no alpha channel for canvas items, so blend blue into the chart color.
            halo = rgb_hex(tuple(round(a + (b - a) * brightness * 0.38)
                                 for a, b in zip(base, (0, 91, 255))))
            particle = rgb_hex(tuple(round(a + (b - a) * brightness)
                                     for a, b in zip(base, (75, 177, 255))))
            core = rgb_hex(tuple(round(a + (b - a) * min(1.0, brightness * 1.45))
                                 for a, b in zip(base, (205, 239, 255))))

            # The tail stays below the particle, reinforcing its bottom-to-top movement.
            tail_length = 3.0 + progress * 4.5
            c.create_line(x, y + tail_length, x, y + radius,
                          fill=halo, width=max(1.0, radius * 0.8), capstyle=tk.ROUND)
            c.create_oval(x - radius * 2.4, y - radius * 2.4,
                          x + radius * 2.4, y + radius * 2.4,
                          fill=halo, outline="")
            c.create_oval(x - radius, y - radius, x + radius, y + radius,
                          fill=particle, outline="")
            if radius > 1.2:
                core_radius = radius * 0.38
                c.create_oval(x - core_radius, y - core_radius,
                              x + core_radius, y + core_radius,
                              fill=core, outline="")

    def draw_kps_number(self, kps):
        canvas = self.rate_label
        canvas.delete("all")
        digits = str(kps)
        widths = [self.kps_font.measure(character) for character in digits]
        total_width = sum(widths)
        canvas.configure(width=total_width + 16, height=50)
        core_color = rgb_hex(kps_color(kps))
        shining = self.enable_number_glow and kps >= 50

        progress = (self.shine_phase / (2 * math.pi)) % 1.0
        band_width = max(22.0, total_width * 0.72)
        sweep_center = -band_width + progress * (total_width + 2 * band_width)
        x = 8.0
        center_y = 25.0

        for character, char_width in zip(digits, widths):
            center_x = x + char_width / 2
            if shining:
                distance = abs(center_x - sweep_center)
                brightness = max(0.0, 1.0 - distance / band_width)
                brightness = brightness * brightness * (3 - 2 * brightness)
                gray = (80, 94, 112)
                white = (248, 250, 255)
                glow_rgb = tuple(round(a + (b - a) * brightness) for a, b in zip(gray, white))
                glow_color = rgb_hex(glow_rgb)
                outer_offsets = [(-2.3, 0), (2.3, 0), (0, -2.3), (0, 2.3),
                                 (-1.7, -1.7), (1.7, -1.7), (-1.7, 1.7), (1.7, 1.7)]
                inner_offsets = [(-1.0, 0), (1.0, 0), (0, -1.0), (0, 1.0)]
                for dx, dy in outer_offsets:
                    canvas.create_text(center_x + dx, center_y + dy, text=character,
                                       fill="#334155", font=self.kps_font)
                for dx, dy in inner_offsets:
                    canvas.create_text(center_x + dx, center_y + dy, text=character,
                                       fill=glow_color, font=self.kps_font)

            canvas.create_text(center_x, center_y, text=character,
                               fill=core_color, font=self.kps_font)
            x += char_width


if __name__ == "__main__":
    if not hasattr(ctypes, "windll"):
        raise SystemExit("이 프로그램은 Windows에서 실행할 수 있습니다.")
    enable_dpi_awareness()
    register_private_font()
    root = tk.Tk()
    available_fonts = set(tkfont.families(root))
    kopub_fonts = [
        family for family in available_fonts
        if "kopubworld" in family.casefold()
        and ("dotum" in family.casefold() or "돋움" in family)
        and not family.startswith("@")
    ]
    matching_font = next((family for family in kopub_fonts if "bold" in family.casefold()), None)
    if matching_font:
        APP_FONT_FAMILY = matching_font
    else:
        APP_FONT_FAMILY = "Segoe UI"
    Overlay(root)
    root.mainloop()
