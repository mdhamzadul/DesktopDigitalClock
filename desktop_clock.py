import tkinter as tk
from tkinter import Menu, colorchooser, messagebox
import time
import os
import sys
import json
import threading
import ctypes
import webbrowser
import tempfile
import subprocess
import urllib.request
import urllib.error
from PIL import Image, ImageDraw, ImageFont
import pystray

APP_VERSION = "1.5.0"
DEFAULT_TEXT_COLOR = "#0891B2"
LINKEDIN_URL = "https://www.linkedin.com/in/md-hamzadul-islam-29b1691b5/"
GITHUB_REPO = "mdhamzadul/DesktopDigitalClock"
GITHUB_URL = f"https://github.com/{GITHUB_REPO}"
GITHUB_RELEASES_API = f"https://api.github.com/repos/{GITHUB_REPO}/releases"
GITHUB_LATEST_API = f"{GITHUB_RELEASES_API}/latest"
UPDATE_CHECK_INTERVAL_SECONDS = 7 * 24 * 3600  # Check once a week (7 days)

# Semantic Design Tokens (CSS-variable style) for adaptive Light, Dark, and Card themes
THEME_TOKENS = {
    "dark": {
        "surface": "#101216",
        "chroma": "#101216",
        "text_primary": "#FFFFFF",
        "text_secondary": "#F1F5F9",
        "grip_muted": "#64748B",
        "border": "#101216",
        "border_width": 0,
        "alpha": 1.0,
    },
    "light": {
        "surface": "#FFFFFF",
        "chroma": "#FFFFFF",
        "text_primary": "#111827",
        "text_secondary": "#1E293B",
        "grip_muted": "#64748B",
        "border": "#FFFFFF",
        "border_width": 0,
        "alpha": 1.0,
    },
    "card": {
        "surface": "#151722",
        "chroma": "#000001",
        "text_primary": "#FFFFFF",
        "text_secondary": "#D8DCE5",
        "grip_muted": "#4E5569",
        "border": "#2A2F40",
        "border_width": 1,
        "alpha": 0.92,
    },
}

def parse_version(version_str):
    """Convert version tag like 'v1.4.0' to comparable tuple (1, 4, 0)."""
    cleaned = str(version_str).strip().lstrip("vV")
    parts = []
    for part in cleaned.split("."):
        digits = "".join(ch for ch in part if ch.isdigit())
        parts.append(int(digits) if digits else 0)
    return tuple(parts)

# Windows API constants
GWL_EXSTYLE = -20
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_APPWINDOW = 0x00040000
WS_EX_LAYERED = 0x00080000
ULW_ALPHA = 0x00000002
AC_SRC_OVER = 0x00
AC_SRC_ALPHA = 0x01
DIB_RGB_COLORS = 0
BI_RGB = 0
ERROR_ALREADY_EXISTS = 183
REG_RUN_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
REG_RUN_NAME = "DesktopDigitalClock_AsR"

FONT_FILES = {
    "Segoe UI": ("segoeuib.ttf", "segoeui.ttf"),
    "Consolas": ("consolab.ttf", "consola.ttf"),
    "Bahnschrift": ("bahnschrift.ttf", "bahnschrift.ttf"),
    "Arial": ("arialbd.ttf", "arial.ttf"),
}


class POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]


class SIZE(ctypes.Structure):
    _fields_ = [("cx", ctypes.c_long), ("cy", ctypes.c_long)]


class BLENDFUNCTION(ctypes.Structure):
    _fields_ = [
        ("BlendOp", ctypes.c_ubyte),
        ("BlendFlags", ctypes.c_ubyte),
        ("SourceConstantAlpha", ctypes.c_ubyte),
        ("AlphaFormat", ctypes.c_ubyte),
    ]


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", ctypes.c_uint32),
        ("biWidth", ctypes.c_int32),
        ("biHeight", ctypes.c_int32),
        ("biPlanes", ctypes.c_uint16),
        ("biBitCount", ctypes.c_uint16),
        ("biCompression", ctypes.c_uint32),
        ("biSizeImage", ctypes.c_uint32),
        ("biXPelsPerMeter", ctypes.c_int32),
        ("biYPelsPerMeter", ctypes.c_int32),
        ("biClrUsed", ctypes.c_uint32),
        ("biClrImportant", ctypes.c_uint32),
    ]


def hex_to_rgb(hex_color):
    h = str(hex_color).lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    try:
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    except Exception:
        return (8, 145, 178)


def load_pil_font(family, px_size, bold=False):
    pair = FONT_FILES.get(family, FONT_FILES["Segoe UI"])
    fname = pair[0] if bold else pair[1]
    fonts_dir = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
    path = os.path.join(fonts_dir, fname)
    try:
        return ImageFont.truetype(path, max(8, int(px_size)))
    except Exception:
        try:
            return ImageFont.truetype(os.path.join(fonts_dir, "segoeui.ttf"), max(8, int(px_size)))
        except Exception:
            return ImageFont.load_default()

def resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)

def setup_layered_toolwindow(window):
    """Configure window as a layered toolwindow (no taskbar icon, supports per-pixel alpha)."""
    try:
        window.update_idletasks()
        user32 = ctypes.windll.user32
        try:
            hwnd = int(window.wm_frame(), 16)
        except Exception:
            hwnd = user32.GetParent(window.winfo_id())
            if not hwnd:
                hwnd = window.winfo_id()

        style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        style = (style | WS_EX_TOOLWINDOW | WS_EX_LAYERED) & ~WS_EX_APPWINDOW
        user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)

        SWP_NOSIZE = 0x0001
        SWP_NOMOVE = 0x0002
        SWP_NOZORDER = 0x0004
        SWP_FRAMECHANGED = 0x0020
        user32.SetWindowPos(hwnd, 0, 0, 0, 0, 0, SWP_NOSIZE | SWP_NOMOVE | SWP_NOZORDER | SWP_FRAMECHANGED)
        return hwnd
    except Exception:
        return None


def remove_from_taskbar(window):
    """Guarantees the window will never appear on the Windows Taskbar."""
    try:
        window.update_idletasks()
        user32 = ctypes.windll.user32
        try:
            hwnd = int(window.wm_frame(), 16)
        except Exception:
            hwnd = user32.GetParent(window.winfo_id())
            if not hwnd:
                hwnd = window.winfo_id()

        style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        style = (style | WS_EX_TOOLWINDOW) & ~WS_EX_APPWINDOW
        user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)

        SWP_NOSIZE = 0x0001
        SWP_NOMOVE = 0x0002
        SWP_NOZORDER = 0x0004
        SWP_FRAMECHANGED = 0x0020
        user32.SetWindowPos(hwnd, 0, 0, 0, 0, 0, SWP_NOSIZE | SWP_NOMOVE | SWP_NOZORDER | SWP_FRAMECHANGED)
    except Exception:
        pass

class DesktopDigitalClock:
    def __init__(self, master):
        self.master = master  # Hidden base Tk window
        
        # Window attributes: frameless, floating toplevel, always on top
        self.root = tk.Toplevel(self.master)
        self.root.title("Desktop Digital Clock")
        self.root.overrideredirect(True)
        
        # System Tray icon path
        self.ico_path = resource_path("clock.ico")
        
        # Base dimensions and typography
        self.base_time_size = 44
        self.base_date_size = 12
        self.base_pad_x = 18
        self.base_pad_y = 8
        self.min_scale = 0.45
        self.max_scale = 2.4
        
        # Default Settings
        self.scale = 0.45
        self.text_color = DEFAULT_TEXT_COLOR
        self.font_family = "Segoe UI" # Default Font
        self.is_24hr = False
        self.show_seconds = True      # Show/Hide seconds
        self.is_locked = False        # Lock position toggle
        self.always_on_top = True
        self.bg_mode = "transparent_light"
        self.saved_x = 1740
        self.saved_y = 974
        self.is_visible = True
        self.last_update_check = 0
        self._update_checking = False
        
        # Load user configuration if previously saved
        self.config_dir = os.path.join(
            os.environ.get("LOCALAPPDATA", os.path.expanduser("~")),
            "DesktopDigitalClock_AsR"
        )
        self.config_file = os.path.join(self.config_dir, "clock_config.json")
        self.load_config()

        self.root.attributes("-topmost", self.always_on_top)
        self.root.configure(bg="#000000")

        # Layered Per-Pixel Alpha state (eliminates all font-edge color fringing)
        self._hwnd = None
        self._hovering = False
        self._resizing = False
        self._offset_x = 0
        self._offset_y = 0
        self._win_w = 220
        self._win_h = 80
        self._last_time_str = ""
        self._last_date_str = ""
        try:
            self._dpi = self.root.winfo_fpixels("1i")
        except Exception:
            self._dpi = 96.0

        # Mouse & Hover Bindings directly on the layered window
        self.root.bind("<ButtonPress-1>", self.on_left_press)
        self.root.bind("<B1-Motion>", self.on_left_drag)
        self.root.bind("<ButtonRelease-1>", self.on_left_release)
        self.root.bind("<Motion>", self.on_mouse_motion)
        self.root.bind("<Button-3>", self.show_context_menu)
        self.root.bind("<Double-Button-1>", self.on_double_click)
        self.root.bind("<Enter>", self.show_grip)
        self.root.bind("<Leave>", self.hide_grip)

        # Global Keyboard Shortcuts
        self.root.bind("<Control-plus>", lambda e: self.change_scale(0.1))
        self.root.bind("<Control-equal>", lambda e: self.change_scale(0.1))
        self.root.bind("<Control-minus>", lambda e: self.change_scale(-0.1))
        self.root.bind("<Control-0>", lambda e: self.set_scale(1.0))

        # Initial positioning & layered toolwindow setup
        self.apply_position()
        self._hwnd = setup_layered_toolwindow(self.root)
        self._update_time_loop()

        # Start System Tray Icon
        self.tray_icon = None
        self.start_system_tray()

        # Check GitHub for updates once a week in the background
        self.master.after(8000, self._weekly_update_check)

    # --- Double Click Action ---
    def on_double_click(self, event=None):
        """Open Windows Clock/Alarms application on double click, or fallback to toggle format."""
        try:
            os.startfile("ms-clock:")
        except Exception:
            self.toggle_format()

    # --- Windows Autostart (Run on Startup) ---
    def is_autostart_enabled(self):
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_RUN_PATH, 0, winreg.KEY_READ) as key:
                val, _ = winreg.QueryValueEx(key, REG_RUN_NAME)
                return bool(val)
        except Exception:
            return False

    def toggle_autostart(self):
        import winreg
        try:
            if self.is_autostart_enabled():
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_RUN_PATH, 0, winreg.KEY_SET_VALUE) as key:
                    winreg.DeleteValue(key, REG_RUN_NAME)
            else:
                if getattr(sys, 'frozen', False):
                    cmd = f'"{sys.executable}"'
                else:
                    script_path = os.path.abspath(__file__)
                    python_exe = sys.executable
                    pythonw = os.path.join(os.path.dirname(python_exe), "pythonw.exe")
                    if os.path.exists(pythonw):
                        cmd = f'"{pythonw}" "{script_path}"'
                    else:
                        cmd = f'"{python_exe}" "{script_path}"'
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_RUN_PATH, 0, winreg.KEY_SET_VALUE) as key:
                    winreg.SetValueEx(key, REG_RUN_NAME, 0, winreg.REG_SZ, cmd)
        except Exception:
            pass

    # --- Lock Position ---
    def toggle_lock_position(self):
        self.is_locked = not self.is_locked
        self.root.config(cursor="arrow" if self.is_locked else "fleur")
        self.render_clock(force=True)
        self.save_config()

    # --- Toggle Seconds ---
    def toggle_seconds(self):
        self.show_seconds = not self.show_seconds
        self.render_clock(force=True)
        self.save_config()

    # --- Font Family Selection ---
    def set_font_family(self, font_name):
        self.font_family = font_name
        self.set_scale(self.scale, save=True)

    # --- System Tray Integration ---
    def create_tray_menu(self):
        return pystray.Menu(
            pystray.MenuItem("Desktop Digital Clock by Hamza", lambda icon, item: None, enabled=False),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Show / Hide Clock", self.toggle_visibility_from_tray, default=True),
            pystray.MenuItem(lambda text: "✓ 24h Format" if self.is_24hr else "12h Format (AM/PM)", lambda icon, item: self.master.after(0, self.toggle_format)),
            pystray.MenuItem(lambda text: "✓ Show Seconds" if self.show_seconds else "Show Seconds", lambda icon, item: self.master.after(0, self.toggle_seconds)),
            pystray.MenuItem(lambda text: "🔒 Lock Position" if self.is_locked else "Lock Position", lambda icon, item: self.master.after(0, self.toggle_lock_position)),
            pystray.MenuItem(lambda text: "✓ Start with Windows" if self.is_autostart_enabled() else "Start with Windows", lambda icon, item: self.master.after(0, self.toggle_autostart)),
            pystray.MenuItem("Default Color (#0891B2)", lambda icon, item: self.master.after(0, self.reset_default_color)),
            pystray.MenuItem("Change Color", lambda icon, item: self.master.after(0, self.pick_color)),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Check for Updates", lambda icon, item: self.master.after(0, lambda: self.check_for_updates(silent=False))),
            pystray.MenuItem("About", lambda icon, item: self.master.after(0, self.show_about)),
            pystray.MenuItem("Exit Clock", self.exit_from_tray)
        )

    def start_system_tray(self):
        try:
            if os.path.exists(self.ico_path):
                img = Image.open(self.ico_path)
            else:
                img = Image.new("RGBA", (32, 32), (0, 255, 204, 255))

            self.tray_icon = pystray.Icon(
                "DesktopDigitalClock_AsR",
                img,
                "Desktop Digital Clock by Hamza",
                menu=self.create_tray_menu()
            )
            threading.Thread(target=self.tray_icon.run, daemon=True).start()
        except Exception:
            pass

    def toggle_visibility_from_tray(self, icon=None, item=None):
        if self.is_visible:
            self.master.after(0, self.hide_clock)
        else:
            self.master.after(0, self.show_clock)

    def show_clock(self):
        self.root.deiconify()
        self.root.attributes("-topmost", self.always_on_top)
        self._hwnd = setup_layered_toolwindow(self.root)
        self.render_clock(force=True)
        self.is_visible = True

    def hide_clock(self):
        self.root.withdraw()
        self.is_visible = False

    def exit_from_tray(self, icon=None, item=None):
        if self.tray_icon:
            try:
                self.tray_icon.stop()
            except Exception:
                pass
        self.master.after(0, self.master.destroy)

    def exit_app(self):
        if self.tray_icon:
            try:
                self.tray_icon.stop()
            except Exception:
                pass
        self.master.destroy()

    # --- Hover-only Grip Logic ---
    def _in_grip_zone(self, x, y):
        if self.is_locked:
            return False
        return x >= self._win_w - 22 and y >= self._win_h - 22

    def show_grip(self, event=None):
        if self.is_locked or self._hovering:
            return
        self._hovering = True
        self.render_clock(force=True)

    def hide_grip(self, event=None):
        if not self._hovering:
            return
        self._hovering = False
        self.render_clock(force=True)

    def on_mouse_motion(self, event):
        if self.is_locked:
            self.root.config(cursor="arrow")
        elif self._in_grip_zone(event.x, event.y):
            self.root.config(cursor="size_nw_se")
        else:
            self.root.config(cursor="fleur")

    # --- Per-Pixel Alpha Layered Renderer ---
    def get_effective_theme_key(self):
        """Resolve current bg_mode into a semantic THEME_TOKENS key ('light', 'dark', or 'card')."""
        if self.bg_mode == "card":
            return "card"
        if self.bg_mode == "transparent_light":
            return "light"
        return "dark"

    def get_theme_tokens(self):
        return THEME_TOKENS[self.get_effective_theme_key()]

    def apply_bg_mode(self, mode, save=True):
        self.bg_mode = "transparent_light" if mode == "auto" else mode
        self.render_clock(force=True)
        if save:
            self.save_config()

    def _get_time_date_strings(self):
        now = time.localtime()
        if self.is_24hr:
            fmt = "%H:%M:%S" if self.show_seconds else "%H:%M"
        else:
            fmt = "%I:%M:%S %p" if self.show_seconds else "%I:%M %p"
        return time.strftime(fmt, now), time.strftime("%a, %d %b %Y", now)

    def render_clock(self, force=False):
        t_str, d_str = self._get_time_date_strings()
        if not force and t_str == self._last_time_str and d_str == self._last_date_str:
            return
        self._last_time_str = t_str
        self._last_date_str = d_str

        if not self._hwnd:
            self._hwnd = setup_layered_toolwindow(self.root)
        if not self._hwnd:
            return

        tokens = self.get_theme_tokens()
        px_scale = self._dpi / 72.0
        time_px = max(18, int(self.base_time_size * self.scale * px_scale))
        date_px = max(13, int(self.base_date_size * self.scale * px_scale))
        pad_x = max(8, int(self.base_pad_x * self.scale))
        pad_y = max(6, int(self.base_pad_y * self.scale))
        gap = max(5, int(6 * self.scale))

        time_font = load_pil_font(self.font_family, time_px, bold=True)
        date_font = load_pil_font(self.font_family, date_px, bold=True)

        dummy = Image.new("RGBA", (1, 1))
        ddraw = ImageDraw.Draw(dummy)
        tb = ddraw.textbbox((0, 0), t_str, font=time_font)
        db = ddraw.textbbox((0, 0), d_str, font=date_font)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        dw, dh = db[2] - db[0], db[3] - db[1]

        w = max(tw, dw) + pad_x * 2 + 6
        h = th + gap + dh + pad_y * 2 + 6

        # alpha=1 background is visually invisible (0.4%) yet catches all mouse clicks/drags
        bg_fill = (0, 0, 0, 1)
        img = Image.new("RGBA", (w, h), bg_fill)
        draw = ImageDraw.Draw(img)

        if self.bg_mode == "card":
            card_rgb = hex_to_rgb(tokens["surface"])
            border_rgb = hex_to_rgb(tokens["border"])
            draw.rounded_rectangle(
                [1, 1, w - 2, h - 2],
                radius=max(8, int(14 * self.scale)),
                fill=card_rgb + (int(255 * tokens["alpha"]),),
                outline=border_rgb + (255,),
                width=1,
            )

        time_rgb = hex_to_rgb(self.text_color)
        date_rgb = time_rgb

        tx = (w - tw) // 2 - tb[0]
        ty = pad_y - tb[1]
        dx = (w - dw) // 2 - db[0]
        dy = pad_y + th + gap - db[1]

        draw.text((tx, ty), t_str, font=time_font, fill=time_rgb + (255,))
        draw.text((dx, dy), d_str, font=date_font, fill=date_rgb + (255,))

        if self._hovering and not self.is_locked:
            grip_rgb = hex_to_rgb(tokens["grip_muted"])
            draw.line([(w - 13, h - 4), (w - 4, h - 13)], fill=grip_rgb + (230,), width=2)
            draw.line([(w - 8, h - 4), (w - 4, h - 8)], fill=grip_rgb + (230,), width=2)

        premul = img.convert("RGBa")
        r, g, b, a = premul.split()
        bgra_bytes = Image.merge("RGBA", (b, g, r, a)).tobytes()

        if w != self._win_w or h != self._win_h:
            self._win_w, self._win_h = w, h
            x, y = self.root.winfo_x(), self.root.winfo_y()
            self.root.geometry(f"{w}x{h}+{x}+{y}")
        else:
            x, y = self.root.winfo_x(), self.root.winfo_y()

        user32 = ctypes.windll.user32
        gdi32 = ctypes.windll.gdi32

        screen_dc = user32.GetDC(0)
        mem_dc = gdi32.CreateCompatibleDC(screen_dc)

        bmi = BITMAPINFOHEADER()
        bmi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
        bmi.biWidth = w
        bmi.biHeight = -h  # Top-down DIB
        bmi.biPlanes = 1
        bmi.biBitCount = 32
        bmi.biCompression = BI_RGB

        bits = ctypes.c_void_p()
        hbmp = gdi32.CreateDIBSection(mem_dc, ctypes.byref(bmi), DIB_RGB_COLORS, ctypes.byref(bits), None, 0)
        if hbmp:
            ctypes.memmove(bits, bgra_bytes, len(bgra_bytes))
            old_bmp = gdi32.SelectObject(mem_dc, hbmp)

            pt_dst = POINT(x, y)
            sz = SIZE(w, h)
            pt_src = POINT(0, 0)
            blend = BLENDFUNCTION(AC_SRC_OVER, 0, 255, AC_SRC_ALPHA)

            user32.UpdateLayeredWindow(
                self._hwnd,
                screen_dc,
                ctypes.byref(pt_dst),
                ctypes.byref(sz),
                mem_dc,
                ctypes.byref(pt_src),
                0,
                ctypes.byref(blend),
                ULW_ALPHA,
            )

            gdi32.SelectObject(mem_dc, old_bmp)
            gdi32.DeleteObject(hbmp)

        gdi32.DeleteDC(mem_dc)
        user32.ReleaseDC(0, screen_dc)

    # --- Position Management (Multi-Monitor aware) ---
    def apply_position(self):
        try:
            user32 = ctypes.windll.user32
            v_x = user32.GetSystemMetrics(76)  # SM_XVIRTUALSCREEN
            v_y = user32.GetSystemMetrics(77)  # SM_YVIRTUALSCREEN
            v_w = user32.GetSystemMetrics(78)  # SM_CXVIRTUALSCREEN
            v_h = user32.GetSystemMetrics(79)  # SM_CYVIRTUALSCREEN
        except Exception:
            v_x, v_y = 0, 0
            v_w = self.root.winfo_screenwidth()
            v_h = self.root.winfo_screenheight()

        if hasattr(self, 'saved_x') and hasattr(self, 'saved_y') and self.saved_x is not None and self.saved_y is not None:
            x = self.saved_x
            y = self.saved_y
            if x < v_x - 50 or x > (v_x + v_w) - 50:
                x = (v_x + v_w) - 380
            if y < v_y - 50 or y > (v_y + v_h) - 50:
                y = v_y + 60
        else:
            x = self.root.winfo_screenwidth() - 380
            y = 60
            
        self.root.geometry(f"+{int(x)}+{int(y)}")

    # --- Drag, Move & Resize ---
    def on_left_press(self, event):
        if self.is_locked:
            return
        if self._in_grip_zone(event.x, event.y):
            self._resizing = True
            self.start_resize(event)
        else:
            self._resizing = False
            self.start_move(event)

    def on_left_drag(self, event):
        if self.is_locked:
            return
        if self._resizing:
            self.do_resize(event)
        else:
            self.do_move(event)

    def on_left_release(self, event):
        if self.is_locked:
            return
        if self._resizing:
            self._resizing = False
            self.end_resize(event)
        else:
            self.end_move(event)

    def start_move(self, event):
        if self.is_locked:
            return
        self._offset_x = event.x
        self._offset_y = event.y

    def do_move(self, event):
        if self.is_locked:
            return
        x = self.root.winfo_x() + (event.x - self._offset_x)
        y = self.root.winfo_y() + (event.y - self._offset_y)
        self.root.geometry(f"+{x}+{y}")

    def end_move(self, event):
        if self.is_locked:
            return
        self.save_config()

    # --- Resize Functionality ---
    def start_resize(self, event):
        if self.is_locked:
            return
        self._resize_start_x = event.x_root
        self._resize_start_y = event.y_root
        self._resize_start_scale = self.scale

    def do_resize(self, event):
        if self.is_locked:
            return
        dx = event.x_root - self._resize_start_x
        dy = event.y_root - self._resize_start_y
        delta = (dx + dy) / 280.0
        new_scale = self._resize_start_scale + delta
        self.set_scale(new_scale, save=False)

    def end_resize(self, event):
        if self.is_locked:
            return
        self.save_config()

    def change_scale(self, delta):
        if self.is_locked:
            return
        self.set_scale(self.scale + delta)

    def set_scale(self, new_scale, save=True):
        self.scale = max(self.min_scale, min(self.max_scale, round(new_scale, 2)))
        self.render_clock(force=True)
        if save:
            self.save_config()

    # --- Context Menu & Actions ---
    def build_context_menu(self):
        menu = Menu(self.root, tearoff=0)
        
        # Background Style submenu
        bg_menu = Menu(menu, tearoff=0)
        bg_menu.add_command(
            label=("✓ " if self.bg_mode == "transparent_dark" else "   ") + "Pure Transparent (Dark Screen)", 
            command=lambda: self.apply_bg_mode("transparent_dark")
        )
        bg_menu.add_command(
            label=("✓ " if self.bg_mode == "transparent_light" else "   ") + "Pure Transparent (Light Screen)", 
            command=lambda: self.apply_bg_mode("transparent_light")
        )
        bg_menu.add_command(
            label=("✓ " if self.bg_mode == "card" else "   ") + "Sleek Widget Card", 
            command=lambda: self.apply_bg_mode("card")
        )
        menu.add_cascade(label="Background Style", menu=bg_menu)

        # Font Style submenu
        font_menu = Menu(menu, tearoff=0)
        fonts = [
            ("Segoe UI", "Modern Clean (Segoe UI)"),
            ("Consolas", "Digital Monospace (Consolas)"),
            ("Bahnschrift", "Tech Sans (Bahnschrift)"),
            ("Arial", "Classic Sans (Arial)")
        ]
        for fname, flabel in fonts:
            chk = "✓ " if self.font_family == fname else "   "
            font_menu.add_command(
                label=f"{chk}{flabel}",
                command=lambda f=fname: self.set_font_family(f)
            )
        menu.add_cascade(label="Font Style", menu=font_menu)

        # Size submenu
        size_menu = Menu(menu, tearoff=0)
        size_menu.add_command(label="Make Bigger (Ctrl +)", command=lambda: self.change_scale(0.1))
        size_menu.add_command(label="Make Smaller (Ctrl -)", command=lambda: self.change_scale(-0.1))
        size_menu.add_separator()
        size_menu.add_command(label="Mini (60%)", command=lambda: self.set_scale(0.6))
        size_menu.add_command(label="Small (80%)", command=lambda: self.set_scale(0.8))
        size_menu.add_command(label="Medium / Normal (100%)", command=lambda: self.set_scale(1.0))
        size_menu.add_command(label="Large (130%)", command=lambda: self.set_scale(1.3))
        size_menu.add_command(label="Extra Large (160%)", command=lambda: self.set_scale(1.6))
        size_menu.add_separator()
        size_menu.add_command(label="Reset to Default Size (Ctrl 0)", command=lambda: self.set_scale(1.0))
        menu.add_cascade(label="Resize Clock", menu=size_menu)

        color_menu = Menu(menu, tearoff=0)
        is_default_color = self.text_color.lower() == DEFAULT_TEXT_COLOR.lower()
        color_menu.add_command(
            label=("✓ " if is_default_color else "   ") + f"Default ({DEFAULT_TEXT_COLOR})",
            command=self.reset_default_color
        )
        color_menu.add_command(
            label=("✓ " if not is_default_color else "   ") + "Custom Color...",
            command=self.pick_color
        )
        menu.add_cascade(label="Clock Color", menu=color_menu)
        
        # 12h / 24h
        fmt_txt = "✓ 24-Hour Format" if self.is_24hr else "12-Hour Format (AM/PM)"
        menu.add_command(label=fmt_txt, command=self.toggle_format)

        # Show / Hide Seconds
        sec_txt = "✓ Show Seconds" if self.show_seconds else "Show Seconds"
        menu.add_command(label=sec_txt, command=self.toggle_seconds)

        # Always on Top
        top_txt = "✓ Always on Top" if self.always_on_top else "Always on Top"
        menu.add_command(label=top_txt, command=self.toggle_topmost)

        # Lock Position
        lock_txt = "🔒 Lock Position" if self.is_locked else "🔓 Lock Position"
        menu.add_command(label=lock_txt, command=self.toggle_lock_position)

        # Start with Windows
        auto_txt = "✓ Start with Windows" if self.is_autostart_enabled() else "Start with Windows"
        menu.add_command(label=auto_txt, command=self.toggle_autostart)

        menu.add_separator()
        menu.add_command(label="Hide to System Tray", command=self.hide_clock)
        menu.add_command(label="Check for Updates", command=lambda: self.check_for_updates(silent=False))
        menu.add_command(label="About Desktop Digital Clock", command=self.show_about)
        menu.add_command(label="Exit Clock", command=self.exit_app)
        
        return menu

    def show_context_menu(self, event):
        menu = self.build_context_menu()
        menu.post(event.x_root, event.y_root)

    def reset_default_color(self):
        self.text_color = DEFAULT_TEXT_COLOR
        self.render_clock(force=True)
        self.save_config()

    def pick_color(self):
        color = colorchooser.askcolor(
            parent=self.root,
            color=self.text_color,
            title="Choose Clock Color"
        )[1]
        if color:
            self.text_color = color
            self.render_clock(force=True)
            self.save_config()

    def toggle_format(self):
        self.is_24hr = not self.is_24hr
        self.render_clock(force=True)
        self.save_config()

    def toggle_topmost(self):
        self.always_on_top = not self.always_on_top
        self.root.attributes("-topmost", self.always_on_top)
        self.save_config()

    # --- Settings Persistence ---
    def load_config(self):
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.scale = data.get("scale", 0.45)
                    loaded_color = data.get("text_color", DEFAULT_TEXT_COLOR)
                    self.text_color = DEFAULT_TEXT_COLOR if loaded_color == "auto" else loaded_color
                    self.font_family = data.get("font_family", "Segoe UI")
                    self.is_24hr = data.get("is_24hr", False)
                    self.show_seconds = data.get("show_seconds", True)
                    self.is_locked = data.get("is_locked", False)
                    self.always_on_top = data.get("always_on_top", True)
                    loaded_bg = data.get("bg_mode", "transparent_light")
                    self.bg_mode = "transparent_light" if loaded_bg == "auto" else loaded_bg
                    self.saved_x = data.get("x", 1740)
                    self.saved_y = data.get("y", 974)
                    self.last_update_check = float(data.get("last_update_check", 0))
        except Exception:
            pass

    def save_config(self):
        try:
            os.makedirs(self.config_dir, exist_ok=True)
            data = {
                "scale": self.scale,
                "text_color": self.text_color,
                "font_family": self.font_family,
                "is_24hr": self.is_24hr,
                "show_seconds": self.show_seconds,
                "is_locked": self.is_locked,
                "always_on_top": self.always_on_top,
                "bg_mode": self.bg_mode,
                "x": self.root.winfo_x(),
                "y": self.root.winfo_y(),
                "last_update_check": self.last_update_check
            }
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

    # --- Weekly Update Check ---
    def _weekly_update_check(self):
        now = time.time()
        if now - self.last_update_check >= UPDATE_CHECK_INTERVAL_SECONDS:
            self.check_for_updates(silent=True)
        # Re-check daily in case the clock stays running continuously for 7+ days
        self.master.after(24 * 3600 * 1000, self._weekly_update_check)

    # --- GitHub Auto-Updater ---
    def _fetch_github_json(self, url):
        req = urllib.request.Request(
            url,
            headers={
                "Accept": "application/vnd.github+json",
                "User-Agent": f"DesktopDigitalClock/{APP_VERSION}"
            }
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def check_for_updates(self, silent=False):
        if self._update_checking:
            return
        self._update_checking = True

        def worker():
            try:
                data = self._fetch_github_json(GITHUB_LATEST_API)
                # Record successful check timestamp so next auto-check waits 7 days
                self.last_update_check = time.time()
                self.master.after(0, self.save_config)

                latest_tag = data.get("tag_name", "")
                html_url = data.get("html_url", f"https://github.com/{GITHUB_REPO}/releases")
                body = (data.get("body") or "").strip()
                assets = data.get("assets", [])

                if parse_version(latest_tag) > parse_version(APP_VERSION):
                    exe_url = None
                    for asset in assets:
                        if asset.get("name", "").lower() == "desktopdigitalclock_asr.exe":
                            exe_url = asset.get("browser_download_url")
                            break
                    self.master.after(0, lambda: self._prompt_update(latest_tag, body, exe_url, html_url))
                elif not silent:
                    self.master.after(0, lambda: messagebox.showinfo(
                        "Up to Date",
                        f"You are running the latest version (v{APP_VERSION}).",
                        parent=self.root
                    ))
            except Exception:
                if not silent:
                    self.master.after(0, lambda: messagebox.showwarning(
                        "Update Check Failed",
                        "Could not reach GitHub to check for updates. Please check your internet connection.",
                        parent=self.root
                    ))
            finally:
                self._update_checking = False

        threading.Thread(target=worker, daemon=True).start()

    def _prompt_update(self, latest_tag, notes, exe_url, html_url):
        short_notes = "\n".join(notes.splitlines()[:6])
        if len(notes.splitlines()) > 6:
            short_notes += "\n..."

        is_frozen = getattr(sys, "frozen", False)
        if is_frozen and exe_url:
            msg = (
                f"A new version ({latest_tag}) is available!\n"
                f"Current version: v{APP_VERSION}\n\n"
                f"{short_notes}\n\n"
                f"Do you want to download and install the update automatically?"
            )
            if messagebox.askyesno("Update Available", msg, parent=self.root):
                self._download_and_apply_update(exe_url, html_url)
        else:
            msg = (
                f"A new version ({latest_tag}) is available on GitHub!\n"
                f"Current version: v{APP_VERSION}\n\n"
                f"{short_notes}\n\n"
                f"Open the GitHub Release page to download?"
            )
            if messagebox.askyesno("Update Available", msg, parent=self.root):
                webbrowser.open(html_url)

    def _download_and_apply_update(self, exe_url, html_url):
        def worker():
            try:
                tmp_dir = tempfile.gettempdir()
                new_exe = os.path.join(tmp_dir, "DesktopDigitalClock_AsR_update.exe")
                req = urllib.request.Request(
                    exe_url,
                    headers={"User-Agent": f"DesktopDigitalClock/{APP_VERSION}"}
                )
                with urllib.request.urlopen(req, timeout=60) as resp, open(new_exe, "wb") as out:
                    while True:
                        chunk = resp.read(65536)
                        if not chunk:
                            break
                        out.write(chunk)

                current_exe = sys.executable
                bat_path = os.path.join(tmp_dir, "update_desktop_clock_asr.bat")
                exe_name = os.path.basename(current_exe)
                bat_content = (
                    "@echo off\n"
                    f'taskkill /IM "{exe_name}" /F >nul 2>&1\n'
                    "ping 127.0.0.1 -n 3 >nul\n"
                    f'copy /y "{new_exe}" "{current_exe}" >nul\n'
                    f'del /f /q "{new_exe}" >nul 2>&1\n'
                    f'start "" "{current_exe}"\n'
                    f'del /f /q "%~f0"\n'
                )
                with open(bat_path, "w", encoding="utf-8") as bf:
                    bf.write(bat_content)

                clean_env = os.environ.copy()
                for var in ("_MEIPASS2", "_PYI_APPLICATION_HOME_DIR", "TCL_LIBRARY", "TK_LIBRARY"):
                    clean_env.pop(var, None)

                subprocess.Popen(
                    ["cmd", "/c", bat_path],
                    env=clean_env,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
                )
                self.master.after(0, self.exit_app)
            except Exception:
                self.master.after(0, lambda: (
                    messagebox.showerror(
                        "Update Failed",
                        "Automatic download failed. Opening GitHub Releases page instead.",
                        parent=self.root
                    ),
                    webbrowser.open(html_url)
                ))

        threading.Thread(target=worker, daemon=True).start()

    def show_about(self):
        about_win = tk.Toplevel(self.root)
        about_win.title("About Desktop Digital Clock")
        w, h = 430, 420
        sw = about_win.winfo_screenwidth()
        sh = about_win.winfo_screenheight()
        x = max(0, (sw - w) // 2)
        y = max(0, (sh - h) // 2)
        about_win.geometry(f"{w}x{h}+{x}+{y}")
        about_win.resizable(False, False)
        about_win.configure(bg="#1E1E2E")
        about_win.attributes("-topmost", True)
        about_win.transient(self.root)
        remove_from_taskbar(about_win)

        title_lbl = tk.Label(
            about_win, 
            text="Desktop Digital Clock", 
            font=("Segoe UI", 16, "bold"), 
            fg=self.text_color, 
            bg="#1E1E2E"
        )
        title_lbl.pack(pady=(16, 2))

        ver_lbl = tk.Label(
            about_win, 
            text=f"Version {APP_VERSION} (x64 Release)", 
            font=("Segoe UI", 10), 
            fg="#AAAAAA", 
            bg="#1E1E2E"
        )
        ver_lbl.pack()

        desc_lbl = tk.Label(
            about_win, 
            text="A clean, floating, resizable desktop digital clock with System Tray.", 
            font=("Segoe UI", 10), 
            fg="#CCCCCC", 
            bg="#1E1E2E",
            wraplength=370
        )
        desc_lbl.pack(pady=(8, 6))

        tips_lbl = tk.Label(
            about_win, 
            text="💡 Tips: Double-click to open Windows Clock/Alarms.\nRight-click for Lock Position, Seconds toggle & Font Styles.\nHover mouse over clock to see resize handle.", 
            font=("Segoe UI", 9, "italic"), 
            fg="#FFE066", 
            bg="#1E1E2E",
            justify="center",
            wraplength=370
        )
        tips_lbl.pack(pady=(2, 10))

        # "About Me" section matching installer style
        about_me_box = tk.LabelFrame(
            about_win,
            text=" About Me ",
            font=("Segoe UI", 9),
            fg="#94A3B8",
            bg="#1E1E2E",
            bd=1,
            relief="groove",
            padx=14,
            pady=10
        )
        about_me_box.pack(fill="x", padx=28, pady=(0, 8))

        tk.Label(
            about_me_box,
            text="Hamza",
            font=("Segoe UI", 11, "bold"),
            fg="#FFFFFF",
            bg="#1E1E2E"
        ).pack(anchor="w", pady=(0, 8))

        links_row = tk.Frame(about_me_box, bg="#1E1E2E")
        links_row.pack(fill="x")

        def _make_link_card(parent, badge_bg, badge_txt, label_txt, url):
            card = tk.Frame(
                parent,
                bg="#23283D",
                highlightbackground="#454E70",
                highlightthickness=1,
                cursor="hand2",
                padx=10,
                pady=6
            )
            badge = tk.Label(
                card,
                text=badge_txt,
                font=("Segoe UI", 8, "bold"),
                fg="#FFFFFF",
                bg=badge_bg,
                padx=5,
                pady=1,
                cursor="hand2"
            )
            badge.pack(side="left")
            lbl = tk.Label(
                card,
                text=label_txt,
                font=("Segoe UI", 9),
                fg="#FFFFFF",
                bg="#23283D",
                cursor="hand2"
            )
            lbl.pack(side="left", padx=(8, 0))

            def _open(event=None):
                webbrowser.open(url)

            def _enter(event=None):
                card.config(bg="#2C334E", highlightbackground="#60A5FA")
                lbl.config(bg="#2C334E")

            def _leave(event=None):
                card.config(bg="#23283D", highlightbackground="#454E70")
                lbl.config(bg="#23283D")

            for w_item in (card, badge, lbl):
                w_item.bind("<Button-1>", _open)
                w_item.bind("<Enter>", _enter)
                w_item.bind("<Leave>", _leave)
            return card

        _make_link_card(links_row, "#0A66C2", "in", "LinkedIn", LINKEDIN_URL).pack(side="left", padx=(0, 10))
        _make_link_card(links_row, "#24292F", "GH", "GitHub Repo", GITHUB_URL).pack(side="left")

        copy_lbl = tk.Label(
            about_win, 
            text="Copyright © 2026 Hamza. All rights reserved.", 
            font=("Segoe UI", 9), 
            fg="#777777", 
            bg="#1E1E2E"
        )
        copy_lbl.pack(pady=(2, 10))

        btn_frame = tk.Frame(about_win, bg="#1E1E2E")
        btn_frame.pack()

        upd_btn = tk.Button(
            btn_frame,
            text="Check for Updates",
            width=16,
            bg="#3B4261",
            fg="#FFFFFF",
            relief="flat",
            activebackground="#4E577D",
            activeforeground="#FFFFFF",
            cursor="hand2",
            command=lambda: self.check_for_updates(silent=False)
        )
        upd_btn.pack(side="left", padx=6)

        btn = tk.Button(
            btn_frame, 
            text="OK", 
            width=12, 
            bg="#2B2D42", 
            fg="#FFFFFF", 
            relief="flat",
            activebackground="#3E4265",
            activeforeground="#FFFFFF",
            cursor="hand2",
            command=about_win.destroy
        )
        btn.pack(side="left", padx=6)

    def _update_time_loop(self):
        self.render_clock()
        self.root.after(200, self._update_time_loop)

if __name__ == "__main__":
    # Prevent multiple instances using a Windows named mutex
    mutex = ctypes.windll.kernel32.CreateMutexW(None, False, "DesktopDigitalClock_AsR_SingleInstance_Mutex")
    if ctypes.windll.kernel32.GetLastError() == ERROR_ALREADY_EXISTS:
        # An instance is already running! Exit silently so duplicate clocks don't appear.
        sys.exit(0)

    base_root = tk.Tk()
    base_root.withdraw()  # Hidden master window
    app = DesktopDigitalClock(base_root)
    base_root.mainloop()
