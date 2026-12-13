"""
Crosshair Studio v2 - dark UI, style gallery, big live preview (Windows).

- Two crosshairs: Hip-fire and ADS, each fully customizable.
- ADS mode: hold right mouse button, or click to switch on/off.
- Settings auto-save to crosshair_config.json next to this file.
- Only reads mouse-button state. It does NOT touch the game's memory or screen.

Quit: F10 or close the window.   Game must be in Borderless Windowed mode.
"""
import ctypes
import json
import os
import re
import sys
import tkinter as tk
import webbrowser
from tkinter import colorchooser

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    pass

try:
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("CrosshairStudio.App")
except Exception:
    pass

user32 = ctypes.windll.user32
try:
    S = user32.GetDpiForSystem() / 96.0      # UI scale factor
except Exception:
    S = 1.0


def px(n):
    return int(round(n * S))


def font(size, bold=False):
    return ("Segoe UI", -px(size), "bold" if bold else "normal")


VK_RBUTTON = 0x02
VK_F10 = 0x79
GWL_EXSTYLE = -20
WS_EX_LAYERED = 0x00080000
WS_EX_TRANSPARENT = 0x00000020
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_NOACTIVATE = 0x08000000
KEY_COLOR = "#010101"
OVERLAY_SIZE = 400

# Theme
BG = "#14161b"
PANEL = "#1c1f26"
TILE = "#262a34"
TRACK = "#323847"
ACCENT = "#3d7bff"
TEXT = "#e6e8ee"
MUTED = "#8b90a0"
GREEN = "#2ecc71"
RED = "#ff4655"

QUICK_COLORS = ["#00ff00", "#ff3b3b", "#00e5ff", "#ffee00", "#ffffff", "#ff4dff", "#ff9900", "#3d7bff"]
PREVIEW_BGS = ["#20242c", "#d9dde3", "#2f5d3a", "#6aa0d6"]

PRESETS = [
    ("Cross",       {"shape": "cross",  "lines": True,  "t_style": False, "dot": False}),
    ("T-Cross",     {"shape": "cross",  "lines": True,  "t_style": True,  "dot": False}),
    ("Cross + Dot", {"shape": "cross",  "lines": True,  "t_style": False, "dot": True}),
    ("Dot",         {"shape": "cross",  "lines": False, "t_style": False, "dot": True}),
    ("Circle",      {"shape": "circle", "lines": True,  "t_style": False, "dot": False}),
    ("Circle + Dot", {"shape": "circle", "lines": True, "t_style": False, "dot": True}),
    ("X",           {"shape": "x",      "lines": True,  "t_style": False, "dot": False}),
    ("X + Dot",     {"shape": "x",      "lines": True,  "t_style": False, "dot": True}),
]

BASE = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE, "crosshair_config.json")

# ---- Edit these before publishing ----
APP_NAME = "Crosshair Studio"
VERSION = "1.0.0"
DONATE_URL = "https://github.com/sponsors/Mahmood-Sayed"
PROJECT_URL = "https://github.com/Mahmood-Sayed/crosshair-studio"
# --------------------------------------
PINK = "#ff5e8a"


def resource_path(name):
    """Find bundled files both when running as a script and as a PyInstaller .exe."""
    return os.path.join(getattr(sys, "_MEIPASS", BASE), name)


# Embedded app icon (PNG, base64) so no extra file is needed at runtime
ICON_PNGS_B64 = [
    (
        "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAIAAAAlC+aJAAACgElEQVR42u2Yz2oUQRDGv+p/s5OsEjayqxd9ASX3QCCv4JP4DELu"
        "ok+gJ/GiryDiKZ7iJSGHDRhQAiFkY3az2zPd5WERRHBm1thJRuo7D9X96+r5qqsAkUgkEl1CdHWxWU77KjNAmrKeBYEZpBAmofge"
        "UixkkpwJI7/rNt+tkUEsOFt1w5dfP28dkCYOfOMB5hSWlh90oBE9532X3bGJFkoFAEaYxjlAOY2x4LYBAKQABVIgldDtVNtdSAAE"
        "QAAEQAAEoNVK+JTgwCBwZA7MsXUABHvbQCF6tl2jc9UygDCNRx9OSSN6dj1ztje5po6MFovFTXrffxqz9U09Vfe1+T2njGJutDgR"
        "lRdheuQrvtG5yvsZN6YhRf6k8KNywX+AAIbr2c23a8v3O2EWSdV7jl02Rx9P3z/e+Zn434+DA/fXVzZePyovSlLUxMfcLbuzNdx9"
        "9uVP/bSpzg4ZwABlg4JBgAPp+sJDluGbViDq1MQ0NX1twdFz9FyfgchxxrGoMXxmhFmjgPMMhBlXDzIqATQ6qzbvu3La6Aq5rnG9"
        "mumDdiofuGIcGl6hrGvNkv5LgHIShq++ZT0bS663K4Z2arQ/qfgAwPnBxd7zw1hwE/9jhsnU8fZZhYkltFHS9OteEr0mqH4T1NjC"
        "CWDUzN4IpGmBmkBArIJPlQGdq/76ChQ4Qmd0fjAd7Y4XOIvrfAsRwOgM3Mabh6QpzGI+cHsvDj892SdNXLZkNgpGOY7QHD0X4xA9"
        "J3pNpB4tEimQIhktCoAACIAACIAACMCNVOLZKMChnbNRUuRWLAyi56xr7ZJK1H2kAvAnxc7TIWlwgFnSx9sjAIgQ/XdNvUgkEoku"
        "pR+C4xRIWkw5dQAAAABJRU5ErkJggg=="
    ),
    (
        "iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAIAAAD8GO2jAAABsklEQVR42uVWTS9DQRQ9987He69oK6iy9AdsWIhIdCVWEjt+hl9l"
        "LRb2EgmxEVZWRCzEZ6WV6uuba1FB25H0NZoUk1lN7sy598w9Zwb4Z4MAGrCUVIrsGTan9ZCShoj7cWaAsGBXD+fXLxeLpVEApLoi"
        "i1OgKIQTJipaFaTYlSIUAheLq4sI+gPQUxdxv7towAAkEWkI0tyB9nZk+xpBmjoYNUHOsKWmLPxqkB6EJgAgDalc1K737m8PnuLn"
        "pEutUZtWg3FL7CmhXo6Tl88jSVM4brwHvj7Eru46KCJAYLKmtDMbThjXkA9oScTmzPHW+cX2DVsG4GI3MhOVdmfb63TQIe9vnt0e"
        "lEmRJNJxB4xoKogmjYtbAbJGZdQ7VyIA2HBmOvAAZFiF/C1FbKiwlFeWW7QqYE0Pp5WXq9pn4cOqsJj3GSLdHZVf7+MmJUilS9Y0"
        "PBOxoeplLa4kvfqmIs/UBEJUtGvnCxvV5emVMRDYsje4LWfdKSV/r0lrmwskEX/w//aiP+CmDuKAfr1oBB2xHmLSlGZT97lYHpvL"
        "qpAeTypftfp7Pl5NqyEetL9jv8cbEcuSnu6q+jgAAAAASUVORK5CYII="
    ),
]

DEFAULT_PROFILE = {
    "color": "#00ff00",
    "shape": "cross",
    "lines": True,
    "length": 8,
    "thickness": 2,
    "gap": 4,
    "t_style": False,
    "dot": False,
    "dot_size": 2,
    "outline": True,
    "outline_thickness": 1,
    "opacity": 100,
}
DEFAULTS = {
    "hip": dict(DEFAULT_PROFILE),
    "ads": {**DEFAULT_PROFILE, "color": "#ff3b3b", "lines": False, "dot": True, "dot_size": 4},
    "x_offset": 0,
    "y_offset": 0,
    "toggle_ads": False,
}


def pressed(vk):
    return bool(user32.GetAsyncKeyState(vk) & 0x8000)


def draw_crosshair(c, cx, cy, p, s=1):
    """Draw crosshair profile p on canvas c centered at (cx, cy), zoomed by integer s."""
    c.delete("xh")
    t = max(1, p["thickness"] * s)
    L = p["length"] * s
    g = p["gap"] * s
    o = p["outline_thickness"] * s if p["outline"] else 0
    col = p["color"]
    shape = p.get("shape", "cross")
    h = t // 2
    ops = []
    if p["lines"]:
        if shape == "circle":
            ops.append(("oval", cx - L, cy - L, cx + L, cy + L))
        elif shape == "x":
            for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                ops.append(("line", cx + sx * g, cy + sy * g, cx + sx * (g + L), cy + sy * (g + L)))
        else:
            ops.append(("rect", cx - g - L, cy - h, cx - g, cy - h + t))
            ops.append(("rect", cx + g, cy - h, cx + g + L, cy - h + t))
            if not p["t_style"]:
                ops.append(("rect", cx - h, cy - g - L, cx - h + t, cy - g))
            ops.append(("rect", cx - h, cy + g, cx - h + t, cy + g + L))
    dot = None
    if p["dot"]:
        d = max(1, p["dot_size"] * s)
        dh = d // 2
        dot = (cx - dh, cy - dh, cx - dh + d, cy - dh + d)

    for color, grow in (("black", o), (col, 0)):
        if color == "black" and not o:
            continue
        for kind, x0, y0, x1, y1 in ops:
            if kind == "rect":
                c.create_rectangle(x0 - grow, y0 - grow, x1 + grow, y1 + grow,
                                   fill=color, outline="", tags="xh")
            elif kind == "line":
                c.create_line(x0, y0, x1, y1, fill=color, width=t + 2 * grow, tags="xh")
            else:
                c.create_oval(x0, y0, x1, y1, outline=color, width=t + 2 * grow, tags="xh")
        if dot:
            x0, y0, x1, y1 = dot
            c.create_rectangle(x0 - grow, y0 - grow, x1 + grow, y1 + grow,
                               fill=color, outline="", tags="xh")


class DarkSlider(tk.Canvas):
    """Modern flat slider bound to an IntVar."""

    def __init__(self, parent, var, lo, hi, width=240, bg=PANEL):
        self.w = px(width)
        super().__init__(parent, width=self.w, height=px(24), bg=bg,
                         highlightthickness=0, cursor="hand2")
        self.var, self.lo, self.hi = var, lo, hi
        self.x0 = px(8)
        self.x1 = self.w - px(38)
        self.bind("<Button-1>", self.on_mouse)
        self.bind("<B1-Motion>", self.on_mouse)
        self.tid = var.trace_add("write", lambda *_: self.redraw())
        self.bind("<Destroy>", self.on_destroy)
        self.redraw()

    def on_destroy(self, e):
        if e.widget is self:
            try:
                self.var.trace_remove("write", self.tid)
            except Exception:
                pass

    def on_mouse(self, e):
        frac = min(1.0, max(0.0, (e.x - self.x0) / (self.x1 - self.x0)))
        self.var.set(int(round(self.lo + frac * (self.hi - self.lo))))

    def redraw(self):
        try:
            v = self.var.get()
        except tk.TclError:
            return
        self.delete("all")
        mid = px(12)
        frac = (v - self.lo) / (self.hi - self.lo)
        xk = self.x0 + frac * (self.x1 - self.x0)
        self.create_line(self.x0, mid, self.x1, mid, fill=TRACK, width=px(4), capstyle="round")
        self.create_line(self.x0, mid, xk, mid, fill=ACCENT, width=px(4), capstyle="round")
        r = px(7)
        self.create_oval(xk - r, mid - r, xk + r, mid + r, fill="#ffffff", outline="")
        self.create_text(self.w - px(2), mid, text=str(v), anchor="e", fill=TEXT, font=font(12, True))


class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(f"{APP_NAME} v{VERSION}")
        try:
            self._icons = [tk.PhotoImage(data=d) for d in ICON_PNGS_B64]
            self.root.iconphoto(True, *self._icons)
        except Exception:
            try:
                self.root.iconbitmap(resource_path("icon.ico"))
            except Exception:
                pass
        self.root.configure(bg=BG)
        self.root.resizable(False, False)
        self.root.option_add("*Font", f"{{Segoe UI}} -{px(12)}")
        self.root.protocol("WM_DELETE_WINDOW", self.quit_app)

        self.suspend = False
        self.active = "hip"
        self.preview_bg = 0
        self.hex_var = None
        self._save_job = None

        cfg = self.load_config()
        self.vars = {"hip": {}, "ads": {}}
        for key in ("hip", "ads"):
            for name, default in DEFAULT_PROFILE.items():
                val = cfg[key].get(name, default)
                if isinstance(default, bool):
                    v = tk.BooleanVar(value=bool(val))
                elif isinstance(default, str):
                    v = tk.StringVar(value=val)
                else:
                    v = tk.IntVar(value=int(val))
                v.trace_add("write", self.on_change)
                self.vars[key][name] = v
        self.x_offset = tk.IntVar(value=cfg["x_offset"])
        self.y_offset = tk.IntVar(value=cfg["y_offset"])
        self.toggle_ads = tk.BooleanVar(value=cfg["toggle_ads"])
        for v in (self.x_offset, self.y_offset, self.toggle_ads):
            v.trace_add("write", self.on_change)

        self.ads = False
        self.prev_rmb = False
        self.build_ui()
        self.build_overlay()
        self.show_tab("hip")
        self.update_chip()
        self.tick()

    # ---------- config ----------
    def load_config(self):
        cfg = json.loads(json.dumps(DEFAULTS))
        try:
            with open(CONFIG_PATH, "r") as f:
                saved = json.load(f)
            for k in ("hip", "ads"):
                cfg[k].update(saved.get(k, {}))
            for k in ("x_offset", "y_offset", "toggle_ads"):
                if k in saved:
                    cfg[k] = saved[k]
        except Exception:
            pass
        return cfg

    def collect(self):
        return {
            "hip": {k: v.get() for k, v in self.vars["hip"].items()},
            "ads": {k: v.get() for k, v in self.vars["ads"].items()},
            "x_offset": self.x_offset.get(),
            "y_offset": self.y_offset.get(),
            "toggle_ads": self.toggle_ads.get(),
        }

    def save_config(self):
        self._save_job = None
        try:
            with open(CONFIG_PATH, "w") as f:
                json.dump(self.collect(), f, indent=2)
        except Exception:
            pass

    def quit_app(self):
        self.save_config()
        self.root.destroy()

    def reset(self):
        d = json.loads(json.dumps(DEFAULTS))
        self.suspend = True
        for key in ("hip", "ads"):
            for name, v in self.vars[key].items():
                v.set(d[key][name])
        self.x_offset.set(0)
        self.y_offset.set(0)
        self.toggle_ads.set(False)
        self.suspend = False
        self.on_change()

    # ---------- UI ----------
    def build_ui(self):
        # Header
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=18, pady=(14, 8))
        tk.Label(header, text="CROSSHAIR STUDIO", bg=BG, fg=TEXT, font=font(18, True)).pack(side="left")
        donate = tk.Button(header, text="\u2665  Donate", command=lambda: webbrowser.open(DONATE_URL),
                           bg=PINK, fg="#ffffff", relief="flat", activebackground="#ff7aa0",
                           activeforeground="#ffffff", padx=14, pady=4, cursor="hand2",
                           font=font(12, True))
        donate.pack(side="right", padx=(18, 0))
        self.chip = tk.Label(header, text="", bg=BG, font=font(12, True))
        self.chip.pack(side="right")
        tabs = tk.Frame(header, bg=BG)
        tabs.pack(side="right", padx=24)
        self.tab_labels = {}
        for key, title in (("hip", "HIP-FIRE"), ("ads", "ADS")):
            lb = tk.Label(tabs, text=title, padx=px(18), pady=px(6), cursor="hand2", font=font(12, True))
            lb.pack(side="left", padx=3)
            lb.bind("<Button-1>", lambda e, k=key: self.show_tab(k))
            self.tab_labels[key] = lb

        # Body
        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=18)

        left = tk.Frame(body, bg=PANEL, padx=12, pady=12)
        left.pack(side="left", fill="y")
        tk.Label(left, text="STYLE", bg=PANEL, fg=MUTED, font=font(11, True)).pack(anchor="w", pady=(0, 6))
        grid = tk.Frame(left, bg=PANEL)
        grid.pack()
        self.tiles = []
        for i, (name, pre) in enumerate(PRESETS):
            cell = tk.Frame(grid, bg=PANEL)
            cell.grid(row=i // 2, column=i % 2, padx=5, pady=5)
            cv = tk.Canvas(cell, width=px(84), height=px(84), bg=TILE, cursor="hand2",
                           highlightthickness=2, highlightbackground=TILE)
            cv.pack()
            cv.bind("<Button-1>", lambda e, p=pre: self.apply_preset(p))
            tk.Label(cell, text=name, bg=PANEL, fg=MUTED, font=font(11)).pack()
            self.tiles.append((name, pre, cv))

        right = tk.Frame(body, bg=BG)
        right.pack(side="left", fill="both", expand=True, padx=(14, 0))

        pv = tk.Frame(right, bg=PANEL, padx=10, pady=10)
        pv.pack(fill="x")
        top = tk.Frame(pv, bg=PANEL)
        top.pack(fill="x", pady=(0, 6))
        tk.Label(top, text="PREVIEW  (3x zoom)", bg=PANEL, fg=MUTED, font=font(11, True)).pack(side="left")
        tk.Label(top, text="click to change background", bg=PANEL, fg=MUTED, font=font(11)).pack(side="right")
        self.pw, self.ph = px(560), px(170)
        self.preview = tk.Canvas(pv, width=self.pw, height=self.ph, highlightthickness=0, cursor="hand2")
        self.preview.pack()
        self.preview.bind("<Button-1>", self.cycle_preview_bg)
        self.draw_preview_bg()

        self.panel = tk.Frame(right, bg=PANEL, padx=16, pady=12)
        self.panel.pack(fill="x", pady=(10, 0))

        # Bottom bar
        bar = tk.Frame(self.root, bg=PANEL, padx=14, pady=10)
        bar.pack(fill="x", padx=18, pady=14)
        tk.Label(bar, text="ADS MODE", bg=PANEL, fg=MUTED, font=font(11, True)).pack(side="left")
        for text, val in (("Hold right-click", False), ("Click right-click", True)):
            tk.Radiobutton(bar, text=text, variable=self.toggle_ads, value=val, bg=PANEL, fg=TEXT,
                           selectcolor=TILE, activebackground=PANEL, activeforeground=TEXT,
                           highlightthickness=0, bd=0, cursor="hand2").pack(side="left", padx=(12, 0))
        tk.Button(bar, text="Reset all", command=self.reset, bg=TILE, fg=TEXT, relief="flat",
                  activebackground=TRACK, activeforeground=TEXT, padx=12, cursor="hand2"
                  ).pack(side="right")
        for label, var in (("Y", self.y_offset), ("X", self.x_offset)):
            DarkSlider(bar, var, -50, 50, width=130).pack(side="right", padx=(0, 8))
            tk.Label(bar, text=f"Move {label}", bg=PANEL, fg=MUTED, font=font(11)).pack(side="right")

        foot = tk.Frame(self.root, bg=BG)
        foot.pack(fill="x", padx=18, pady=(0, 12))
        tk.Label(foot, text=f"{APP_NAME} v{VERSION}  \u00b7  free & open source  \u00b7  "
                            "not affiliated with any game publisher",
                 bg=BG, fg=MUTED, font=font(11)).pack(side="left")
        link = tk.Label(foot, text="Project page", bg=BG, fg=ACCENT, font=font(11), cursor="hand2")
        link.pack(side="right")
        link.bind("<Button-1>", lambda e: webbrowser.open(PROJECT_URL))

    def draw_preview_bg(self):
        cv = self.preview
        cv.delete("bg")
        bgc = PREVIEW_BGS[self.preview_bg]
        cv.configure(bg=bgc)
        light = bgc in ("#d9dde3", "#6aa0d6")
        line = "#000000" if light else "#ffffff"
        step = px(30)
        for x in range(0, self.pw, step):
            cv.create_line(x, 0, x, self.ph, fill=line, stipple="gray12", tags="bg")
        for y in range(0, self.ph, step):
            cv.create_line(0, y, self.pw, y, fill=line, stipple="gray12", tags="bg")
        cv.tag_lower("bg")

    def cycle_preview_bg(self, _e=None):
        self.preview_bg = (self.preview_bg + 1) % len(PREVIEW_BGS)
        self.draw_preview_bg()
        self.on_change()

    def show_tab(self, key):
        self.active = key
        for k, lb in self.tab_labels.items():
            lb.configure(bg=ACCENT if k == key else TILE, fg="#ffffff" if k == key else MUTED)
        self.build_panel()
        self.on_change()

    def build_panel(self):
        for w in self.panel.winfo_children():
            w.destroy()
        v = self.vars[self.active]

        # Color row
        row = tk.Frame(self.panel, bg=PANEL)
        row.pack(fill="x", pady=(0, 10))
        tk.Label(row, text="COLOR", bg=PANEL, fg=MUTED, font=font(11, True), width=8, anchor="w").pack(side="left")
        for hexcol in QUICK_COLORS:
            sw = tk.Frame(row, bg=hexcol, width=px(24), height=px(24), cursor="hand2")
            sw.pack(side="left", padx=3)
            sw.bind("<Button-1>", lambda e, c=hexcol: v["color"].set(c))
        self.hex_var = tk.StringVar(value=v["color"].get())
        ent = tk.Entry(row, textvariable=self.hex_var, width=9, bg=TILE, fg=TEXT, insertbackground=TEXT,
                       relief="flat", justify="center")
        ent.pack(side="left", padx=(12, 6), ipady=3)
        ent.bind("<Return>", self.apply_hex)
        ent.bind("<FocusOut>", self.apply_hex)
        tk.Button(row, text="Custom...", command=self.pick_color, bg=TILE, fg=TEXT, relief="flat",
                  activebackground=TRACK, activeforeground=TEXT, padx=10, cursor="hand2").pack(side="left")

        # Sliders (2 columns)
        grid = tk.Frame(self.panel, bg=PANEL)
        grid.pack(fill="x")
        sliders = [
            ("Line length", "length", 1, 40), ("Thickness", "thickness", 1, 10),
            ("Center gap", "gap", 0, 30), ("Dot size", "dot_size", 1, 12),
            ("Outline size", "outline_thickness", 1, 4), ("Opacity %", "opacity", 10, 100),
        ]
        for i, (label, key, lo, hi) in enumerate(sliders):
            cell = tk.Frame(grid, bg=PANEL)
            cell.grid(row=i // 2, column=i % 2, sticky="w", padx=(0, 20), pady=2)
            tk.Label(cell, text=label, bg=PANEL, fg=TEXT, width=11, anchor="w").pack(side="left")
            DarkSlider(cell, v[key], lo, hi, width=230).pack(side="left")

        # Checkboxes
        checks = tk.Frame(self.panel, bg=PANEL)
        checks.pack(fill="x", pady=(8, 0))
        for text, key in (("Show shape", "lines"), ("T-style", "t_style"),
                          ("Center dot", "dot"), ("Outline", "outline")):
            tk.Checkbutton(checks, text=text, variable=v[key], bg=PANEL, fg=TEXT, selectcolor=TILE,
                           activebackground=PANEL, activeforeground=TEXT, highlightthickness=0,
                           bd=0, cursor="hand2").pack(side="left", padx=(0, 18))

    def apply_hex(self, _e=None):
        s = self.hex_var.get().strip()
        if not s.startswith("#"):
            s = "#" + s
        v = self.vars[self.active]["color"]
        if re.fullmatch(r"#[0-9a-fA-F]{6}", s) and s.lower() != KEY_COLOR:
            v.set(s.lower())
        else:
            self.hex_var.set(v.get())

    def pick_color(self):
        v = self.vars[self.active]["color"]
        _, hexcol = colorchooser.askcolor(color=v.get(), parent=self.root)
        if hexcol and hexcol.lower() != KEY_COLOR:
            v.set(hexcol.lower())

    def apply_preset(self, pre):
        self.suspend = True
        for k, val in pre.items():
            self.vars[self.active][k].set(val)
        self.suspend = False
        self.on_change()

    def update_chip(self):
        if self.ads:
            self.chip.configure(text="\u25CF ADS", fg=RED)
        else:
            self.chip.configure(text="\u25CF HIP-FIRE", fg=GREEN)

    # ---------- overlay ----------
    def build_overlay(self):
        self.ov = tk.Toplevel(self.root)
        self.ov.overrideredirect(True)
        self.ov.attributes("-topmost", True)
        self.ov.attributes("-transparentcolor", KEY_COLOR)
        self.ov.configure(bg=KEY_COLOR)
        sw, sh = self.ov.winfo_screenwidth(), self.ov.winfo_screenheight()
        x, y = (sw - OVERLAY_SIZE) // 2, (sh - OVERLAY_SIZE) // 2
        self.ov.geometry(f"{OVERLAY_SIZE}x{OVERLAY_SIZE}+{x}+{y}")
        self.ov_canvas = tk.Canvas(self.ov, width=OVERLAY_SIZE, height=OVERLAY_SIZE,
                                   bg=KEY_COLOR, highlightthickness=0)
        self.ov_canvas.pack()
        self.ov.update()
        wid = self.ov.winfo_id()
        hwnd = user32.GetParent(wid) or wid
        style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        style |= WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE
        user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)

    # ---------- drawing / logic ----------
    def profile(self, key):
        return {k: v.get() for k, v in self.vars[key].items()}

    def on_change(self, *_):
        if self.suspend:
            return
        try:
            p = self.profile(self.active)
            draw_crosshair(self.preview, self.pw // 2, self.ph // 2, p, s=3)
            self.preview.tag_raise("xh")
            for _name, pre, cv in self.tiles:
                base = {**DEFAULT_PROFILE, "color": p["color"], "length": 8, "thickness": 1,
                        "gap": 3, "dot_size": 2, "outline": False, **pre}
                draw_crosshair(cv, px(42), px(42), base, s=2)
                sel = all(p[k] == val for k, val in pre.items())
                cv.configure(highlightbackground=ACCENT if sel else TILE)
            if self.hex_var is not None and self.hex_var.get().lower() != p["color"]:
                self.hex_var.set(p["color"])
            self.redraw_overlay()
        except tk.TclError:
            pass
        if self._save_job is None:
            self._save_job = self.root.after(500, self.save_config)

    def redraw_overlay(self):
        p = self.profile("ads" if self.ads else "hip")
        cx = OVERLAY_SIZE // 2 + self.x_offset.get()
        cy = OVERLAY_SIZE // 2 + self.y_offset.get()
        draw_crosshair(self.ov_canvas, cx, cy, p)
        self.ov.attributes("-alpha", p["opacity"] / 100)

    def set_ads(self, value):
        if value != self.ads:
            self.ads = value
            self.redraw_overlay()
            self.update_chip()

    def tick(self):
        if pressed(VK_F10):
            self.quit_app()
            return
        rmb = pressed(VK_RBUTTON)
        if self.toggle_ads.get():
            if rmb and not self.prev_rmb:
                self.set_ads(not self.ads)
        else:
            self.set_ads(rmb)
        self.prev_rmb = rmb
        self.root.after(8, self.tick)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    App().run()
