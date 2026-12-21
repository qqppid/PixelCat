# -*- coding: utf-8 -*-
"""PixelCat v2 - 화면 위를 돌아다니는 똑똑한 픽셀 고양이 (Windows / tkinter)"""
import tkinter as tk
from tkinter import ttk, colorchooser, messagebox
import json, os, sys, time, random, math, ctypes, threading, traceback
from ctypes import wintypes
from collections import OrderedDict

from catart import render, palette, to_photo, GW, GH, GY, CX, dims, KEY, mix
from PIL import Image, ImageDraw, ImageFont, ImageTk, ImageColor
import i18n
from i18n import tr, set_lang, LANGS, ui_font

if getattr(sys, "frozen", False):      # exe 로 실행할 때는 %APPDATA%\PixelCat 에 저장
    APP_DIR = os.path.dirname(sys.executable)
    RES_DIR = getattr(sys, "_MEIPASS", APP_DIR)
    DATA_DIR = os.path.join(os.environ.get("APPDATA", APP_DIR), "PixelCat")
    os.makedirs(DATA_DIR, exist_ok=True)
else:
    APP_DIR = RES_DIR = DATA_DIR = os.path.dirname(os.path.abspath(__file__))
SAVE_PATH = os.path.join(DATA_DIR, "save.json")
LOG_PATH = os.path.join(DATA_DIR, "crash.log")
PAD = 96
FONT = "Malgun Gothic"
GRAV = 2600.0

STAGE_NAMES = ["아기 고양이", "새끼 고양이", "청소년 고양이", "어른 고양이", "큰 고양이", "대왕 고양이"]
STAGE_XP = [0, 50, 150, 350, 700, 1300]
STAGE_Z = [2, 3, 3, 4, 4, 5]

PERSONAS = {
    "활발함": dict(active=1.6, lazy=0.6, play=1.7, social=1.0, sass=0.5),
    "느긋함": dict(active=0.6, lazy=1.9, play=0.6, social=1.0, sass=0.3),
    "새침함": dict(active=1.0, lazy=1.0, play=1.0, social=0.5, sass=1.8),
    "개냥이": dict(active=1.0, lazy=0.9, play=1.1, social=2.2, sass=0.1),
}
PERSONA_DESC = {
    "활발함": "사냥과 탐험을 좋아해요",
    "느긋함": "주로 식빵 굽고 자요",
    "새침함": "불러도 모른 척해요",
    "개냥이": "졸졸 따라다녀요",
}

DEFAULTS = {
    "name": "나비",
    "fur": "#e8a24a", "belly": "#fff1d6", "eye": "#4ec36a", "spot": "#3a2a22", "spot2": "#e8963a",
    "pattern": "줄무늬", "socks": False,
    "collar": True, "collar_color": "#e5484d", "bowtie": False, "bow_color": "#4b7bec", "crown": False,
    "auto_grow": True, "size_offset": 0, "speed": 100,
    "persona": "활발함",
    "b_climb": True, "b_hunt": True, "b_follow": True, "b_wait": True, "b_typing": True, "b_talk": True,
    "growth_speed": 1.0, "hunger_rate": "보통",
    "toy_ball": True, "ball_color": "#e5484d",
    "annoy_on": True, "annoy_level": 2, "b_rage": True,
    "a_steal": True, "a_punch": True, "a_lie": True, "a_hairball": True, "a_shed": True, "a_prints": True,
    "a_zoomies": True, "a_scratch": True, "a_push": False, "a_knock": True, "a_bowlpush": True,
    "a_sound": False, "print_life": 20, "print_color": "#6b4a2f",
    "autostart": False, "lang": "auto", "n_grow": True, "b_bite": True,
}
STATE_DEFAULTS = {"xp": 0.0, "hunger": 80.0, "fun": 70.0, "energy": 90.0, "affection": 50.0, "last": 0.0}

PRESETS = {
    "치즈": dict(fur="#e8a24a", belly="#fff1d6", eye="#4ec36a", pattern="줄무늬", socks=False),
    "고등어": dict(fur="#8f98a6", belly="#e3e7ee", eye="#b6d94c", pattern="줄무늬", socks=False),
    "턱시도": dict(fur="#2b2b33", belly="#f6f6f6", eye="#ffd23f", pattern="없음", socks=True),
    "삼색": dict(fur="#f6f2ea", belly="#ffffff", eye="#e0a63a", pattern="삼색", spot="#2e2622", socks=False),
    "젖소": dict(fur="#f6f6f6", belly="#ffffff", eye="#4ec36a", pattern="얼룩", spot="#26222a", socks=False),
    "까망": dict(fur="#26262e", belly="#3a3a46", eye="#f5c542", pattern="없음", socks=False),
    "하양": dict(fur="#f4f4f4", belly="#ffffff", eye="#4aa8ff", pattern="없음", socks=False),
    "회색": dict(fur="#9aa0aa", belly="#c9ced6", eye="#e8b03a", pattern="없음", socks=True),
}

SAY = {
    "hello": ["안녕! 나 {n}이야", "냥! 왔다", "오늘도 잘 부탁한다냥"],
    "pet": ["그르릉…", "좋다냥~", "거기 거기", "냐앙♥"],
    "angry": ["그만 만져!", "하악!", "적당히 하라냥"],
    "hungry": ["배고파…", "밥 줘냥", "츄르…", "밥그릇 비었다옹"],
    "caught": ["잡았다!", "내 거다냥", "후후 느렸다"],
    "miss": ["놓쳤다…", "어디 갔지?", "흥"],
    "greet": ["왔다냥!", "어디 갔었어!", "보고 싶었다옹"],
    "ignore": ["…", "흥", "(못 들은 척)"],
    "come": ["냥?", "불렀어?", "왔다옹"],
    "fall": ["으앗!", "창문 치우지 마!", "냐악"],
    "eat": ["냠냠", "맛있다냥!"],
    "bored": ["심심해…", "놀아줘냥", "냥냥냥"],
    "perch": ["뭐 하냐옹?", "여기 따뜻하다", "구경 중"],
    "steal": ["그 커서 내놔!", "사냥 시간"],
    "push": ["비켜라옹!", "이 창 내 거"],
    "night": ["졸려…", "잘 시간이다옹"],
    "rage": ["내 밥!!!!", "감히 내 밥그릇을?!", "하아아악!!!", "가만 안 둔다냥!!"],
    "sulk": ["흥.", "말 걸지 마", "삐졌다", "저리 가"],
    "hairball": ["켁… 켁…", "우웩… 켁"],
    "lie": ["여기 따뜻하다냥", "이 커서 내 거", "못 움직이지?"],
    "scratch": ["긁긁긁긁", "발톱 관리 중", "이 창 맘에 안 들어"],
    "knock": ["툭.", "떨어뜨렸다냥", "뭐. 왜."],
    "bowl": ["밥!!", "밥그릇 비었다고!", "밥 내놔", "이거 봐 텅 비었잖아"],
    "punch": ["냥펀치!", "퍽!", "저리 가!"],
    "ball": ["공이다!!", "잡는다냥!", "내 거야!", "기다려라 털실!"],
    "ballhit": ["냥!", "퍽!", "받아라!", "후후"],
    "ballend": ["재밌다냥!", "헥헥… 또 던져줘", "오늘은 여기까지"],
}

# ───────────────────────── WinAPI ─────────────────────────
user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    try:
        user32.SetProcessDPIAware()
    except Exception:
        pass
user32.GetForegroundWindow.restype = wintypes.HWND
user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
for fn in ("IsWindowVisible", "IsIconic", "IsZoomed", "GetWindowTextLengthW", "IsWindow"):
    getattr(user32, fn).argtypes = [wintypes.HWND]
user32.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
user32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int,
                                ctypes.c_int, ctypes.c_int, wintypes.UINT]
WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
user32.EnumWindows.argtypes = [WNDENUMPROC, wintypes.LPARAM]
dwm = ctypes.windll.dwmapi
dwm.DwmGetWindowAttribute.argtypes = [wintypes.HWND, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD]
SKIP_CLASSES = {"Progman", "WorkerW", "Shell_TrayWnd", "Shell_SecondaryTrayWnd", "Windows.UI.Core.CoreWindow",
                "TopLevelWindowForOverflowXamlIsland", "XamlExplorerHostIslandWindow"}


class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.UINT), ("dwTime", wintypes.DWORD)]


def idle_seconds():
    li = LASTINPUTINFO()
    li.cbSize = ctypes.sizeof(li)
    if not user32.GetLastInputInfo(ctypes.byref(li)):
        return 0.0
    return ((kernel32.GetTickCount() - li.dwTime) & 0xFFFFFFFF) / 1000.0


def cursor_pos():
    p = wintypes.POINT()
    user32.GetCursorPos(ctypes.byref(p))
    return p.x, p.y


def set_cursor(x, y):
    user32.SetCursorPos(int(x), int(y))


def work_area():
    r = wintypes.RECT()
    if user32.SystemParametersInfoW(0x30, 0, ctypes.byref(r), 0):
        return r.left, r.top, r.right, r.bottom
    return 0, 0, user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)


def key_down(vk):
    return bool(user32.GetAsyncKeyState(vk) & 0x8000)


def frame_rect(hwnd):
    r = wintypes.RECT()
    if dwm.DwmGetWindowAttribute(hwnd, 9, ctypes.byref(r), ctypes.sizeof(r)) == 0 and r.right > r.left:
        return r.left, r.top, r.right, r.bottom
    if user32.GetWindowRect(hwnd, ctypes.byref(r)):
        return r.left, r.top, r.right, r.bottom
    return None


def raw_rect(hwnd):
    r = wintypes.RECT()
    if user32.GetWindowRect(hwnd, ctypes.byref(r)):
        return r.left, r.top, r.right, r.bottom
    return None


class WINDOWPLACEMENT(ctypes.Structure):
    _fields_ = [("length", wintypes.UINT), ("flags", wintypes.UINT), ("showCmd", wintypes.UINT),
                ("ptMinPosition", wintypes.POINT), ("ptMaxPosition", wintypes.POINT),
                ("rcNormalPosition", wintypes.RECT)]


user32.GetWindowPlacement.argtypes = [wintypes.HWND, ctypes.POINTER(WINDOWPLACEMENT)]
user32.SetWindowPlacement.argtypes = [wintypes.HWND, ctypes.POINTER(WINDOWPLACEMENT)]
SWP = 0x1 | 0x4 | 0x10


def scan_windows():
    """일반 창 목록 (위에 있는 창부터)"""
    out = []
    mypid = os.getpid()

    def cb(h, _):
        try:
            if not user32.IsWindowVisible(h) or user32.IsIconic(h) or user32.GetWindowTextLengthW(h) == 0:
                return True
            buf = ctypes.create_unicode_buffer(128)
            user32.GetClassNameW(h, buf, 128)
            if buf.value in SKIP_CLASSES:
                return True
            if user32.GetWindowLongW(h, -20) & 0x80:
                return True
            pid = wintypes.DWORD()
            user32.GetWindowThreadProcessId(h, ctypes.byref(pid))
            if pid.value == mypid:
                return True
            cl = wintypes.DWORD(0)
            dwm.DwmGetWindowAttribute(h, 14, ctypes.byref(cl), 4)
            if cl.value:
                return True
            r = frame_rect(h)
            if r and r[2] - r[0] >= 120 and r[3] - r[1] >= 60:
                out.append((h, r, bool(user32.IsZoomed(h))))
        except Exception:
            pass
        return True
    proc = WNDENUMPROC(cb)
    user32.EnumWindows(proc, 0)
    return out


def subtract(segs, a, b):
    out = []
    for x1, x2 in segs:
        if b <= x1 or a >= x2:
            out.append((x1, x2))
        else:
            if a > x1:
                out.append((x1, a))
            if b < x2:
                out.append((b, x2))
    return out


def build_platforms(wins, wa):
    l, t, r, b = wa
    plats = [{"h": None, "x1": l, "x2": r, "y": b}]
    above = []
    for h, rc, mx in wins:
        y = rc[1]
        if not mx and t + 40 < y < b - 80:
            segs = [(max(rc[0] + 8, l), min(rc[2] - 8, r))]
            for a in above:
                if a[1] - 30 <= y <= a[3] + 2:
                    segs = subtract(segs, a[0] - 10, a[2] + 10)
            for x1, x2 in segs:
                if x2 - x1 >= 60:
                    plats.append({"h": h, "x1": x1, "x2": x2, "y": y})
        above.append(rc)
    return plats


# ───────────────────────── 픽셀 소품 ─────────────────────────
BOWL = ["...ffffff...", "..ffffffff..", "rrrrrrrrrrrr", "rrssssssssrr", ".rrrrrrrrrr.", "..rrrrrrrr.."]
BOWL_PAL = {"f": "#8a5a2b", "r": "#e5484d", "s": "#ff8a8f"}
BALL = ["..ooooo..", ".orrRrro.", "orRrrrRro", "orrRRrrro", "oRrrrRRro", "orrRrrrRo", "orRrrRrro",
        ".orrrRro.", "..ooooo.."]


def rot90(pat):
    n = len(pat)
    return ["".join(pat[n - 1 - j][i] for j in range(n)) for i in range(len(pat[0]))]


BALL_FRAMES = [BALL]
for _ in range(3):
    BALL_FRAMES.append(rot90(BALL_FRAMES[-1]))
PAW = [".#.#.", "#...#", ".###.", ".###."]
EMO = {
    "!": (["##", "##", "##", "##", "..", "##"], "#ff5a3c"),
    "?": ([".###.", "#...#", "...#.", "..#..", ".....", "..#.."], "#3c8cff"),
    "heart": ([".#.#.", "#####", "#####", ".###.", "..#.."], "#ff5c7a"),
    "note": (["..###", "..#.#", "..#.#", "###.#", "##.##"], "#9b59ff"),
    "anger": ([".#.#.", "##.##", ".....", "##.##", ".#.#."], "#ff2f45"),
    "dots": (["#.#.#"], "#555555"),
    "sweat": (["..#..", ".###.", "#####", "#####", ".###."], "#5fb6ff"),
    "food": ([".###.", "#####", "#####", ".###."], "#c0763a"),
}
ZZ = ["###", "..#", ".#.", "#..", "###"]
BOWL_EMPTY = ["............", "............", "rrrrrrrrrrrr", "rrssssssssrr", ".rrrrrrrrrr.", "..rrrrrrrr.."]
KIBBLE = ["##", "##"]
KIBBLE_COLORS = ["#8a5a2b", "#a8703a", "#6e4420", "#b98048"]
TUFTS = [[".#.", "###", ".#."], ["#.#", ".#.", "#.#"], ["#..", ".##", "..#"]]
SCRATCH = ["#..#..#...", ".#..#..#..", "..#..#..#.", "...#..#..#"]
HAIRBALL = ["...hh...", ".hhHhh..", "hHhhhHh.", "hhhHhwhh", ".hhhhhh."]


def draw_pix(cv, pat, x, y, px, color, tag):
    for j, row in enumerate(pat):
        for i, c in enumerate(row):
            if c == "#":
                cv.create_rectangle(x + i * px, y + j * px, x + (i + 1) * px, y + (j + 1) * px,
                                    fill=color, outline="", tags=tag)


def top_window(root):
    w = tk.Toplevel(root)
    w.overrideredirect(True)
    w.attributes("-topmost", True)
    w.configure(bg=KEY)
    w.attributes("-transparentcolor", KEY)
    return w


class Prop:
    def __init__(self, app, pat, pal, px, cx, bottom, on_click=None):
        self.win = top_window(app.root)
        self.w, self.h = len(pat[0]) * px, len(pat) * px
        cv = tk.Canvas(self.win, width=self.w, height=self.h, bg=KEY, highlightthickness=0, bd=0)
        cv.pack()
        for j, row in enumerate(pat):
            for i, c in enumerate(row):
                if c != ".":
                    cv.create_rectangle(i * px, j * px, (i + 1) * px, (j + 1) * px, fill=pal[c], outline="")
        if on_click:
            cv.bind("<Button-1>", lambda e: on_click(self))
        self.move(cx, bottom)

    def move(self, cx, bottom):
        self.cx, self.bottom = cx, bottom
        self.win.geometry(f"{self.w}x{self.h}+{int(cx - self.w / 2)}+{int(bottom - self.h)}")

    def destroy(self):
        try:
            self.win.destroy()
        except Exception:
            pass


class Mess:
    """발자국·털·사료·긁힌 자국 오버레이 (투명한 곳은 클릭 통과)"""

    def __init__(self, app):
        self.app, self.win, self.items, self.side, self.idle, self.n = app, None, [], 1, 0, 0

    def add(self, pat, x, y, px, color, life):
        if not self.win:
            l, t, r, b = work_area()
            self.win = top_window(self.app.root)
            self.win.geometry(f"{r - l}x{b - t - 1}+{l}+{t}")
            self.cv = tk.Canvas(self.win, bg=KEY, highlightthickness=0, bd=0)
            self.cv.pack(fill="both", expand=True)
            self.off = (l, t)
            if self.app.bowl:
                self.app.bowl.win.lift()
            self.app.root.lift()
        self.n += 1
        tag = f"m{self.n}"
        draw_pix(self.cv, pat, x - self.off[0], y - self.off[1], px, color, tag)
        self.items.append((time.time() + life, tag))

    def paw(self, x, y, px):
        self.side = -self.side
        self.add(PAW, x - 2 * px, y - 4 * px + self.side * px, px, self.app.s["print_color"],
                 float(self.app.s["print_life"]))

    def tuft(self, x, y, px):
        self.add(random.choice(TUFTS), x, y, px, mix(self.app.s["fur"], "#000000", 0.12), 45)

    def clean(self):
        if not self.win:
            return
        now = time.time()
        keep = []
        for exp, tag in self.items:
            if now > exp:
                self.cv.delete(tag)
            else:
                keep.append((exp, tag))
        self.items = keep
        if keep:
            self.idle = now
        elif now - self.idle > 5:
            self.clear()

    def clear(self):
        if self.win:
            self.win.destroy()
            self.win = None
        self.items = []


class Thing:
    """드래그해서 던질 수 있는 물리 소품 (밥그릇, 털실 공)"""
    REST, BOUNCE_MIN, FRICTION = 0.35, 450, 5.0

    def __init__(self, app, x):
        self.app = app
        self.food = 0.0
        self.win = top_window(app.root)
        self.cv = tk.Canvas(self.win, bg=KEY, highlightthickness=0, bd=0)
        self.cv.pack()
        self.x, self.y = x, app.wa[3]
        self.vx = self.vy = 0.0
        self.air = self.held = False
        self.h = None
        self.ride = None
        self.hist = []
        self._k = None
        self.cv.bind("<ButtonPress-1>", self.on_press)
        self.cv.bind("<B1-Motion>", self.on_motion)
        self.cv.bind("<ButtonRelease-1>", self.on_release)
        self.redraw()

    def look(self):
        return (BOWL if self.food > 0.02 else BOWL_EMPTY), BOWL_PAL

    def redraw(self):
        px = max(3, self.app.z)
        pat, pal = self.look()
        key = (px, tuple(pat), tuple(sorted(pal.items())))
        if key == self._k:
            return
        self._k = key
        self.w, self.hh = len(pat[0]) * px, len(pat) * px
        self.cv.delete("all")
        self.cv.config(width=self.w, height=self.hh)
        for j, row in enumerate(pat):
            for i, c in enumerate(row):
                if c != ".":
                    self.cv.create_rectangle(i * px, j * px, (i + 1) * px, (j + 1) * px, fill=pal[c], outline="")
        self.place()

    # 하위 클래스가 바꾸는 반응
    def hook_grab(self):
        pass

    def hook_release(self, speed, moved):
        pass

    def hook_bounce(self, impact):
        pass

    def hook_landed(self):
        pass

    def place(self):
        self.win.geometry(f"{self.w}x{self.hh}+{int(self.x - self.w / 2)}+{int(self.y - self.hh)}")

    def on_press(self, e):
        self.held, self.air = True, False
        self.hist = [(time.time(), e.x_root, e.y_root)]
        self.gdx, self.gdy = e.x_root - self.x, e.y_root - self.y
        self.start = (self.x, self.y)
        self.hook_grab()

    def on_motion(self, e):
        if not self.held:
            return
        self.x, self.y = e.x_root - self.gdx, e.y_root - self.gdy
        now = time.time()
        self.hist.append((now, e.x_root, e.y_root))
        self.hist = [h for h in self.hist if now - h[0] < 0.12] or self.hist[-1:]
        self.place()

    def on_release(self, e):
        if not self.held:
            return
        self.held = False
        moved = math.hypot(self.x - self.start[0], self.y - self.start[1])
        if moved < 5:
            self.x, self.y = self.start
            self.place()
            return self.hook_release(0, 0)
        t0, x0, y0 = self.hist[0]
        t1, x1, y1 = self.hist[-1]
        if time.time() - t1 > 0.1:
            self.vx = self.vy = 0.0
        else:
            d = max(0.016, t1 - t0)
            self.vx = max(-2600, min(2600, (x1 - x0) / d))
            self.vy = max(-2600, min(2600, (y1 - y0) / d))
        self.fall()
        self.hook_release(math.hypot(self.vx, self.vy), moved)

    def fall(self):
        self.air, self.h, self.ride = True, None, None

    def kick(self, vx, vy):
        self.vx, self.vy = vx, vy
        self.fall()

    def spill(self):
        if self.food > 0.02 and isinstance(self, Bowl):
            px = max(2, self.app.z // 2 + 1)
            for _ in range(14):
                self.app.mess.add(KIBBLE, self.x + random.uniform(-90, 90), self.y - random.uniform(2, 10), px,
                                  random.choice(KIBBLE_COLORS), 40)
            self.food = 0.0

    def update(self, dt):
        a = self.app
        l, t, r, b = a.wa
        if self.held:
            return
        if self.air:
            oy = self.y
            self.vy += GRAV * dt
            self.x += self.vx * dt
            self.y += self.vy * dt
            if self.x < l + 25 or self.x > r - 25:
                self.x = max(l + 25, min(self.x, r - 25))
                self.vx = -self.vx * max(0.55, self.REST)
            if self.y - self.hh < t:
                self.y = t + self.hh
                self.vy = abs(self.vy) * 0.3
            if self.vy > 0:
                best = None
                for p in a.plats:
                    if oy - 2 <= p["y"] <= self.y and p["x1"] <= self.x <= p["x2"]:
                        if best is None or p["y"] < best["y"]:
                            best = p
                if self.y >= b:
                    best = best if best and best["y"] <= b else a.plats[0]
                if best:
                    self.y = best["y"]
                    if self.vy > self.BOUNCE_MIN:
                        imp = self.vy
                        self.vy = -self.vy * self.REST
                        self.vx *= 0.8
                        self.hook_bounce(imp)
                    else:
                        self.air = False
                        self.vy = 0.0
                        self.vx *= 0.5
                        self.h = best["h"]
                        rr = frame_rect(self.h) if self.h else None
                        self.ride = rr[0] if rr else None
                        self.hook_landed()
        else:
            if self.h is not None:
                h = self.h
                ok = user32.IsWindow(h) and user32.IsWindowVisible(h) and not user32.IsIconic(h) and not user32.IsZoomed(h)
                rr = frame_rect(h) if ok else None
                if not rr:
                    self.fall()
                else:
                    if self.ride is not None:
                        self.x += rr[0] - self.ride
                    self.ride = rr[0]
                    self.y = rr[1]
                    segs = [p for p in a.plats if p["h"] == h]
                    if not (rr[0] <= self.x <= rr[2]) or \
                            (segs and not any(p["x1"] - 4 <= self.x <= p["x2"] + 4 for p in segs)):
                        self.fall()   # 창 끝이나 다른 창에 가려진 부분 → 떨어짐
            else:
                self.y = b
            if abs(self.vx) > 2:
                nx = self.x + self.vx * dt
                if nx < l + 25 or nx > r - 25:
                    self.vx = -self.vx * self.REST
                self.x = max(l + 25, min(r - 25, nx))
                self.vx *= max(0.0, 1 - dt * self.FRICTION)
                self.rolled(self.vx * dt)
            else:
                self.vx = 0.0
        if self.air:
            self.rolled(self.vx * dt * 0.5)
        self.redraw()
        self.place()

    def rolled(self, d):
        pass

    @property
    def moving(self):
        return self.air or abs(self.vx) > 60

    def destroy(self):
        try:
            self.win.destroy()
        except Exception:
            pass


class Bowl(Thing):
    """밥그릇. 클릭=밥 채우기, 드래그=옮기기, 휙 던지면… """

    def hook_grab(self):
        self.app.on_bowl_grab()

    def hook_release(self, speed, moved):
        self.app.on_bowl_release(speed, moved)

    def hook_bounce(self, impact):
        self.spill()
        self.app.on_bowl_bounce()

    def hook_landed(self):
        self.app.on_bowl_landed()


class Ball(Thing):
    """털실 공. 잘 튀고 잘 구른다"""
    REST, BOUNCE_MIN, FRICTION = 0.62, 140, 0.9

    def __init__(self, app, x):
        self.spin = 0.0
        super().__init__(app, x)

    def look(self):
        c = self.app.s["ball_color"]
        pal = {"o": mix(c, "#000000", 0.4), "r": c, "R": mix(c, "#ffffff", 0.45)}
        return BALL_FRAMES[int(self.spin) % 4], pal

    def rolled(self, d):
        self.spin += d / (max(3, self.app.z) * 3)

    def hook_grab(self):
        self.app.on_ball_grab()

    def hook_release(self, speed, moved):
        self.app.on_ball_release(speed, moved)


# ───────────────────────── 도트 말풍선 ─────────────────────────
BUB_OUT, BUB_FILL, BUB_SHADOW, BUB_TXT = "#3b3029", "#fffaf2", "#d9c3ab", "#3b3029"
BUB_ANGRY = ("#b8322a", "#fff0ec", "#e9b4a8", "#9c2a22")
_BFONT = None


def bubble_font():
    """도트 느낌 글꼴: fonts 폴더 → 굴림(12px 비트맵) → MS 고딕 → 맑은 고딕"""
    global _BFONT
    if _BFONT is None:
        cands = []
        for d in (os.path.join(DATA_DIR, "fonts"), os.path.join(RES_DIR, "fonts")):
            if os.path.isdir(d):
                cands += [os.path.join(d, f) for f in sorted(os.listdir(d))
                          if f.lower().endswith((".ttf", ".otf", ".ttc"))]
        wf = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
        cands += [os.path.join(wf, f) for f in ("gulim.ttc", "msgothic.ttc", "malgun.ttf", "YuGothM.ttc", "arial.ttf")]
        for path in cands:
            try:
                _BFONT = ImageFont.truetype(path, 12)
                break
            except Exception:
                continue
        else:
            _BFONT = ImageFont.load_default()
    return _BFONT


def wrap_text(text, font, maxw=118):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for ch in para:
            if font.getlength(cur + ch) > maxw and cur:
                cut = cur.rfind(" ")
                if cut > 0 and len(cur) - cut < 8:
                    lines.append(cur[:cut])
                    cur = cur[cut + 1:] + ch
                else:
                    lines.append(cur)
                    cur = ch
            else:
                cur += ch
        lines.append(cur)
    return lines


def bubble_pil(text, U=2, angry=False):
    out, fill, shadow, txt = BUB_ANGRY if angry else (BUB_OUT, BUB_FILL, BUB_SHADOW, BUB_TXT)
    f = bubble_font()
    lines = wrap_text(text, f)
    lh = 13
    tw = max(1, max(int(math.ceil(f.getlength(l))) for l in lines))
    W, H = tw + 13, lh * len(lines) + 8
    tail = 4
    img = Image.new("RGB", (W + 2, H + tail + 2), KEY)
    d = ImageDraw.Draw(img)
    d.fontmode = "1"
    d.rounded_rectangle((1, 1, W + 1, H + 1), radius=4, fill=shadow)          # 도트 그림자
    d.rounded_rectangle((0, 0, W, H), radius=4, fill=fill, outline=out)        # 둥근 몸통
    d.point([(2, 2), (3, 2), (2, 3)], fill="#ffffff")                          # 반짝
    cx = W // 2
    for x in range(cx - 3, cx + 2):                                            # 꼬리
        d.point((x, H), fill=fill)
    for j in range(1, tail):
        L, R = cx - 4 + j, cx + 2 - j
        if L <= R:
            for x in range(L + 1, R):
                d.point((x, H + j), fill=fill)
            d.point([(L, H + j), (R, H + j)], fill=out)
            d.point((R + 1, H + j), fill=shadow)
    for i, l in enumerate(lines):
        d.text((7, 3 + i * lh), l, font=f, fill=txt)
    return img.resize((img.width * U, img.height * U), Image.NEAREST)


_PORTRAITS = OrderedDict()


def cat_portrait(o, a, z, bg, f=0, eyes="open", flip=False):
    key = (tuple(sorted((k, v) for k, v in o.items() if not k.startswith("_") and isinstance(v, (str, bool, int, float)))),
           a, z, bg, f, eyes, flip)
    ph = _PORTRAITS.get(key)
    if ph is None:
        oo = dict(o)
        oo["_tailwrap"] = False
        grid, _ = render("sit", a, f, oo, look=(0, 0), eyes=eyes)
        pal = palette(oo)
        pal["."] = bg
        ph = to_photo(tk, grid, pal, z, flip)
        _PORTRAITS[key] = ph
        while len(_PORTRAITS) > 160:
            _PORTRAITS.popitem(last=False)
    return ph


def cat_icon_pil(o, a=0.6, size=None):
    """창/exe 아이콘용 투명 배경 고양이"""
    oo = dict(o)
    oo["_tailwrap"] = True
    grid, _ = render("sit", a, 0, oo, look=(0, 0), eyes="open")
    pal = palette(oo)
    ys = [j for j, r in enumerate(grid) if any(c != "." for c in r)]
    xs = [i for r in grid for i, c in enumerate(r) if c != "."]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    side = max(x1 - x0, y1 - y0) + 3
    img = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    ox, oy = (side - (x1 - x0 + 1)) // 2, (side - (y1 - y0 + 1)) // 2
    for j in range(y0, y1 + 1):
        for i in range(x0, x1 + 1):
            c = grid[j][i]
            if c != ".":
                img.putpixel((i - x0 + ox, j - y0 + oy), ImageColor.getrgb(pal[c]) + (255,))
    k = max(1, 64 // side)
    return img.resize((side * k, side * k), Image.NEAREST)


class Toast:
    """오른쪽 아래에 뜨는 도트 알림"""

    def __init__(self, app, title, body, sec=7):
        self.app = app
        w = self.win = tk.Toplevel(app.root)
        w.overrideredirect(True)
        w.attributes("-topmost", True)
        w.configure(bg=KEY)
        w.attributes("-transparentcolor", KEY)
        u = max(2, round(app.root.winfo_fpixels("1i") / 96 * 2))
        self.photo = cat_portrait(app.s, app.age(), max(2, u), "#fffaf2")
        fnt = (ui_font(), 11, "bold")
        fnt2 = (ui_font(), 10)
        cv = self.cv = tk.Canvas(w, bg=KEY, highlightthickness=0, bd=0)
        cv.pack()
        pw, ph = self.photo.width(), self.photo.height()
        t1 = cv.create_text(0, 0, text=title, font=fnt, anchor="nw", fill="#b4532a")
        t2 = cv.create_text(0, 0, text=body, font=fnt2, anchor="nw", fill=BUB_TXT)
        t3 = cv.create_text(0, 0, text=tr("클릭해서 닫기"), font=(ui_font(), 8), anchor="nw", fill="#a8998c")
        tw = max(cv.bbox(t)[2] - cv.bbox(t)[0] for t in (t1, t2, t3))
        W = pw + tw + 12 * u
        H = max(ph, 30 * u) + 6 * u
        tx = pw + 7 * u
        h1 = cv.bbox(t1)[3] - cv.bbox(t1)[1]
        h2 = cv.bbox(t2)[3] - cv.bbox(t2)[1]
        h3 = cv.bbox(t3)[3] - cv.bbox(t3)[1]
        H = max(H, h1 + h2 + h3 + 14 * u)
        y = (H - (h1 + h2 + h3 + 4 * u)) // 2 + u
        cv.coords(t1, tx, y)
        cv.coords(t2, tx, y + h1 + 2 * u)
        cv.coords(t3, tx, y + h1 + h2 + 4 * u)
        # 도트 테두리: 모서리 깎은 사각형 + 그림자
        self.notched(u, u, W + u, H + u, u, BUB_SHADOW, BUB_SHADOW)
        self.notched(0, 0, W, H, u, BUB_OUT, "#fffaf2")
        cv.create_rectangle(2 * u, u, W - 2 * u, 4 * u, fill=C_HEADBAR, outline="")
        cv.create_image(4 * u, H // 2 + u, image=self.photo, anchor="w")
        for t in (t1, t2, t3):
            cv.tag_raise(t)
        cv.config(width=W + u + 1, height=H + u + 1)
        l, t, r, b = app.wa
        self.x, self.y0, self.y1 = r - W - 18, b + 4, b - H - 18
        self.t0 = time.time()
        self.sec = sec
        w.geometry(f"+{self.x}+{self.y0}")
        cv.bind("<Button-1>", lambda e: self.close())
        self.anim()

    def notched(self, x0, y0, x1, y1, u, out, fill):
        cv = self.cv
        cv.create_rectangle(x0 + u, y0, x1 - u, y1, fill=out, outline="")
        cv.create_rectangle(x0, y0 + u, x1, y1 - u, fill=out, outline="")
        cv.create_rectangle(x0 + 2 * u, y0 + u, x1 - 2 * u, y1 - u, fill=fill, outline="")
        cv.create_rectangle(x0 + u, y0 + 2 * u, x1 - u, y1 - 2 * u, fill=fill, outline="")

    def anim(self):
        try:
            if not self.win.winfo_exists():
                return
        except tk.TclError:
            return
        a = time.time() - self.t0
        if a > self.sec:
            return self.close()
        k = min(1.0, a / 0.35)
        k = 1 - (1 - k) ** 3
        if a > self.sec - 0.35:
            k = max(0.0, (self.sec - a) / 0.35)
        y = int(self.y0 + (self.y1 - self.y0) * k)
        self.win.geometry(f"+{self.x}+{y}")
        self.win.after(16, self.anim)

    def close(self):
        try:
            self.win.destroy()
        except Exception:
            pass


C_HEADBAR = "#ffd5c0"


# ───────────────────────── 고양이 ─────────────────────────
class App:
    INTERRUPTIBLE = ("pose", "walk", "groom", "follow")

    def __init__(self, test=False):
        self.test = test
        self.s = dict(DEFAULTS)
        self.st = dict(STATE_DEFAULTS)
        self.load()
        set_lang(self.s["lang"])
        r = self.root = tk.Tk()
        r.title("PixelCat")
        r.overrideredirect(True)
        r.attributes("-topmost", True)
        r.configure(bg=KEY)
        r.attributes("-transparentcolor", KEY)
        r.report_callback_exception = self.on_exc
        self.cv = tk.Canvas(r, bg=KEY, highlightthickness=0, bd=0)
        self.cv.pack()
        self.img_item = self.cv.create_image(0, PAD, anchor="nw")
        try:
            self.icon = ImageTk.PhotoImage(cat_icon_pil(self.s), master=r)
            r.iconphoto(True, self.icon)
        except Exception:
            self.icon = None
        self.bub_cache = OrderedDict()
        self.bubble_box = None
        self.pops = []
        self.win_xy = (0, 0)
        self.settings_page = "status"
        self.toast = None
        self.bub_U = 3 if r.winfo_fpixels("1i") / 96 >= 1.9 else 2
        self.cache = OrderedDict()
        self.cur_photo = None
        self.geo = None
        self.size = None
        self.z = self.cur_z()
        wl, wt, wr, wb = self.wa = work_area()
        self.fx, self.fy = random.randint(wl + 200, max(wl + 201, wr - 200)), wb
        self.vx = self.vy = 0.0
        self.air = False
        self.air_kind = "fall"
        self.plat = {"h": None, "x1": wl, "x2": wr, "y": wb}
        self.plats = [self.plat]
        self.wins = []
        self.ride_left = None
        self.lost_plat = 0
        self.facing = 1
        self.turn_t = 0
        self.steps = []
        self.act, self.ad, self.at0 = "pose", {"kind": "sit", "dur": 2}, time.time()
        self.cur = cursor_pos()
        self.cvel = (0.0, 0.0)
        self.cspeed = 0.0
        self.last_cmove = time.time()
        self.idle_sec = 0.0
        self.away = False
        self.typing = 0.0
        self.emote = None
        self.bubble = None
        self.hearts = []
        self.happy_until = 0
        self.meow_until = 0
        self.angry_until = 0
        self.pet_acc = 0.0
        self.pet_streak = 0.0
        self.last_pet = 0
        self.cool = {}
        self.last = time.time()
        self.last_save = time.time()
        self.last_scan = 0
        self.last_print = (0, 0)
        self.next_beg = time.time() + 60
        self.bowl = self.ball = None
        self.hairballs = []
        self.rage_until = 0
        self.mess = Mess(self)
        self.settings_win = None
        self.press = None
        self.moved = False
        self.last_stage = self.stage()
        self.meta = (CX, GY - 15, 6)

        cv = self.cv
        cv.bind("<ButtonPress-1>", self.on_press)
        cv.bind("<B1-Motion>", self.on_motion)
        cv.bind("<ButtonRelease-1>", self.on_release)
        cv.bind("<Button-3>", self.on_menu)
        cv.bind("<Double-Button-1>", lambda e: self.open_settings())
        self.bowl = Bowl(self, max(wl + 100, min(wr - 100, self.fx + random.choice([-1, 1]) * 260)))
        self.sync_ball()
        self.say(tr(random.choice(SAY["hello"])).format(n=self.s["name"]), 3)
        self.tick()
        self.keepalive()
        if test:
            r.after(6000, self.quit)

    # ── 저장 ──
    def load(self):
        try:
            with open(SAVE_PATH, "r", encoding="utf-8") as f:
                d = json.load(f)
            self.s.update({k: v for k, v in d.get("s", {}).items() if k in DEFAULTS})
            self.st.update({k: v for k, v in d.get("st", {}).items() if k in STATE_DEFAULTS})
        except Exception:
            # 첫 실행: 언어에 맞는 이름
            self.s["name"] = {"ko": "나비", "ja": "モチ"}.get(set_lang(self.s["lang"]), "Mochi")
        if self.s["persona"] not in PERSONAS:
            self.s["persona"] = "활발함"
        now = time.time()
        if self.st["last"]:
            away = max(0, min(now - self.st["last"], 8 * 3600))
            self.st["hunger"] = max(25.0, self.st["hunger"] - away / 60 * 0.6)
            self.st["energy"] = min(100.0, self.st["energy"] + away / 60 * 2)
        self.st["last"] = now

    def save(self):
        self.st["last"] = time.time()
        try:
            with open(SAVE_PATH, "w", encoding="utf-8") as f:
                json.dump({"s": self.s, "st": self.st}, f, ensure_ascii=False, indent=1)
        except Exception:
            pass

    def on_exc(self, exc, val, tb):
        try:
            with open(LOG_PATH, "a", encoding="utf-8") as f:
                f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + "".join(traceback.format_exception(exc, val, tb)) + "\n")
        except Exception:
            pass

    # ── 성장 ──
    def stage(self):
        return max(i for i, t in enumerate(STAGE_XP) if self.st["xp"] >= t)

    def age(self):
        return self.stage() / 5.0

    def cur_z(self):
        base = STAGE_Z[self.stage()] if self.s["auto_grow"] else 4
        return max(1, min(10, base + int(self.s["size_offset"])))

    def add_xp(self, n):
        self.st["xp"] += n * float(self.s["growth_speed"])

    def P(self):
        return PERSONAS[self.s["persona"]]

    # ── 말/감정 ──
    def say(self, text, sec=2.5):
        self.bubble = (tr(text), time.time() + sec)

    def talk(self, key, sec=2.5, chance=1.0):
        if self.s["b_talk"] and random.random() < chance:
            self.say(random.choice(SAY[key]), sec)

    def emo(self, kind, sec=1.2):
        self.emote = (kind, time.time() + sec)

    def meow(self, key=None):
        self.meow_until = time.time() + 0.6
        if key:
            self.talk(key)
        if self.s["a_sound"]:
            def run():
                try:
                    import winsound
                    for f in (650, 900, 1050, 950, 760):
                        winsound.Beep(f, 40)
                except Exception:
                    pass
            threading.Thread(target=run, daemon=True).start()

    def spawn_hearts(self, n=3):
        now = time.time()
        for i in range(n):
            self.hearts.append([now + i * 0.15, random.uniform(-0.6, 0.6)])

    # ── 좌표 ──
    def g2s(self, gx, gy):
        z = self.z
        sx = self.fx + (gx - CX) * z * self.facing
        return sx, self.fy + (gy - (GY + 1)) * z

    def head_screen(self):
        hx, hy, hr = self.meta
        return self.g2s(hx, hy) + (hr * self.z,)

    def mouth_off(self, kind="jump"):
        """발 기준 입 위치 오프셋 (dx는 오른쪽 볼 때)"""
        _, meta = self.photo((kind, 0, (0, 0), "open", 0, "norm", False, True))
        hx, hy, hr = meta
        return (hx + hr * 1.0 - CX) * self.z, (hy + hr * 0.45 - (GY + 1)) * self.z

    def cat_box(self):
        z = self.z
        a = self.age()
        w = (11 + 4 * a) * z
        return self.fx - w, self.fy - (16 + 7 * a) * z, self.fx + w, self.fy

    def walk_speed(self):
        return 22 * self.z * self.s["speed"] / 100.0

    # ── 입력 ──
    def on_press(self, e):
        bb = self.bubble_box
        if bb and bb[0] <= e.x <= bb[2] and bb[1] <= e.y <= bb[3]:
            self.press = None
            return self.pop_bubble()
        self.press = (e.x_root, e.y_root)
        self.moved = False

    def on_motion(self, e):
        if not self.press or not (e.state & 0x100):
            return
        if not self.moved and math.hypot(e.x_root - self.press[0], e.y_root - self.press[1]) > 6:
            self.moved = True
            self.drop_cursor()
            self.steps = []
            self.start("held")
            self.air = False
            self.plat = None
            self.emo("sweat", 1.0)
            self.talk("fall", 1.5, 0.5)

    def on_release(self, e):
        if self.moved:
            self.air, self.air_kind = True, "fall"
            self.vx = max(-1500, min(1500, self.cvel[0] * 0.8))
            self.vy = max(-1500, min(900, self.cvel[1] * 0.8))
            self.plat = None
            self.steps = []
            self.start("land_wait")
        elif self.press:
            self.pet_once()
        self.press = None

    def pet_once(self):
        if self.act == "sleep":
            self.emo("?", 1.2)
            self.say("냥…?", 1.2)
            return
        self.on_pet(0.35)

    def on_menu(self, e):
        m = tk.Menu(self.root, tearoff=0, font=(ui_font(), 10))
        m.add_command(label=f"{self.s['name']} · {tr(STAGE_NAMES[self.stage()])} ({tr(self.s['persona'])})",
                      state="disabled")
        m.add_separator()
        m.add_command(label=tr("이리 와!") + "  (Ctrl+Alt+C)", command=self.call_cat)
        m.add_command(label=tr("밥 주기"), command=self.feed)
        m.add_command(label=tr("공 던지기"), command=self.play)
        m.add_command(label=tr("재우기"), command=lambda: self.plan([("yawn", {}), ("sleep", {"dur": 40})]))
        m.add_separator()
        m.add_command(label=tr("설정"), command=self.open_settings)
        m.add_command(label=tr("종료") + "  (Ctrl+Alt+Q)", command=self.quit)
        try:
            m.tk_popup(e.x_root, e.y_root)
        finally:
            m.grab_release()

    def notify(self, title, body):
        try:
            if self.toast:
                self.toast.close()
            self.toast = Toast(self, title, body)
        except Exception:
            self.say(body, 4)

    # ── 말풍선 터뜨리기 → 커서 물기 ──
    def pop_bubble(self):
        x0, y0, x1, y1 = self.bubble_box
        wx, wy = self.win_xy
        self.pops.append((time.time(), wx + (x0 + x1) / 2, wy + (y0 + y1) / 2))
        self.bubble = None
        self.bubble_box = None
        if not self.s["b_bite"] or self.act in ("held", "bite") or self.air:
            self.emo("!", 1.0)
            return
        self.steps = []
        self.drop_cursor()
        self.start("bite", phase="notice")

    def chomp(self, now):
        ad = self.ad
        ad["phase"], ad["ct"], ad["grab"] = "chomp", now, True
        self.say(random.choice(["앙!", "냠!", "앙앙!"]), 1.2)
        self.meow()
        self.vx *= 0.15

    def a_bite(self, dt, now):
        ad = self.ad
        cx, cy = self.cur
        t = now - self.at0
        ph = ad.get("phase", "notice")
        if ph == "notice":
            self.facing = 1 if cx > self.fx else -1
            if not ad.get("said"):
                ad["said"] = True
                self.emo("!", 0.8)
                self.say("감히 내 말을 터뜨려?!", 1.6)
            if t > 0.75:
                ad["phase"], ad["t0"] = "chase", now
            return
        if ph == "chomp":
            mx, my = self.mouth_off("jump" if self.air else "stand")
            if ad.get("grab"):
                set_cursor(self.fx + mx * self.facing + random.uniform(-3, 3), self.fy + my + random.uniform(-2, 2))
            if now - ad["ct"] > 1.2 or not ad.get("grab"):
                ad["grab"] = False
                if self.air:
                    return
                self.say(random.choice(["퉤.", "다음엔 안 봐준다"]), 1.8)
                self.st["fun"] = min(100, self.st["fun"] + 8)
                self.add_xp(1)
                self.steps = [("pose", {"kind": "sit", "dur": 2.5})]
                return self.next()
            return
        if self.air:
            hx, hy, hr = self.head_screen()
            if math.hypot(cx - (hx + self.facing * hr), cy - hy) < hr * 1.8 + 12:
                self.chomp(now)
            return
        if now - ad["t0"] > 7:
            self.emo("?", 1.2)
            self.say("어디 숨었어!", 1.5)
            return self.next()
        p = self.plat or self.plats[0]
        mx, my = self.mouth_off("stand")
        dirn = 1 if cx > self.fx else -1
        mouth_x, mouth_y = self.fx + mx * dirn, self.fy + my
        if abs(cx - mouth_x) < self.z * 6 and mouth_y - self.z * 7 < cy < self.fy + 6:
            self.facing = dirn
            return self.chomp(now)
        tx = max(p["x1"] + 12, min(p["x2"] - 12, cx - mx * dirn))
        d = tx - self.fx
        if abs(d) < 170 and cy < mouth_y - self.z * 5 and self.fy - cy < 750 and self.cooldown("bitejump", 0.9):
            jx, jy = self.mouth_off("jump")
            self.launch(cx - jx * dirn, cy - jy, t=max(0.3, min(0.6, math.hypot(cx - self.fx, cy - self.fy) / 1400)))
            ad["mode"] = "jump"
            return
        if abs(d) > 4:
            self.facing = 1 if d > 0 else -1
            self.fx += math.copysign(min(abs(d), self.walk_speed() * 3.0 * dt), d)
            ad["mode"] = "run"
            self.footprint()
        else:
            self.facing = dirn
            ad["mode"] = "wait"

    # ── 계획/행동 ──
    def start(self, name, **kw):
        self.act, self.ad, self.at0 = name, dict(kw), time.time()

    def plan(self, steps):
        if self.act == "held":
            return
        self.drop_cursor()
        self.steps = list(steps)
        self.next()

    def next(self):
        if self.steps:
            name, kw = self.steps.pop(0)
            self.start(name, **kw)
        else:
            self.decide()

    def cooldown(self, key, sec):
        now = time.time()
        if now < self.cool.get(key, 0):
            return False
        self.cool[key] = now + sec
        return True

    def same_plat(self, h):
        return self.plat is not None and self.plat["h"] == h

    def plat_under(self, x, y):
        best = None
        for p in self.plats:
            if p["x1"] + 10 <= x <= p["x2"] - 10 and p["y"] >= y - 10:
                if best is None or p["y"] < best["y"]:
                    best = p
        return best or self.plats[0]

    def path_to(self, x, h, run=False):
        steps = []
        if self.same_plat(h) and not self.air:
            steps.append(("walk", {"x": x, "run": run}))
        else:
            if not self.s["b_climb"] and h is not None:
                return [("walk", {"x": x, "run": run})]
            if abs(x - self.fx) > 700 and self.plat:
                mid = self.fx + math.copysign(abs(x - self.fx) - 450, x - self.fx)
                steps.append(("walk", {"x": mid, "run": run}))
            steps.append(("jump", {"x": x, "h": h}))
        return steps

    def decide(self):
        P, st, s = self.P(), self.st, self.s
        now = time.time()
        hour = time.localtime().tm_hour
        night = hour >= 23 or hour < 6
        w = {}
        w["sleep"] = (max(0.0, 70 - st["energy"]) / 40) ** 2 * 3 * P["lazy"] + (2.0 if night else 0)
        if st["energy"] < 15:
            w["sleep"] += 12
        w["sit"] = 1.0
        w["loaf"] = 0.7 * P["lazy"]
        w["groom"] = 0.5
        w["wander"] = 1.2 * P["active"]
        w["stretch"] = 0.2
        ups = [p for p in self.plats if p["h"] is not None]
        if s["b_climb"] and ups:
            w["explore"] = 1.0 * P["active"]
            if self.plat and self.plat["h"] is not None:
                w["down"] = 0.6
        if s["b_follow"] and now - self.last_cmove < 6:
            w["follow"] = 0.5 * P["social"] * (0.5 + st["affection"] / 100)
        if st["hunger"] < 25:
            w["beg"] = 2.5
        b = self.bowl
        if b and b.food > 0.02 and st["hunger"] < 65 and not b.air and not b.held:
            w["eatbowl"] = 4
        if st["fun"] < 35:
            w["bored"] = 1.2 * P["play"]
        if self.ball and st["fun"] < 75 and st["energy"] > 25:
            w["toy"] = 0.8 * P["play"]
        if s["b_typing"] and self.typing > 12 and s["b_climb"]:
            w["perch"] = 1.5 * P["social"]
        if s["b_wait"] and self.idle_sec > 150:
            w["wait"] = 6
        tot = sum(w.values())
        r = random.uniform(0, tot)
        for k, v in w.items():
            r -= v
            if r <= 0:
                break
        self.steps = self.make_plan(k)
        if not self.steps:
            self.steps = [("pose", {"kind": "sit", "dur": 3})]
        self.next()

    def make_plan(self, k):
        P, st = self.P(), self.st
        cx, cy = self.cur
        if k == "sleep":
            pre = []
            if self.s["b_climb"] and random.random() < 0.35:
                ups = [p for p in self.plats if p["h"] is not None]
                if ups:
                    p = random.choice(ups)
                    pre = self.path_to(random.uniform(p["x1"] + 30, p["x2"] - 30), p["h"])
            if time.localtime().tm_hour >= 23 or time.localtime().tm_hour < 6:
                self.talk("night", 2, 0.5)
            return pre + [("yawn", {}), ("sleep", {"dur": random.uniform(25, 90)}), ("stretch", {})]
        if k == "sit":
            return [("pose", {"kind": "sit", "dur": random.uniform(3, 9)})]
        if k == "loaf":
            return [("pose", {"kind": "loaf", "dur": random.uniform(8, 20)})]
        if k == "groom":
            return [("groom", {"dur": random.uniform(3, 6)})]
        if k == "stretch":
            return [("stretch", {}), ("pose", {"kind": "sit", "dur": 2})]
        if k == "wander":
            p = self.plat or self.plats[0]
            x = random.uniform(p["x1"] + 20, p["x2"] - 20)
            return [("walk", {"x": x, "run": random.random() < 0.15 * P["active"]}),
                    ("pose", {"kind": random.choice(["sit", "stand"]), "dur": random.uniform(2, 5)})]
        if k == "explore":
            ups = [p for p in self.plats if p["h"] is not None and not self.same_plat(p["h"])]
            if not ups:
                return []
            p = random.choice(ups)
            edge = random.random() < 0.5
            x = (p["x1"] + 25 if random.random() < 0.5 else p["x2"] - 25) if edge else random.uniform(p["x1"] + 30, p["x2"] - 30)
            return self.path_to(x, p["h"]) + [("pose", {"kind": random.choice(["sit", "loaf", "sit"]),
                                                         "dur": random.uniform(5, 14), "edge": edge})]
        if k == "down":
            x = self.fx + random.choice([-1, 1]) * random.uniform(150, 400)
            return [("jump", {"x": x, "h": None}), ("pose", {"kind": "sit", "dur": 2})]
        if k == "follow":
            return [("follow", {"dur": random.uniform(10, 20)})]
        if k == "toy":
            return [("chase_ball", {"bats": 0, "maxbats": random.randint(2, 4)})]
        if k == "eatbowl":
            b = self.bowl
            if b.h is not None and not self.same_plat(b.h):
                return [("reach_bowl", {})]
            side = 1 if b.x > self.fx else -1
            return self.path_to(b.x - side * (self.mouth_off("eat")[0] + 2 * self.z), b.h, run=True) + [("eat", {})]
        if k == "beg":
            b = self.bowl
            if (b and self.s["annoy_on"] and self.s["a_bowlpush"] and b.food <= 0.02 and not b.air and not b.held):
                side = 1 if cx > b.x else -1
                behind = b.x - side * (self.mouth_off("walk")[0] + 3 * self.z)
                return self.path_to(behind, b.h, run=True) + [("bowlpush", {"dir": side}),
                                                              ("pose", {"kind": "sit", "dur": 5, "beg": True})]
            p = self.plat_under(cx, cy)
            return self.path_to(cx - 70, p["h"], run=True) + [("pose", {"kind": "sit", "dur": 4, "beg": True})]
        if k == "bored":
            self.talk("bored", 2.5, 0.6)
            return [("pose", {"kind": "sit", "dur": 2})] + (self.zoomies_plan() if random.random() < 0.5 else
                                                             [("follow", {"dur": 8})])
        if k == "perch":
            h = user32.GetForegroundWindow()
            ps = [p for p in self.plats if p["h"] == h]
            if not ps:
                return []
            p = max(ps, key=lambda q: q["x2"] - q["x1"])
            self.talk("perch", 2.5, 0.6)
            return self.path_to((p["x1"] + p["x2"]) / 2, h) + [("pose", {"kind": "loaf", "dur": random.uniform(10, 25)})]
        if k == "wait":
            p = self.plat_under(cx, cy)
            return self.path_to(cx + random.choice([-90, 90]), p["h"]) + [("sleep", {"dur": 300, "wait": True})]
        return []

    def zoomies_plan(self):
        steps = []
        for _ in range(random.randint(3, 6)):
            ups = [p for p in self.plats if p["h"] is not None]
            if ups and self.s["b_climb"] and random.random() < 0.35:
                p = random.choice(ups)
                steps.append(("jump", {"x": random.uniform(p["x1"] + 20, p["x2"] - 20), "h": p["h"]}))
            elif random.random() < 0.3:
                steps.append(("jump", {"x": random.uniform(self.wa[0] + 50, self.wa[2] - 50), "h": None}))
            else:
                steps.append(("walk", {"x": random.uniform(self.wa[0] + 50, self.wa[2] - 50), "run": True, "zoom": True}))
        return steps

    # ── 돌봄 ──
    def feed(self):
        if self.act == "held":
            return
        if not self.bowl:
            self.bowl = Bowl(self, self.fx + 200)
        b = self.bowl
        b.food = 1.0
        b.redraw()
        if self.st["hunger"] > 92:
            self.say("배불러냥… 이따 먹을게", 2)
            return
        self.emo("!", 1.0)
        self.plan(self.make_plan("eatbowl"))

    def sync_ball(self):
        if self.s["toy_ball"] and not self.ball:
            l, t, r, b = self.wa
            self.ball = Ball(self, max(l + 80, min(r - 80, self.fx + random.choice([-1, 1]) * 180)))
        elif not self.s["toy_ball"] and self.ball:
            self.ball.destroy()
            self.ball = None
            if self.act == "chase_ball":
                self.next()

    def play(self):
        """메뉴/설정의 '털실 공 던져주기'"""
        if self.act == "held":
            return
        self.s["toy_ball"] = True
        self.sync_ball()
        b = self.ball
        b.x, b.y = self.fx - self.facing * 30, self.fy - 40
        b.kick(self.facing * random.uniform(600, 1100), -random.uniform(700, 1100))
        self.excite_ball()

    def call_cat(self):
        P = self.P()
        if self.act == "held":
            return
        if time.time() < self.angry_until:
            self.emo("anger", 1.5)
            self.talk("sulk", 1.5)
            return
        obey = 0.35 + self.st["affection"] / 100 * 0.5 * P["social"] - 0.2 * P["sass"]
        if self.act == "sleep" and random.random() < 0.5:
            self.emo("dots", 1.5)
            return
        if random.random() > obey:
            self.emo("dots", 1.5)
            self.talk("ignore", 2)
            self.plan([("pose", {"kind": "loaf", "dur": 6})])
            return
        cx, cy = self.cur
        p = self.plat_under(cx, cy)
        self.emo("!", 0.8)
        self.talk("come", 1.5, 0.6)
        side = -1 if cx > self.fx else 1
        self.plan(self.path_to(cx + side * 60, p["h"], run=True) +
                  [("pose", {"kind": "sit", "dur": 5, "love": True})])

    # ── 메인 루프 ──
    def tick(self):
        try:
            now = time.time()
            dt = min(0.05, now - self.last)
            self.last = now
            self.wa = work_area()
            self.z = self.cur_z()
            self.sense(now, dt)
            self.hotkeys()
            self.update_needs(dt, now)
            if now - self.last_scan > 0.3:
                self.scan()
                self.last_scan = now
            if not self.air and self.act != "held":
                self.track_platform()
            self.react(now, dt)
            getattr(self, "a_" + self.act)(dt, now)
            if self.air and self.act != "held":
                self.physics(dt)
            self.clamp()
            self.annoy_tick(dt, now)
            if now - self.last_save > 30:
                self.save()
                self.last_save = now
            self.mess.clean()
            if self.bowl:
                self.bowl.update(dt)
            self.sync_ball()
            if self.ball:
                self.ball.update(dt)
            self.draw(now)
        except Exception:
            self.on_exc(*sys.exc_info())
        self.root.after(30, self.tick)

    def keepalive(self):
        try:
            self.root.attributes("-topmost", True)
            self.root.lift()
        except Exception:
            pass
        self.root.after(1500, self.keepalive)

    def hotkeys(self):
        if key_down(0x11) and key_down(0x12):
            if key_down(0x51):  # Q
                self.quit()
            elif key_down(0x43) and self.cooldown("callkey", 1.0):  # C
                self.call_cat()
        if self.ad.get("grab") and key_down(0x1B):
            self.drop_cursor()
            self.say("놓아줄게…", 1.5)

    def sense(self, now, dt):
        x, y = cursor_pos()
        px, py = self.cur
        vx, vy = (x - px) / max(dt, 1e-3), (y - py) / max(dt, 1e-3)
        k = min(1.0, dt * 12)
        self.cvel = (self.cvel[0] + (vx - self.cvel[0]) * k, self.cvel[1] + (vy - self.cvel[1]) * k)
        self.cspeed = math.hypot(*self.cvel)
        if (x, y) != (px, py) and not self.ad.get("grab"):
            self.last_cmove = now
        self.cur = (x, y)
        idle = idle_seconds()
        if idle > 180:
            self.away = True
        elif self.away and idle < 1.0:
            self.away = False
            self.on_user_return()
        self.idle_sec = idle
        if idle < 0.5 and now - self.last_cmove > 1.5:
            self.typing = min(60.0, self.typing + dt)
        else:
            self.typing = max(0.0, self.typing - dt * 0.3)

    def update_needs(self, dt, now):
        st = self.st
        hr = {"끔": 0, "느림": 100 / 5400, "보통": 100 / 2700, "빠름": 100 / 1200}.get(self.s["hunger_rate"], 100 / 2700)
        if self.act != "eat":
            st["hunger"] = max(0.0, st["hunger"] - hr * dt)
        if self.act == "sleep":
            st["energy"] = min(100.0, st["energy"] + 100 / 240 * dt)
        else:
            st["energy"] = max(0.0, st["energy"] - 100 / 3000 * dt)
            st["fun"] = max(0.0, st["fun"] - 100 / 1500 * dt)
        st["affection"] += (50 - st["affection"]) * dt / 7200
        if st["hunger"] > 20:
            st["xp"] += dt / 30 * float(self.s["growth_speed"])
        sg = self.stage()
        if sg > self.last_stage:
            self.spawn_hearts(6)
            self.meow()
            self.emo("note", 2.5)
            if self.s["n_grow"]:
                self.notify(tr("성장했어요!"), f"{self.s['name']}: {tr(STAGE_NAMES[self.last_stage])} → {tr(STAGE_NAMES[sg])}")
        self.last_stage = sg
        if st["hunger"] < 20 and now > self.next_beg and self.act in ("pose", "walk"):
            self.emo("food", 2)
            self.talk("hungry", 3)
            self.next_beg = now + 90
        if now < self.rage_until and random.random() < dt * 0.7:
            self.emo("anger", 1.0)
        if now - self.last_pet > 2:
            self.pet_streak = max(0.0, self.pet_streak - dt * 2)

    # ── 플랫폼 / 물리 ──
    def scan(self):
        try:
            self.wins = scan_windows()
        except Exception:
            self.wins = []
        self.plats = build_platforms(self.wins, self.wa)
        p = self.plat
        if p and p["h"] is not None and not self.air:
            cand = [q for q in self.plats if q["h"] == p["h"] and q["x1"] - 6 <= self.fx <= q["x2"] + 6]
            if cand:
                self.plat = cand[0]
                self.lost_plat = 0
            else:
                self.lost_plat += 1
                if self.lost_plat >= 2:
                    self.fall_off()

    def track_platform(self):
        p = self.plat
        if p is None:
            return
        if p["h"] is None:
            self.fy = self.wa[3]
            p["x1"], p["x2"] = self.wa[0], self.wa[2]
            return
        h = p["h"]
        r = frame_rect(h) if user32.IsWindow(h) else None
        if not r or user32.IsIconic(h) or user32.IsZoomed(h) or not user32.IsWindowVisible(h):
            return self.fall_off()
        if self.ride_left is not None:
            dx = r[0] - self.ride_left
            if dx:
                self.fx += dx
                p["x1"] += dx
                p["x2"] += dx
        self.ride_left = r[0]
        self.fy = r[1]
        p["y"] = r[1]
        if not (r[0] + 4 <= self.fx <= r[2] - 4):
            self.fall_off()

    def fall_off(self):
        if self.air:
            return
        self.air, self.air_kind = True, "fall"
        self.vx, self.vy = 0.0, -150.0
        self.plat = None
        self.ride_left = None
        self.emo("!", 1.0)
        self.talk("fall", 1.5, 0.6)
        if self.act not in ("jump", "steal", "hunt", "land_wait"):
            self.steps = []
            self.start("land_wait")

    def launch(self, tx, ty, t=None, kind="jump"):
        dx, dy = tx - self.fx, ty - self.fy
        if t is None:
            t = max(0.4, min(1.1, 0.42 + abs(dx) / 1700 + max(0.0, -dy) / 2600))
            # 위로 뛸 땐 꼭짓점이 목표보다 충분히 높아야 내려오면서 착지함
            if dy < 0:
                t = max(t, math.sqrt(2 * -dy / GRAV) * 1.3 + 0.05)
        self.vx = dx / t
        self.vy = (dy - 0.5 * GRAV * t * t) / t
        if abs(dx) > 2:
            self.facing = 1 if dx > 0 else -1
        self.air, self.air_kind = True, kind
        self.plat = None
        self.ride_left = None

    def physics(self, dt):
        oy = self.fy
        self.vy += GRAV * dt
        self.fx += self.vx * dt
        self.fy += self.vy * dt
        l, t, r, b = self.wa
        if self.fx < l + 10 or self.fx > r - 10:
            self.fx = max(l + 10, min(self.fx, r - 10))
            self.vx = -self.vx * 0.3
        if self.vy > 0:
            best = None
            for p in self.plats:
                if oy - 2 <= p["y"] <= self.fy and p["x1"] <= self.fx <= p["x2"]:
                    if best is None or p["y"] < best["y"]:
                        best = p
            if self.fy >= b:
                best = best if best and best["y"] <= b else self.plats[0]
            if best:
                self.land(best)

    def land(self, p):
        self.air = False
        self.fy = p["y"]
        self.vx = self.vy = 0.0
        self.plat = dict(p)
        self.ride_left = None
        self.lost_plat = 0
        self.land_t = time.time()
        if p["h"] is not None:
            r = frame_rect(p["h"])
            if r:
                self.ride_left = r[0]

    def clamp(self):
        l, t, r, b = self.wa
        if self.act != "held":
            self.fx = max(l + 10, min(self.fx, r - 10))
            if self.fy > b:
                self.fy = b
                if self.air:
                    self.land(self.plats[0])

    # ── 반응 (끼어들기) ──
    def react(self, now, dt):
        s, P = self.s, self.P()
        bx1, by1, bx2, by2 = self.cat_box()
        cx, cy = self.cur
        over = bx1 <= cx <= bx2 and by1 <= cy <= by2
        # 쓰다듬기 (커서로 문지르기)
        if over and 80 < self.cspeed < 3000 and self.act not in ("held",) and not self.air and not self.ad.get("grab"):
            self.pet_acc += dt
            if self.pet_acc > 0.3:
                self.pet_acc = 0
                self.on_pet(0.3)
        if self.air or self.act not in self.INTERRUPTIBLE or self.steps and self.act == "walk" and self.ad.get("forced"):
            return
        if now < self.angry_until:
            return
        # 굴러가는/날아가는 털실 공 발견
        b = self.ball
        if (b and b.moving and not b.held and abs(b.x - self.fx) < 900 and self.st["energy"] > 12
                and random.random() < dt * 2.5 * P["play"] and self.cooldown("ballnotice", 3)):
            self.excite_ball()
            return
        # 커서 사냥
        dx, dy = cx - self.fx, cy - self.fy
        if (s["b_hunt"] and self.cspeed > 700 and abs(dx) < 650 and -550 < dy < 60 and self.st["energy"] > 20
                and self.st["fun"] < 92 and random.random() < dt * 1.2 * P["play"] and self.cooldown("hunt", 7)):
            self.steps = []
            self.start("hunt", phase="notice")
            return
        # 얼굴 앞에 커서를 가만히 두면 냥펀치
        hx, hy, hr = self.head_screen()
        if (self.act == "pose" and math.hypot(cx - (hx + self.facing * hr * 1.6), cy - hy) < hr * 2.2
                and now - self.last_cmove > 0.8 and random.random() < dt * 0.8 * P["play"] and self.cooldown("swat", 4)):
            self.steps = [("pose", {"kind": "sit", "dur": 2})]
            self.start("swat", dur=1.4)

    def on_pet(self, amount):
        now = time.time()
        P = self.P()
        if now < self.angry_until:
            if self.cooldown("angrypet", 1.5):
                self.emo("anger", 1.2)
                self.hiss()
                self.talk("angry" if now < self.rage_until else "sulk", 1.5)
                if self.s["a_punch"] and not self.air:
                    self.knock_cursor()
            return
        if self.s["annoy_on"] and self.s["a_shed"] and random.random() < 0.5:
            self.shed()
        self.last_pet = now
        self.pet_streak += amount
        limit = 7 / max(0.3, P["sass"]) if P["sass"] > 0.4 else 99
        if self.pet_streak > limit and now > self.angry_until:
            self.pet_streak = 0
            self.angry_until = now + 4
            self.emo("anger", 2)
            self.talk("angry", 2)
            self.st["affection"] = max(0, self.st["affection"] - 3)
            if not self.air and self.act != "sleep":
                p = self.plat or self.plats[0]
                x = self.fx + (-self.facing) * 250
                self.plan([("swat", {"dur": 1.0}),
                           ("walk", {"x": max(p["x1"] + 20, min(p["x2"] - 20, x)), "run": True}),
                           ("pose", {"kind": "loaf", "dur": 6, "sulk": True})])
            return
        self.happy_until = now + 1.2
        self.st["fun"] = min(100, self.st["fun"] + 2)
        self.st["affection"] = min(100, self.st["affection"] + 0.6)
        if random.random() < 0.5:
            self.spawn_hearts(1)
        if self.cooldown("petxp", 3):
            self.add_xp(1)
        if self.cooldown("petsay", 6):
            self.talk("pet", 1.6, 0.6)
        if self.act == "pose":
            self.ad["dur"] = max(self.ad.get("dur", 0), now - self.at0 + 2.5)
        elif self.act == "walk" and not self.ad.get("zoom") and not self.steps:
            self.start("pose", kind="sit", dur=3)

    def on_user_return(self):
        if not self.s["b_wait"] or self.act == "held":
            return
        cx, cy = self.cur
        p = self.plat_under(cx, cy)
        self.emo("heart", 2)
        self.meow("greet")
        self.st["affection"] = min(100, self.st["affection"] + 2)
        self.plan(self.path_to(cx - 70, p["h"], run=True) + [("pose", {"kind": "sit", "dur": 5, "love": True})])

    # ── 행동들 (a_*) ── 각 함수는 끝나면 self.next() 호출
    def face_cursor(self, now, delay=1.0):
        side = 1 if self.cur[0] > self.fx else -1
        if side != self.facing and abs(self.cur[0] - self.fx) > 40:
            if self.turn_t == 0:
                self.turn_t = now
            elif now - self.turn_t > delay:
                self.facing = side
                self.turn_t = 0
        else:
            self.turn_t = 0

    def a_pose(self, dt, now):
        ad = self.ad
        if ad.get("edge") and self.plat and "turned" not in ad:
            mid = (self.plat["x1"] + self.plat["x2"]) / 2
            self.facing = 1 if self.fx > mid else -1
            ad["turned"] = True
        if not ad.get("edge") and not ad.get("sulk"):
            self.face_cursor(now, 1.2 if ad.get("kind") != "loaf" else 3)
        if ad.get("love") and "said" not in ad:
            ad["said"] = True
            self.emo("heart", 2)
            self.spawn_hearts(2)
        if ad.get("beg") and "said" not in ad:
            ad["said"] = True
            self.emo("food", 2)
            self.meow("hungry")
        if now - self.at0 > ad.get("dur", 3):
            self.next()

    def a_walk(self, dt, now):
        p = self.plat
        if self.air:
            return
        if p is None:
            return self.next()
        tx = max(p["x1"] + 12, min(p["x2"] - 12, self.ad["x"]))
        run = self.ad.get("run")
        sp = self.walk_speed() * ((3.3 if self.ad.get("zoom") else 2.5) if run else 1.0)
        if now < self.rage_until:
            sp *= 1.4
        d = tx - self.fx
        if abs(d) < 4 or now - self.at0 > 25:
            return self.next()
        self.facing = 1 if d > 0 else -1
        step = min(abs(d), sp * dt)
        self.fx += step * self.facing
        self.footprint()

    def a_jump(self, dt, now):
        ad = self.ad
        if "phase" not in ad:
            ad["phase"] = "prep"
            tx = ad["x"]
            self.facing = 1 if tx > self.fx else -1
        if ad["phase"] == "prep":
            if self.air:
                return
            if now - self.at0 > 0.25:
                h = ad["h"]
                if h is None:
                    ty = self.wa[3]
                    tx = max(self.wa[0] + 20, min(self.wa[2] - 20, ad["x"]))
                else:
                    ps = [p for p in self.plats if p["h"] == h]
                    if not ps:
                        return self.next()
                    p = min(ps, key=lambda q: 0 if q["x1"] <= ad["x"] <= q["x2"] else min(abs(q["x1"] - ad["x"]), abs(q["x2"] - ad["x"])))
                    tx, ty = max(p["x1"] + 15, min(p["x2"] - 15, ad["x"])), p["y"]
                if abs(tx - self.fx) < 3 and abs(ty - self.fy) < 3:
                    return self.next()
                self.launch(tx, ty)
                ad["phase"] = "air"
        elif ad["phase"] == "air":
            if not self.air:
                ad["phase"], ad["t"] = "land", now
                self.footprint(force=True)
        elif now - ad["t"] > 0.12:
            self.next()

    def a_land_wait(self, dt, now):
        if not self.air:
            if "t" not in self.ad:
                self.ad["t"] = now
            elif now - self.ad["t"] > 0.15:
                self.next()

    def a_held(self, dt, now):
        cx, cy = self.cur
        _, meta = self.photo(("held", 0, (0, 0), "half", 0, "flat", False, True))
        hx, hy, hr = meta
        self.fx = cx
        self.fy = cy + ((GY + 1) - (hy + hr * 0.8)) * self.z

    def a_sleep(self, dt, now):
        if now - self.at0 > self.ad.get("dur", 30) or (self.ad.get("wait") and self.idle_sec < 1):
            self.next()

    def a_groom(self, dt, now):
        if now - self.at0 > self.ad.get("dur", 4):
            self.next()

    def a_stretch(self, dt, now):
        if now - self.at0 > 1.8:
            self.next()

    def a_yawn(self, dt, now):
        if now - self.at0 > 1.3:
            self.next()

    def a_swat(self, dt, now):
        self.face_cursor(now, 0.1)
        if (self.s["annoy_on"] and self.s["a_punch"] and not self.ad.get("hit") and now - self.at0 > 0.5
                and not self.air):
            hx, hy, hr = self.head_screen()
            cx, cy = self.cur
            if math.hypot(cx - (hx + self.facing * hr * 1.6), cy - hy) < hr * 3.2:
                self.ad["hit"] = True
                self.knock_cursor()
                self.talk("punch", 1.0)
        if now - self.at0 > self.ad.get("dur", 1.4):
            self.next()

    def a_eat(self, dt, now):
        b, ad = self.bowl, self.ad
        if self.air:
            return
        if not b or b.air or b.held:
            return self.next()
        if b.food <= 0.02 and "init" not in ad:
            self.emo("?", 1.0)
            self.talk("bowl", 2)
            return self.next()
        mx = self.mouth_off("eat")[0] + 2 * self.z
        tries = ad.get("tries", 0)
        if "init" not in ad:
            if not self.same_plat(b.h) or abs(abs(b.x - self.fx) - mx) > 70:
                if tries > 3:
                    return self.next()
                self.steps[0:0] = [("chase_bowl", {}), ("eat", {"tries": tries + 1})]
                return self.next()
            ad["init"] = True
            self.facing = 1 if b.x > self.fx else -1
            self.fx = b.x - self.facing * mx
        if abs(b.x - (self.fx + self.facing * mx)) > 50:
            self.emo("!", 1.0)
            if tries <= 3:
                self.steps[0:0] = [("chase_bowl", {}), ("eat", {"tries": tries + 1})]
            return self.next()
        take = min(b.food, dt / 4.5)
        b.food -= take
        self.st["hunger"] = min(100, self.st["hunger"] + take * 65)
        if b.food <= 0.02:
            b.food = 0.0
            self.add_xp(15)
            self.st["fun"] = min(100, self.st["fun"] + 8)
            self.st["affection"] = min(100, self.st["affection"] + 3)
            self.talk("eat", 2.5)
            self.spawn_hearts(2)
            self.steps = [("groom", {"dur": 3}), ("pose", {"kind": "sit", "dur": 3})]
            self.next()

    def on_ball_grab(self):
        if self.act in ("held",) or time.time() < self.angry_until:
            return
        if self.act != "chase_ball":
            self.emo("!", 1.0)
            self.steps = []
            self.start("chase_ball", bats=0, maxbats=random.randint(3, 6))

    def on_ball_release(self, speed, moved):
        b = self.ball
        if moved < 5:   # 클릭 = 톡 던져주기
            b.kick(random.choice([-1, 1]) * random.uniform(250, 450), -random.uniform(500, 800))
        self.excite_ball(big=speed > 1200)

    def excite_ball(self, big=False):
        if self.act == "held" or time.time() < self.angry_until or not self.ball:
            return
        if self.act == "sleep" and random.random() < 0.5:
            self.emo("?", 1.2)
            return
        self.emo("!", 1.0)
        self.meow()
        self.talk("ball", 1.5, 0.8)
        if big:
            self.spawn_hearts(2)
        if self.act != "chase_ball":
            self.steps = []
            self.start("chase_ball", bats=0, maxbats=random.randint(3, 6))

    def end_play(self):
        self.add_xp(10)
        self.st["fun"] = min(100, self.st["fun"] + 30)
        self.st["energy"] = max(0, self.st["energy"] - 8)
        self.st["affection"] = min(100, self.st["affection"] + 2)
        self.emo("note", 2)
        self.talk("ballend", 2)
        self.spawn_hearts(2)
        self.steps = [("pose", {"kind": "sit", "dur": 3})]
        self.next()

    def a_chase_ball(self, dt, now):
        b, ad = self.ball, self.ad
        if not b:
            return self.next()
        t = now - self.at0
        if t > 35 or self.st["energy"] < 6:
            return self.end_play()
        dirn = 1 if b.x > self.fx else -1
        if b.held:                          # 들고 있으면 엉덩이 실룩하며 대기
            ad["mode"] = "wait"
            if not self.air:
                self.facing = dirn
            self.at0 = min(self.at0 + dt, now)
            return
        if self.air:                        # 공중에서 잡기
            hx, hy, hr = self.head_screen()
            if not ad.get("caught") and math.hypot(b.x - (hx + self.facing * hr), (b.y - b.hh / 2) - hy) < hr * 2.0 + b.w / 2:
                ad["caught"] = True
                b.vx, b.vy = self.vx * 0.25 + self.facing * 120, max(b.vy, 250)
                self.emo("note", 1.0)
                self.talk("ballhit", 1.0, 0.5)
                self.st["fun"] = min(100, self.st["fun"] + 5)
            return
        ad["caught"] = False
        p = self.plat or self.plats[0]
        # 공이 다른 곳(창 위/바닥)에 멈춰 있으면 점프해서 따라감
        if not b.air and b.h != p["h"]:
            if ad.get("leaps", 0) >= 4 or (b.h is not None and not self.s["b_climb"]):
                self.emo("sweat", 1.5)
                self.say("치… 못 가겠다냥", 2)
                return self.end_play()
            if self.cooldown("balljump", 0.6):
                ps = [q for q in self.plats if q["h"] == b.h] if b.h is not None else [self.plats[0]]
                if ps:
                    q = min(ps, key=lambda q: 0 if q["x1"] <= b.x <= q["x2"] else min(abs(q["x1"] - b.x), abs(q["x2"] - b.x)))
                    tx = max(q["x1"] + 15, min(q["x2"] - 15, b.x - dirn * 45))
                    self.launch(tx, q["y"])
                    ad["mode"] = "leap"
                    ad["leaps"] = ad.get("leaps", 0) + 1
                else:
                    ad["leaps"] = ad.get("leaps", 0) + 1
            return
        ad["leaps"] = 0
        # 날아오는 공은 점프해서 덮치기
        if b.air and self.cooldown("ballpounce", 0.8):
            T = 0.35
            px_ = b.x + b.vx * T
            py_ = (b.y - b.hh / 2) + b.vy * T + 0.5 * GRAV * T * T
            if abs(px_ - self.fx) < 450 and self.fy - 480 < py_ < self.fy - 15:
                mx, my = self.mouth_off("jump")
                self.facing = 1 if px_ > self.fx else -1
                self.launch(px_ - mx * self.facing, py_ - my, t=T + 0.05)
                ad["mode"] = "pounce"
                return
        # 달려가기
        mx = self.mouth_off("stalk")[0]
        target = max(p["x1"] + 12, min(p["x2"] - 12, b.x - dirn * (mx + 2 * self.z)))
        d = target - self.fx
        if abs(d) > 10 or b.air or abs(b.vx) > 150:
            ad["mode"] = "run"
            ad["run"] = abs(d) > 140
            self.facing = (1 if d > 0 else -1) if abs(d) > 10 else dirn
            sp = self.walk_speed() * (2.9 if ad["run"] else 1.4)
            self.fx += math.copysign(min(abs(d), sp * dt), d)
            self.footprint()
            return
        # 공 앞에 도착 → 툭툭 치기
        self.facing = dirn
        if ad.get("mode") != "bat":
            ad["mode"], ad["bt"] = "bat", now
        elif now - ad["bt"] > 0.45:
            ad["bats"] = ad.get("bats", 0) + 1
            if ad["bats"] > ad.get("maxbats", 4):
                return self.end_play()
            if random.random() < 0.4:
                b.kick(dirn * random.uniform(200, 550), -random.uniform(650, 1050))
            else:
                b.kick(dirn * random.uniform(450, 1000) * random.choice([1, 1, 1, -0.6]), -random.uniform(80, 280))
            self.emo("note", 0.7)
            self.talk("ballhit", 0.9, 0.3)
            self.st["fun"] = min(100, self.st["fun"] + 4)
            ad["mode"] = "run"

    def a_follow(self, dt, now):
        cx, cy = self.cur
        if now - self.at0 > self.ad.get("dur", 12):
            return self.next()
        target = self.plat_under(cx, cy)
        side = -1 if cx > self.fx else 1
        tx = cx + side * 80
        if not self.same_plat(target["h"]) and abs(cy - self.fy) > 60 and self.cooldown("followjump", 1.5):
            self.steps = [("jump", {"x": tx, "h": target["h"]}), ("follow", {"dur": max(2, self.ad["dur"] - (now - self.at0))})]
            return self.next()
        p = self.plat
        if p is None:
            return
        tx = max(p["x1"] + 12, min(p["x2"] - 12, tx))
        d = tx - self.fx
        if abs(d) < 25:
            self.ad["moving"] = False
            self.face_cursor(now, 0.4)
            return
        self.ad["moving"] = True
        self.ad["run"] = abs(d) > 300
        sp = self.walk_speed() * (2.5 if self.ad["run"] else 1.1)
        self.facing = 1 if d > 0 else -1
        self.fx += min(abs(d), sp * dt) * self.facing
        self.footprint()

    def a_hunt(self, dt, now):
        ad = self.ad
        cx, cy = self.cur
        ph = ad["phase"]
        t = now - self.at0
        if ph == "notice":
            self.facing = 1 if cx > self.fx else -1
            if "e" not in ad:
                ad["e"] = True
                self.emo("!", 0.8)
            if t > 0.6:
                ad["phase"] = "stalk"
                self.at0 = now
        elif ph == "stalk":
            if self.air:
                return
            p = self.plat or self.plats[0]
            want = cx - (1 if cx > self.fx else -1) * 260
            tx = max(p["x1"] + 12, min(p["x2"] - 12, want))
            d = tx - self.fx
            self.facing = 1 if cx > self.fx else -1
            ad["moving"] = abs(d) > 4
            if ad["moving"]:
                self.fx += math.copysign(min(abs(d), self.walk_speed() * 0.55 * dt), d)
            dist = math.hypot(cx - self.fx, cy - self.fy)
            if dist > 1100:
                self.emo("?", 1.2)
                self.talk("miss", 1.5, 0.5)
                return self.next()
            if (abs(d) < 8 and dist < 650) or t > 4:
                ad["phase"] = "wiggle"
                self.at0 = now
        elif ph == "wiggle":
            self.facing = 1 if cx > self.fx else -1
            if t > 0.8:
                mx, my = self.mouth_off("jump")
                self.launch(cx - mx * self.facing, cy - my, t=max(0.35, min(0.7, math.hypot(cx - self.fx, cy - self.fy) / 1300)))
                ad["phase"] = "air"
                ad["caught"] = False
        elif ph == "air":
            if self.air:
                hx, hy, hr = self.head_screen()
                mx = hx + self.facing * hr
                if math.hypot(cx - mx, cy - hy) < hr * 2.2 + 10:
                    ad["caught"] = True
            else:
                if ad["caught"]:
                    self.emo("note", 1.5)
                    self.talk("caught", 2)
                    self.st["fun"] = min(100, self.st["fun"] + 22)
                    self.add_xp(3)
                    self.steps = [("swat", {"dur": 1.0}), ("pose", {"kind": "sit", "dur": 3})]
                else:
                    self.emo("?", 1.2)
                    self.talk("miss", 1.5, 0.5)
                    self.st["fun"] = min(100, self.st["fun"] + 8)
                    self.steps = [("pose", {"kind": "sit", "dur": 2.5})]
                self.next()

    # ── 괴롭히기 ──
    def night(self):
        return 2 <= time.localtime().tm_hour < 5

    def annoy_tick(self, dt, now):
        s = self.s
        if (not s["annoy_on"] or self.act not in ("pose", "walk") or self.air or now < self.angry_until
                or (self.steps and self.act == "walk")):
            return
        mean = [0, 150, 60, 25][int(s["annoy_level"])]
        if self.night():
            mean /= 2
        if mean and random.random() < dt / mean:
            self.do_annoy()

    def do_annoy(self, kind=None):
        s = self.s
        if self.act == "held" or self.air:
            return
        opts = [k for k in ("steal", "zoomies", "push", "punch", "lie", "scratch", "knock", "hairball") if s["a_" + k]]
        if kind is None:
            if not opts:
                return
            if self.night() and "zoomies" in opts:
                opts += ["zoomies"] * 3
            kind = random.choice(opts)
        if kind == "steal":
            self.meow("steal")
            self.emo("!", 0.8)
            self.steps = []
            self.start("steal", phase="prep", tries=0)
        elif kind == "zoomies":
            self.meow()
            self.say("새벽 우다다!!" if self.night() else "우다다다다!", 2)
            self.plan(self.zoomies_plan() + [("pose", {"kind": "sit", "dur": 2})])
        elif kind == "push":
            self.start_push()
        elif kind == "punch":
            self.emo("!", 0.8)
            self.plan([("punch", {"n": random.randint(2, 4)}), ("pose", {"kind": "sit", "dur": 2})])
        elif kind == "lie":
            cx, cy = self.cur
            p = self.plat_under(cx, cy)
            self.plan(self.path_to(cx, p["h"], run=True) + [("liecursor", {})])
        elif kind == "scratch":
            self.plan([("scratch_any", {}), ("pose", {"kind": "sit", "dur": 2})])
        elif kind == "knock":
            self.start_knock()
        elif kind == "hairball":
            self.plan([("hairball", {}), ("pose", {"kind": "sit", "dur": 2})])
        elif kind == "rage":
            self.rage()

    def drop_cursor(self):
        if self.ad.get("grab"):
            self.ad["grab"] = False

    def a_steal(self, dt, now):
        ad = self.ad
        cx, cy = self.cur
        t = now - self.at0
        if ad.get("grab"):
            mx, my = self.mouth_off("walk" if not self.air else "jump")
            set_cursor(self.fx + mx * self.facing, self.fy + my)
        ph = ad["phase"]
        if ph == "prep":
            if self.air:
                return
            self.facing = 1 if cx > self.fx else -1
            if t > 0.45:
                mx, my = self.mouth_off("jump")
                self.launch(cx - mx * self.facing, cy - my,
                            t=max(0.35, min(0.75, math.hypot(cx - self.fx, cy - self.fy) / 1200)))
                ad["phase"] = "air"
        elif ph == "air":
            if self.air:
                if not ad.get("grab"):
                    hx, hy, hr = self.head_screen()
                    if math.hypot(cx - (hx + self.facing * hr), cy - hy) < hr * 2.5 + 14:
                        ad["grab"] = True
                        self.emo("note", 1.0)
            else:
                if ad.get("grab"):
                    p = self.plat or self.plats[0]
                    far = p["x1"] + 20 if self.fx > (p["x1"] + p["x2"]) / 2 else p["x2"] - 20
                    ad["phase"], ad["tx"] = "run", far
                    self.at0 = now
                    self.talk("caught", 2)
                else:
                    ad["tries"] += 1
                    if ad["tries"] >= 2:
                        self.emo("?", 1.2)
                        self.talk("miss", 1.5)
                        return self.next()
                    ad["phase"] = "prep"
                    self.at0 = now
        elif ph == "run":
            p = self.plat
            if self.air or p is None:
                return
            d = ad["tx"] - self.fx
            self.facing = 1 if d > 0 else -1
            self.fx += math.copysign(min(abs(d), self.walk_speed() * 2.8 * dt), d)
            self.footprint()
            if abs(d) < 5 or t > 3.5 or not ad.get("grab"):
                if ad.get("grab"):
                    self.say("흐흐흐 내 거다냥", 2.5)
                ad["grab"] = False
                self.steps.insert(0, ("pose", {"kind": "sit", "dur": 3}))
                self.next()

    def start_push(self):
        ps = [p for p in self.plats if p["h"] is not None and p["x2"] - p["x1"] > 200]
        if not ps:
            self.say("밀 창이 없다냥", 2)
            return
        p = random.choice(ps)
        l, t, r, b = self.wa
        rc = frame_rect(p["h"])
        if not rc:
            return
        dirn = -1 if (rc[0] + rc[2]) / 2 > (l + r) / 2 else 1
        self.meow("push")
        x = (p["x1"] + 40) if dirn > 0 else (p["x2"] - 40)
        self.plan(self.path_to(x, p["h"]) + [("surf", {"h": p["h"], "dir": dirn})])

    def a_surf(self, dt, now):
        h = self.ad["h"]
        if self.air:
            return
        if not self.same_plat(h):
            return self.next()
        rc = frame_rect(h)
        l, t, r, b = self.wa
        dirn = self.ad["dir"]
        self.facing = dirn
        if not rc or now - self.at0 > 2.6 or (dirn > 0 and rc[2] >= r - 6) or (dirn < 0 and rc[0] <= l + 6):
            self.say("비켰군!", 2)
            self.steps = [("pose", {"kind": "sit", "dur": 3, "edge": False})]
            return self.next()
        mv = int(dirn * 300 * dt) or dirn
        rr = raw_rect(h)
        if rr:
            user32.SetWindowPos(h, None, rr[0] + mv, rr[1], 0, 0, SWP)

    # ── 밥그릇 / 분노 모드 ──
    def on_bowl_grab(self):
        if self.act == "eat":
            self.emo("!", 1.0)
            self.say("냥?! 내 밥!", 1.5)

    def on_bowl_release(self, speed, moved):
        b = self.bowl
        if moved < 5:
            return self.feed()
        if self.s["b_rage"] and speed > 900:
            return self.rage()
        if self.act == "eat" or (b.food > 0.02 and self.st["hunger"] < 60 and moved > 120):
            self.emo("anger", 1.5)
            self.say("내 밥 어디 가!", 1.5)
            self.plan([("chase_bowl", {}), ("eat", {})])

    def on_bowl_bounce(self):
        if time.time() > self.rage_until:
            self.emo("!", 0.6)

    def hiss(self):
        self.meow_until = time.time() + 1.0
        if self.s["a_sound"]:
            def run():
                try:
                    import winsound
                    for f, d in ((320, 70), (260, 70), (210, 110), (180, 140)):
                        winsound.Beep(f, d)
                except Exception:
                    pass
            threading.Thread(target=run, daemon=True).start()

    def rage(self):
        if self.act == "held":
            return
        now = time.time()
        self.rage_until = now + 22
        self.angry_until = now + 75
        self.st["affection"] = max(0, self.st["affection"] - 12)
        self.hiss()
        self.say(random.choice(SAY["rage"]), 2.5)
        self.emo("anger", 3)
        steps = [("rage_hiss", {"dur": 1.4}), ("chase_bowl", {}), ("swat_bowl", {}), ("zoom_rage", {}),
                 ("punch", {"n": 3}), ("scratch_any", {}), ("steal", {"phase": "prep", "tries": 0})]
        if self.s["a_hairball"]:
            steps.append(("hairball", {}))
        steps.append(("pose", {"kind": "loaf", "dur": 15, "sulk": True}))
        self.plan(steps)

    def a_rage_hiss(self, dt, now):
        if self.air:
            return
        if self.bowl:
            self.facing = 1 if self.bowl.x > self.fx else -1
        if self.s["annoy_on"] and self.s["a_shed"] and random.random() < dt * 8:
            self.shed()
        if now - self.at0 > self.ad.get("dur", 1.2):
            self.next()

    def a_chase_bowl(self, dt, now):
        b = self.bowl
        if not b:
            return self.next()
        if b.air or b.held:
            self.facing = 1 if b.x > self.fx else -1
            if now - self.at0 > 6:
                self.next()
            return
        if self.air:
            return
        side = 1 if b.x > self.fx else -1
        tx = b.x - side * (self.mouth_off("eat")[0] + 2 * self.z)
        self.steps[0:0] = self.path_to(tx, b.h, run=True)
        self.next()

    def a_swat_bowl(self, dt, now):
        b = self.bowl
        if self.air:
            return
        if not b:
            return self.next()
        t = now - self.at0
        if not self.ad.get("hit"):
            self.facing = 1 if b.x > self.fx else -1
            if t > 0.45:
                self.ad["hit"] = True
                if abs(b.x - self.fx) < 220 and not b.held and not b.air:
                    b.kick(self.facing * random.uniform(800, 1200), -random.uniform(500, 850))
                    self.say("흥!!", 1.2)
        if t > 1.0:
            self.next()

    def a_zoom_rage(self, dt, now):
        self.steps[0:0] = self.zoomies_plan()[:4]
        self.next()

    def knock_cursor(self):
        cx, cy = self.cur
        l, t, r, b = self.wa
        nx = max(l + 5, min(r - 5, cx + self.facing * random.uniform(160, 340)))
        ny = max(t + 5, min(b - 5, cy - random.uniform(40, 180)))
        set_cursor(nx, ny)
        self.cur = (nx, ny)

    def a_punch(self, dt, now):
        ad = self.ad
        ph = ad.setdefault("phase", "prep")
        cx, cy = self.cur
        t = now - self.at0
        if t > 12:
            return self.next()
        if ph == "prep":
            if self.air:
                return
            self.facing = 1 if cx > self.fx else -1
            if t > 0.35:
                mx, my = self.mouth_off("jump")
                d = math.hypot(cx - self.fx, cy - self.fy)
                self.launch(cx - (mx + 8) * self.facing, cy - my, t=max(0.35, min(0.7, d / 1300)))
                ad["phase"], ad["hit"] = "air", False
        elif ph == "air":
            if self.air:
                if not ad["hit"]:
                    hx, hy, hr = self.head_screen()
                    if math.hypot(cx - (hx + self.facing * hr), cy - hy) < hr * 2.6 + 18:
                        ad["hit"] = True
                        self.knock_cursor()
                        self.emo("anger" if time.time() < self.rage_until else "note", 0.8)
                        self.talk("punch", 1.0)
            else:
                ad["n"] = ad.get("n", 1) - 1
                if ad["n"] <= 0:
                    return self.next()
                ad["phase"] = "prep"
                self.at0 = now - 0.1

    def a_scratch_any(self, dt, now):
        if self.air:
            return
        ps = [p for p in self.plats if p["h"] is not None and p["x2"] - p["x1"] > 120]
        if not ps:
            return self.next()
        p = min(ps, key=lambda q: abs((q["x1"] + q["x2"]) / 2 - self.fx))
        x = min(max(self.fx, p["x1"] + 40), p["x2"] - 40)
        self.steps[0:0] = self.path_to(x, p["h"], run=True) + [("scratch", {"h": p["h"]})]
        self.next()

    def a_scratch(self, dt, now):
        ad, h = self.ad, self.ad["h"]
        if self.air:
            return
        if not self.same_plat(h):
            return self.next()
        t = now - self.at0
        if "orig" not in ad:
            rr = raw_rect(h)
            if not rr:
                return self.next()
            ad["orig"], ad["m"] = rr, -1
            self.talk("scratch", 2)
        ox, oy = ad["orig"][0], ad["orig"][1]
        if t > 2.4:
            user32.SetWindowPos(h, None, ox, oy, 0, 0, SWP)
            return self.next()
        user32.SetWindowPos(h, None, ox + int(math.sin(t * 55) * 7), oy, 0, 0, SWP)
        if int(t / 0.35) != ad["m"]:
            ad["m"] = int(t / 0.35)
            px = max(2, self.z // 2 + 1)
            self.mess.add(SCRATCH, self.fx + self.facing * random.uniform(2, 14) * self.z - 5 * px,
                          self.fy + random.uniform(4, 40), px, "#8a2f25", 60)

    def start_knock(self):
        ps = [p for p in self.plats if p["h"] is not None and p["x2"] - p["x1"] > 120]
        if not ps:
            self.say("떨어뜨릴 게 없다냥", 2)
            return
        p = random.choice(ps)
        left = abs(self.fx - p["x1"]) < abs(self.fx - p["x2"])
        edge = p["x1"] + 25 if left else p["x2"] - 25
        self.plan(self.path_to(edge, p["h"]) + [("knock", {"h": p["h"], "out": -1 if left else 1}),
                                                ("land_wait", {}), ("pose", {"kind": "sit", "dur": 3})])

    def a_knock(self, dt, now):
        ad, h = self.ad, self.ad["h"]
        ph = ad.setdefault("phase", "swat")
        if ph == "swat":
            if self.air:
                return
            if not self.same_plat(h):
                return self.next()
            self.facing = -ad["out"]
            if now - self.at0 > 1.1:
                wp = WINDOWPLACEMENT()
                wp.length = ctypes.sizeof(wp)
                rr = raw_rect(h)
                if not rr or not user32.GetWindowPlacement(h, ctypes.byref(wp)):
                    return self.next()
                ad.update(phase="drop", wp=wp, rr=rr, t0=now)
                self.facing = ad["out"]
                self.launch(self.fx + ad["out"] * 160, self.wa[3], t=0.6)
                self.say(random.choice(SAY["knock"]), 2)
        else:
            k = min(1.0, (now - ad["t0"]) / 0.45)
            rr = ad["rr"]
            user32.SetWindowPos(h, None, rr[0], int(rr[1] + 700 * k * k), 0, 0, SWP)
            if k >= 1:
                wp = ad["wp"]
                wp.showCmd = 7  # 최소화 (원래 위치 기억)
                user32.SetWindowPlacement(h, ctypes.byref(wp))
                self.next()

    def a_liecursor(self, dt, now):
        ad = self.ad
        if self.air:
            return
        if "pin" not in ad:
            ad["pin"] = (self.fx, self.fy - 5 * self.z)
            ad["grab"] = True
            self.talk("lie", 2.5)
            set_cursor(*ad["pin"])
        if not ad.get("grab") or now - self.at0 > 6.5:
            ad["grab"] = False
            return self.next()
        cx, cy = self.cur
        px, py = ad["pin"]
        if math.hypot(cx - px, cy - py) > 10:
            set_cursor(px + (cx - px) * 0.25, py + (cy - py) * 0.25)

    def a_hairball(self, dt, now):
        if self.air:
            return
        if "said" not in self.ad:
            self.ad["said"] = True
            self.say(random.choice(SAY["hairball"]), 1.8)
        if now - self.at0 > 2.0:
            self.hairballs = [hb for hb in self.hairballs if hb.win.winfo_exists()]
            if len(self.hairballs) < 8:
                mx, _ = self.mouth_off("stalk")
                pal = {"h": mix(self.s["fur"], "#000000", 0.35), "H": self.s["fur"], "w": "#cfe8b0"}
                self.hairballs.append(Prop(self, HAIRBALL, pal, max(2, self.z - 1),
                                           self.fx + self.facing * (mx + 5 * self.z), self.fy,
                                           on_click=self.clean_hairball))
            self.say("후련하다냥", 2)
            self.next()

    def clean_hairball(self, prop):
        prop.destroy()
        if random.random() < 0.4:
            self.say("…고맙다냥", 1.5)

    def a_bowlpush(self, dt, now):
        b = self.bowl
        if self.air:
            return
        if not b or b.air or b.held or not self.same_plat(b.h):
            return self.next()
        dirn = self.ad["dir"]
        self.facing = dirn
        t = now - self.at0
        mx = self.mouth_off("walk")[0] + 3 * self.z
        p = self.plat
        nx = self.fx + dirn * self.walk_speed() * 0.9 * dt
        if not (p["x1"] + 20 < nx + dirn * mx < p["x2"] - 20) or t > 3.2 or abs(b.x - self.cur[0]) < 50:
            self.meow("bowl")
            self.emo("food", 2)
            return self.next()
        self.fx = nx
        b.x = self.fx + dirn * mx
        self.footprint()
        if int(t / 0.9) != self.ad.get("m", -1):
            self.ad["m"] = int(t / 0.9)
            self.meow_until = now + 0.4
            self.emo("food", 0.8)

    # ── 창 위의 밥그릇 ──
    def on_bowl_landed(self):
        b = self.bowl
        if (not b or b.h is None or self.act in ("held", "reach_bowl", "bowlknock", "eat", "chase_bowl", "swat_bowl")
                or time.time() < self.rage_until or not self.cooldown("bowlup", 1.5)):
            return
        self.emo("!", 1.0)
        self.say(random.choice(["내 밥그릇!", "저기 왜 있어?!", "가지러 간다냥", "거기 놓지 마!"]), 2)
        self.plan([("reach_bowl", {})])

    def fail_count(self, p):
        h = self.fy - p["y"]
        if h <= 0:
            return 0
        ability = (120 + 100 * self.age()) * self.z     # 고양이는 점프 장인. 아기만 살짝 서툼
        if h > ability * 1.6:
            return 2 if self.age() < 0.3 else 1
        if h > ability:
            return 1
        return 1 if random.random() < 0.1 else 0       # 가끔 귀엽게 한 번 미끄러짐

    def a_reach_bowl(self, dt, now):
        b, ad = self.bowl, self.ad
        if not b or b.held:
            return self.next()
        if b.air or self.air:
            return
        if b.h is None or self.same_plat(b.h):
            if b.food > 0.02 and self.st["hunger"] < 95:
                self.steps[0:0] = self.make_plan("eatbowl")
            elif b.h is not None:
                self.steps[0:0] = [("bowlknock", {})]
            return self.next()
        ps = [p for p in self.plats if p["h"] == b.h and p["x1"] - 5 <= b.x <= p["x2"] + 5]
        if not ps:
            if now - self.at0 > 4:
                return self.next()
            return
        p = ps[0]
        side = 1 if self.fx > b.x else -1           # 고양이가 그릇의 어느 쪽에 있나
        ph = ad.setdefault("phase", "approach")
        if ph == "approach":
            cur = self.plat or self.plats[0]
            tx = max(cur["x1"] + 12, min(cur["x2"] - 12, b.x + side * 70))
            d = tx - self.fx
            if abs(d) > 6 and now - self.at0 < 15:
                ad["moving"] = True
                ad["run"] = abs(d) > 250
                self.facing = 1 if d > 0 else -1
                self.fx += math.copysign(min(abs(d), self.walk_speed() * (2.3 if ad["run"] else 1.1) * dt), d)
                self.footprint()
                return
            ad["moving"] = False
            if "fails" not in ad:
                ad["fails"] = self.fail_count(p)
            if not self.s["b_climb"]:
                self.emo("food", 2)
                self.say("내려줘…", 2)
                self.steps[0:0] = [("pose", {"kind": "sit", "dur": 5, "beg": True})]
                return self.next()
            ad["phase"], ad["t"] = "aim", now
        elif ph == "aim":
            self.facing = 1 if b.x > self.fx else -1
            if now - ad["t"] > 0.8:
                if ad["fails"] > 0:
                    ad["fails"] -= 1
                    reach = (self.fy - p["y"]) * random.uniform(0.45, 0.85)
                    t_air = 2 * math.sqrt(2 * reach / GRAV)
                    self.vy = -math.sqrt(2 * GRAV * reach)
                    self.vx = (b.x - self.fx) * 0.25 / t_air
                    self.air, self.air_kind, self.plat, self.ride_left = True, "jump", None, None
                    ad["phase"] = "failing"
                else:
                    ad["leaps"] = ad.get("leaps", 0) + 1
                    if ad["leaps"] > 3:
                        self.emo("sweat", 1.5)
                        self.say("치… 내려줘", 2)
                        return self.next()
                    tx = max(p["x1"] + 15, min(p["x2"] - 15, b.x + side * 55))
                    self.launch(tx, p["y"])
                    ad["phase"] = "leap"
        elif ph == "failing":
            self.emo("sweat", 1.2)
            self.say(random.choice(["으앗", "높다…", "끄응", "한 번 더!"]), 1.3)
            if self.s["annoy_on"] and self.s["a_shed"]:
                self.shed()
            ad["phase"], ad["t"] = "aim", now + 0.5
        elif ph == "leap":
            self.say(random.choice(["끙차!", "올라왔다냥"]), 1.3)
            ad["phase"] = "approach"

    def a_bowlknock(self, dt, now):
        """창 위의 빈 그릇은 쳐다보다가 밀어서 떨어뜨린다"""
        b, ad = self.bowl, self.ad
        if self.air:
            return
        if not b or b.held:
            return self.next()
        p = self.plat
        if "dir" not in ad:
            if b.air or not self.same_plat(b.h) or p is None:
                return self.next()
            ad["dir"] = -1 if (b.x - p["x1"]) < (p["x2"] - b.x) else 1
            ad["phase"] = "go"
            self.say(random.choice(["흠…", "이거 필요 없지?", "…"]), 1.5)
        d = ad["dir"]
        mx = self.mouth_off("walk")[0] + 3 * self.z
        ph = ad["phase"]
        if ph == "go":
            if b.air or not self.same_plat(b.h):
                return self.next()
            dx = b.x - d * mx - self.fx
            if abs(dx) > 5 and now - self.at0 < 10:
                ad["moving"] = True
                self.facing = 1 if dx > 0 else -1
                self.fx += math.copysign(min(abs(dx), self.walk_speed() * 1.2 * dt), dx)
                return
            ad["moving"] = False
            ad["phase"], ad["t"] = "stare", now
        elif ph == "stare":
            self.facing = d
            if now - ad["t"] > 1.3:
                ad["phase"] = "push"
        elif ph == "push":
            self.facing = d
            if b.air:
                self.say(random.choice(SAY["knock"]), 2)
                ad["phase"], ad["t"] = "watch", now
                return
            nx = self.fx + d * self.walk_speed() * 0.5 * dt
            if p["x1"] + 12 <= nx <= p["x2"] - 12:
                self.fx = nx
                b.x = self.fx + d * mx
            else:
                b.kick(d * 260, -160)
        elif ph == "watch":
            self.facing = d
            if now - ad["t"] > 2.2:
                self.next()

    # ── 발자국 · 털 ──
    def footprint(self, force=False):
        if self.air:
            return
        z = self.z
        fx, fy = self.fx + self.facing * 4 * z, self.fy
        if force or math.hypot(fx - self.last_print[0], fy - self.last_print[1]) > 11 * z:
            self.last_print = (fx, fy)
            if self.s["a_prints"]:
                self.mess.paw(fx, fy, max(2, z // 2 + 1))
            if self.s["annoy_on"] and self.s["a_shed"] and random.random() < (0.7 if time.time() < self.rage_until else 0.15):
                self.shed()

    def shed(self):
        x1, y1, x2, y2 = self.cat_box()
        self.mess.tuft(random.uniform(x1, x2), random.uniform(y1 + (y2 - y1) * 0.3, y2 - 4), max(2, self.z // 2 + 1))

    # ── 그리기 ──
    def anim(self, now):
        """현재 상태 → 렌더 스펙"""
        act, ad = self.act, self.ad
        cx, cy = self.cur
        hx, hy, hr = self.head_screen()
        dx = (cx - hx) * self.facing
        dy = cy - hy
        look = (1 if dx > 50 else (-1 if dx < -50 else 0), -1 if dy < -60 else (1 if dy > 60 else 0))
        blink = (now % 4.3) < 0.14
        happy = now < self.happy_until
        eyes = "happy" if happy else ("closed" if blink else "open")
        ears = "norm"
        if (now % 7.0) < 0.25:
            ears = "perk"
        if now < self.angry_until:
            ears, eyes = "flat", "angry"
        mouth = 1 if now < self.meow_until else 0
        blush = happy or ad.get("love", False)
        wrap = True
        f = 0
        if self.air and act != "held":
            kind = "jump" if self.air_kind == "jump" else "fall"
            f = 0 if self.vy < 0 else 1
            if kind == "fall":
                eyes, ears = "wide", "flat"
            else:
                eyes = "wide" if act in ("hunt", "steal", "chase_ball", "punch") else "open"
        elif act == "held":
            kind, eyes, ears = "held", "half", "flat"
            f = int(now * 2) % 8
        elif act in ("walk", "follow") and (act == "walk" or ad.get("moving")):
            run = ad.get("run")
            kind = "run" if run else "walk"
            f = int(now * (14 if run else 9)) % (6 if run else 8)
            if ad.get("zoom"):
                eyes = "wide"
        elif act == "steal":
            if ad["phase"] == "run" and not self.air:
                kind, f = "run", int(now * 16) % 6
                eyes = "happy"
            else:
                kind, f, eyes, ears = "stalk", int(now * 10) % 2, "wide", "perk"
        elif act == "hunt":
            ph = ad["phase"]
            if ph == "notice":
                kind, eyes, ears, wrap = "sit", "wide", "perk", False
            else:
                kind, eyes, ears = "stalk", "wide", "perk"
                f = int(now * (10 if ph == "wiggle" else 3)) % 2 if (ph == "wiggle" or ad.get("moving")) else 0
            look = (1, look[1])
        elif act == "jump":
            kind = "crouch"
            f = 0
        elif act == "land_wait":
            kind = "crouch"
        elif act == "sleep":
            kind, eyes, f = "sleep", "sleep", int(now * 1.2) % 8
            ears = "norm"
            mouth = 0
        elif act == "groom":
            kind, eyes, mouth, f = "groom", "closed", (3 if int(now * 3) % 2 else 0), int(now * 3) % 2
        elif act == "stretch":
            kind, eyes, mouth = "stretch", "closed", 2
        elif act == "yawn":
            kind, eyes, mouth = "yawn", "closed", 2
        elif act == "swat":
            kind, eyes, ears, f = "swat", "wide", "perk", int(now * 7) % 2
        elif act == "eat":
            kind, eyes, f = "eat", "closed", int(now * 5) % 2
            mouth = f
        elif act == "play":
            t = now - self.at0
            if int(t * 1.5) % 3 == 2:
                kind, f, eyes = "swat", int(now * 8) % 2, "wide"
            else:
                kind, f, eyes, ears = "stalk", int(now * 9) % 2, "wide", "perk"
        elif act == "surf":
            kind, f, eyes = "run", int(now * 14) % 6, "happy"
        elif act in ("chase_bowl", "rage_hiss"):
            kind, wrap = "sit", False
            if act == "rage_hiss":
                eyes, mouth, ears = "angry", 2, "flat"
            else:
                eyes = "wide"
        elif act == "swat_bowl":
            kind, f, eyes, ears = "swat", int(now * 9) % 2, "angry", "flat"
        elif act == "scratch":
            kind, f, eyes = "swat", int(now * 14) % 2, "half"
        elif act == "knock":
            kind, f, eyes = "swat", int(now * 5) % 2, "half"
        elif act == "punch":
            kind, f, eyes, ears = "stalk", int(now * 10) % 2, "wide", "perk"
        elif act == "liecursor":
            kind, eyes, blush = "loaf", "happy", True
        elif act == "hairball":
            kind, eyes, f = "stalk", "closed", int(now * 5) % 2
            mouth = 1 + f
        elif act == "bowlpush":
            kind, f = "walk", int(now * 8) % 8
            mouth = 1 if (now % 0.9) < 0.4 else 0
        elif act == "bite":
            ph = ad.get("phase")
            if ph == "notice":
                kind, eyes, ears, wrap = "sit", "wide", "flat", False
            elif ph == "chomp":
                kind = "stand"
            elif ad.get("mode") == "run":
                kind, f = "run", int(now * 16) % 6
            else:
                kind, f = "stalk", int(now * 10) % 2
            if ph != "notice":
                eyes, ears = "angry", "flat"
        elif act == "chase_ball":
            mode = ad.get("mode")
            if mode == "run":
                kind, f = ("run", int(now * 15) % 6) if ad.get("run") else ("walk", int(now * 11) % 8)
                eyes = "wide"
            elif mode == "bat":
                kind, f, eyes, ears = "swat", int(now * 9) % 2, "wide", "perk"
            else:
                kind, f, eyes, ears = "stalk", int(now * 10) % 2, "wide", "perk"
            if self.ball:
                bx, by = self.ball.x, self.ball.y - self.ball.hh / 2
                ddx, ddy = (bx - hx) * self.facing, by - hy
                look = (1 if ddx > 40 else (-1 if ddx < -40 else 0), -1 if ddy < -50 else (1 if ddy > 50 else 0))
        elif act == "reach_bowl":
            if ad.get("moving"):
                run = ad.get("run")
                kind, f = ("run", int(now * 14) % 6) if run else ("walk", int(now * 9) % 8)
            elif ad.get("phase") == "aim" and now - ad.get("t", now) > 0.25:
                kind, f, eyes, ears = "stalk", int(now * 10) % 2, "wide", "perk"
                look = (1, -1)
            else:
                kind, eyes, wrap, look = "sit", "wide", False, (1, -1)
        elif act == "bowlknock":
            ph = ad.get("phase")
            if ad.get("moving"):
                kind, f = "walk", int(now * 9) % 8
            elif ph == "push":
                kind, f, eyes = "walk", int(now * 5) % 8, "half"
            else:
                kind, eyes, wrap = "sit", "half", False
                look = (1, 1)
        elif act == "follow":
            kind = "sit"
            wrap = False
        else:  # pose
            kind = ad.get("kind", "sit")
            if kind == "sit":
                f = int(now * 1.3) % 8
                wrap = not (self.cspeed > 200 or ad.get("love"))
            if ad.get("sulk"):
                eyes = "half"
                look = (-1, 0)
            if ad.get("edge"):
                look = (1, 1)
        if act == "bite" and ad.get("phase") == "chomp":
            mouth = 2 if int(now * 9) % 2 else 1
            eyes, ears = "angry", "flat"
        if now < self.rage_until and kind != "sleep":
            ears = "flat"
            if eyes not in ("closed", "sleep"):
                eyes = "angry"
        if kind in ("sleep", "stretch", "yawn", "groom", "eat"):
            look = (0, 0)
        return (kind, f, look, eyes, mouth, ears, blush, wrap)

    def photo(self, spec):
        key = (spec, self.facing, self.z, self.stage(), self.sig())
        hit = self.cache.get(key)
        if hit:
            self.cache.move_to_end(key)
            return hit
        kind, f, look, eyes, mouth, ears, blush, wrap = spec
        o = dict(self.s)
        o["_tailwrap"] = wrap
        grid, meta = render(kind, self.age(), f, o, look=look, eyes=eyes, mouth=mouth, ears_st=ears, blush=blush)
        p = to_photo(tk, grid, palette(o), self.z, self.facing == -1)
        self.cache[key] = (p, meta)
        while len(self.cache) > 400:
            self.cache.popitem(last=False)
        return p, meta

    def sig(self):
        s = self.s
        return tuple(s[k] for k in ("fur", "belly", "eye", "spot", "spot2", "pattern", "socks", "collar",
                                    "collar_color", "bowtie", "bow_color", "crown"))

    def draw(self, now):
        cv, z = self.cv, self.z
        sw, sh = GW * z, GH * z
        ww = max(sw, 136 * self.bub_U + 30)
        ox = (ww - sw) // 2
        photo, self.meta = self.photo(self.anim(now))
        if photo is not self.cur_photo:
            cv.itemconfig(self.img_item, image=photo)
            self.cur_photo = photo
        anchor = CX if self.facing == 1 else GW - CX
        sl = self.fx - anchor * z
        if self.act == "rage_hiss":
            sl += random.choice((-z, 0, z))
        st_ = self.fy - (GY + 1) * z
        wx, wy = int(sl - ox), int(st_ - PAD)
        if (ww, sh) != self.size:
            cv.config(width=ww, height=sh + PAD)
            cv.coords(self.img_item, ox, PAD)
            self.size = (ww, sh)
        geo = f"{ww}x{sh + PAD}+{wx}+{wy}"
        if geo != self.geo:
            self.root.geometry(geo)
            self.geo = geo
        cv.delete("fx")
        hx, hy, hr = self.head_screen()
        hx, hy = hx - wx, hy - wy
        px = max(2, z - 1)
        top = hy - hr * 1.9
        if self.act == "sleep":
            for i in range(3):
                ph = (now * 0.6 + i / 3) % 1
                draw_pix(cv, ZZ, hx + self.facing * (hr * 0.8 + ph * hr * 2.0) - 3, top - ph * hr * 2.0,
                         max(1, px - 1 + (i % 2)), "#9cc3ff", "fx")
        self.hearts = [h for h in self.hearts if now - h[0] < 1.4]
        for born, rx in self.hearts:
            a = now - born
            if a >= 0:
                draw_pix(cv, EMO["heart"][0], hx + rx * hr * 2 - 2.5 * px, top - a * hr * 3, px, "#ff5c7a", "fx")
        self.win_xy = (wx, wy)
        self.pops = [q for q in self.pops if now - q[0] < 0.45]
        for born, sx, sy in self.pops:
            a = (now - born) / 0.45
            r = 8 + a * 46
            s = max(2, int(px * (1.6 - a)))
            for i in range(8):
                ang = i * math.pi / 4 + 0.3
                x, y = sx - wx + math.cos(ang) * r, sy - wy + math.sin(ang) * r
                cv.create_rectangle(x - s, y - s, x + s, y + s, fill=("#ffd23f", "#ff8a5c", "#ffffff")[i % 3],
                                    outline="", tags="fx")
        self.bubble_box = None
        if self.bubble and now < self.bubble[1]:
            angry = now < self.rage_until or (self.act == "bite")
            img = self.bubble_img(self.bubble[0], angry)
            bw, bh = img.width(), img.height()
            bx = min(max(hx, bw / 2 + 2), ww - bw / 2 - 2)
            by = max(bh + 1, top - 2)
            cv.create_image(int(bx), int(by), image=img, anchor="s", tags="fx")
            self.bubble_box = (bx - bw / 2, by - bh, bx + bw / 2, by)
        else:
            self.bubble = None
            if self.emote and now < self.emote[1]:
                pat, col = EMO[self.emote[0]]
                bob = math.sin(now * 10) * px * 0.5
                draw_pix(cv, pat, hx - len(pat[0]) * px / 2, top - len(pat) * px - 4 + bob, px, col, "fx")
            else:
                self.emote = None

    def bubble_img(self, text, angry=False):
        key = (text, angry)
        img = self.bub_cache.get(key)
        if img is None:
            img = ImageTk.PhotoImage(bubble_pil(text, self.bub_U, angry), master=self.root)
            self.bub_cache[key] = img
            while len(self.bub_cache) > 60:
                self.bub_cache.popitem(last=False)
        return img

    # ── 설정 ──
    def open_settings(self):
        if self.settings_win and self.settings_win.winfo_exists():
            self.settings_win.lift()
            self.settings_win.focus_force()
            return
        SettingsWindow(self)

    def quit(self):
        try:
            self.save()
            self.mess.clear()
            for p in [self.bowl, self.ball] + self.hairballs:
                if p:
                    p.destroy()
            self.root.destroy()
        except Exception:
            pass

    def run(self):
        self.root.mainloop()


# ───────────────────────── 설정 창 ─────────────────────────
C_BG, C_SIDE, C_CARD = "#f7f1ea", "#efe4d6", "#ffffff"
C_TXT, C_SUB, C_LINE = "#3b3029", "#8c7f74", "#eadfd2"
C_ACC, C_ACC_SOFT, C_HEAD = "#ff8a5c", "#ffe4d6", "#ffe9dc"
BAR_COLORS = {"xp": "#9b7bff", "hunger": "#ff9f43", "fun": "#2ec4b6", "energy": "#4f9dff", "affection": "#ff5c8a"}
T = tr

NAV_ICONS = {
    "status": ([".##.##.", "#######", "#######", ".#####.", "..###..", "...#..."], "#ff5c8a"),
    "look": (["...#...", "..###..", "#######", ".#####.", "..###..", ".##.##.", "##...##"], "#f5b300"),
    "mind": (["#.....#", "##...##", "#######", "#.###.#", "#######", ".#####."], "#9b7bff"),
    "toys": (["..###..", ".#####.", "##.####", "###.###", "####.##", ".#####.", "..###.."], "#e5484d"),
    "annoy": (["...###.", "..###..", ".###...", "######.", "...###.", "..###..", ".##...."], "#ff8a00"),
    "system": (["..#.#..", ".#####.", "##...##", ".#...#.", "##...##", ".#####.", "..#.#.."], "#6b7b8c"),
}

SC = 1.0   # 화면 배율 (설정창 열 때 계산)


def S(v):
    return int(v * SC)


def F(size=10, weight="normal"):
    return (ui_font(), size, weight)


def pix_icon(pat, color, z):
    img = tk.PhotoImage(width=len(pat[0]) * z, height=len(pat) * z)
    for j, row_ in enumerate(pat):
        for i, c in enumerate(row_):
            if c == "#":
                img.put(color, to=(i * z, j * z, (i + 1) * z, (j + 1) * z))
    return img


class Switch(tk.Canvas):
    def __init__(self, parent, var, bg=C_CARD, command=None):
        self.W, self.H = S(40), S(22)
        super().__init__(parent, width=self.W, height=self.H, bg=bg, highlightthickness=0, bd=0, cursor="hand2")
        self.var, self.cmd = var, command
        self.bind("<Button-1>", self.toggle)
        var.trace_add("write", lambda *a: self.draw())
        self.draw()

    def toggle(self, e=None):
        self.var.set(not self.var.get())
        if self.cmd:
            self.cmd()

    def draw(self):
        self.delete("all")
        W, H = self.W, self.H
        on = bool(self.var.get())
        col = C_ACC if on else "#d6cdc4"
        r = H / 2 - 1
        self.create_oval(1, 1, H - 1, H - 1, fill=col, outline=col)
        self.create_oval(W - H + 1, 1, W - 1, H - 1, fill=col, outline=col)
        self.create_rectangle(r, 1, W - r, H - 1, fill=col, outline=col)
        x = W - r - 1 if on else r + 1
        k = r - S(3)
        self.create_oval(x - k, H / 2 - k, x + k, H / 2 + k, fill="white", outline="white")


class Segmented(tk.Frame):
    def __init__(self, parent, var, options, command=None):
        super().__init__(parent, bg=C_LINE, padx=1, pady=1)
        self.var, self.btns, self.cmd = var, {}, command
        for i, (val, text) in enumerate(options):
            b = tk.Label(self, text=text, font=F(9, "bold"), padx=S(9), pady=S(3), cursor="hand2")
            b.grid(row=0, column=i, padx=(0 if i == 0 else 1, 0))
            b.bind("<Button-1>", lambda e, v=val: self.pick(v))
            self.btns[val] = b
        var.trace_add("write", lambda *a: self.draw())
        self.draw()

    def pick(self, v):
        self.var.set(v)
        if self.cmd:
            self.cmd()

    def draw(self):
        cur = self.var.get()
        for v, b in self.btns.items():
            b.config(bg=C_ACC if v == cur else C_CARD, fg="white" if v == cur else C_TXT)


def Btn(parent, text, cmd, kind="primary", bg=C_CARD, small=False, width=None):
    colors = {"primary": (C_ACC, "white", "#ff7440"), "soft": (C_ACC_SOFT, "#b4532a", "#ffd5c0"),
              "ghost": ("#f4ede6", C_SUB, C_LINE), "danger": ("#ffe3e3", "#c0392b", "#ffcfcf")}[kind]
    b = tk.Label(parent, text=text, font=F(9 if small else 10, "bold"), bg=colors[0], fg=colors[1],
                 padx=S(10) if small else S(12), pady=S(2) if small else S(5), cursor="hand2")
    if width:
        b.config(width=width)
    b.bind("<Button-1>", lambda e: cmd())
    b.bind("<Enter>", lambda e: b.config(bg=colors[2]))
    b.bind("<Leave>", lambda e: b.config(bg=colors[0]))
    return b


class Bar(tk.Canvas):
    def __init__(self, parent, color, width=240, bg=C_CARD):
        width = S(width)
        super().__init__(parent, width=width, height=S(12), bg=bg, highlightthickness=0, bd=0)
        self.color, self.w = color, width

    def set(self, v):
        self.delete("all")
        h = S(12)
        self.create_rectangle(0, h * 0.2, self.w, h * 0.8, fill="#f0e8df", outline="")
        ww = max(0, min(1, v / 100)) * self.w
        if ww > 1:
            self.create_rectangle(0, h * 0.2, ww, h * 0.8, fill=self.color, outline="")


class Slider(tk.Canvas):
    def __init__(self, parent, var, lo, hi, res=1, length=180, bg=C_CARD, fmt=None):
        self.L, self.H = S(length), S(26)
        super().__init__(parent, width=self.L + S(44), height=self.H, bg=bg, highlightthickness=0, bd=0,
                         cursor="hand2")
        self.var, self.lo, self.hi, self.res = var, lo, hi, res
        self.fmt = fmt or (lambda v: f"{v:g}")
        self.bind("<Button-1>", self.drag)
        self.bind("<B1-Motion>", self.drag)
        var.trace_add("write", lambda *a: self.draw())
        self.draw()

    def drag(self, e):
        k = S(9)
        f = max(0.0, min(1.0, (e.x - k) / (self.L - 2 * k)))
        v = self.lo + round(f * (self.hi - self.lo) / self.res) * self.res
        v = int(round(v)) if isinstance(self.var, tk.IntVar) else round(v, 3)
        if v != self.var.get():
            self.var.set(v)

    def draw(self):
        self.delete("all")
        try:
            v = self.var.get()
        except tk.TclError:
            return
        k, m = S(9), self.H / 2
        f = (v - self.lo) / ((self.hi - self.lo) or 1)
        x = k + f * (self.L - 2 * k)
        self.create_line(k, m, self.L - k, m, fill="#efe5da", width=S(6), capstyle="round")
        self.create_line(k, m, x, m, fill=C_ACC, width=S(6), capstyle="round")
        self.create_oval(x - k * 0.85, m - k * 0.85, x + k * 0.85, m + k * 0.85, fill="white", outline=C_ACC,
                         width=S(2))
        self.create_text(self.L + S(10), m, text=self.fmt(v), anchor="w", font=F(9, "bold"), fill=C_TXT)


class Page(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=C_BG)
        self.cv = tk.Canvas(self, bg=C_BG, highlightthickness=0, bd=0)
        sb = ttk.Scrollbar(self, orient="vertical", command=self.cv.yview)
        self.inner = tk.Frame(self.cv, bg=C_BG, padx=S(16), pady=S(12))
        self.wid = self.cv.create_window(0, 0, window=self.inner, anchor="nw")
        self.inner.bind("<Configure>", lambda e: self.cv.configure(scrollregion=self.cv.bbox("all")))
        self.cv.bind("<Configure>", lambda e: self.cv.itemconfig(self.wid, width=e.width))
        self.cv.configure(yscrollcommand=sb.set)
        self.cv.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

    def card(self, title, sub=None):
        c = tk.Frame(self.inner, bg=C_CARD, highlightbackground=C_LINE, highlightthickness=1, padx=S(16),
                     pady=S(10))
        c.pack(fill="x", pady=(0, S(10)))
        hd = tk.Frame(c, bg=C_CARD)
        hd.pack(fill="x")
        tk.Label(hd, text=T(title), font=F(11, "bold"), bg=C_CARD, fg=C_TXT).pack(side="left")
        if sub:
            tk.Label(hd, text=T(sub), font=F(9), bg=C_CARD, fg=C_SUB).pack(side="left", padx=S(10))
        body = tk.Frame(c, bg=C_CARD)
        body.pack(fill="x", pady=(S(6), 0))
        return body


def row(parent, title, desc=None):
    """왼쪽: 제목 + 한 줄 설명 / 오른쪽: 조작 (항상 같은 오른쪽 끝에 정렬)"""
    r = tk.Frame(parent, bg=C_CARD)
    r.pack(fill="x", pady=S(4))
    r.columnconfigure(0, weight=1)
    left = tk.Frame(r, bg=C_CARD)
    left.grid(row=0, column=0, sticky="w")
    tk.Label(left, text=T(title), font=F(10, "bold"), bg=C_CARD, fg=C_TXT, anchor="w").pack(anchor="w")
    if desc:
        tk.Label(left, text=T(desc), font=F(9), bg=C_CARD, fg=C_SUB, anchor="w").pack(anchor="w")
    right = tk.Frame(r, bg=C_CARD)
    right.grid(row=0, column=1, sticky="e")
    return right


class SettingsWindow:
    PAGES = (("status", "상태"), ("look", "꾸미기"), ("mind", "성격"), ("toys", "장난감"),
             ("annoy", "괴롭히기"), ("system", "시스템"))

    def __init__(self, app):
        global SC
        self.app = app
        win = self.win = tk.Toplevel(app.root)
        app.settings_win = win
        SC = max(1.0, win.winfo_fpixels("1i") / 96)
        win.title(f"{app.s['name']} · PixelCat")
        win.attributes("-topmost", True)
        if app.icon:
            win.iconphoto(False, app.icon)
        sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
        W, H = min(S(820), int(sw * 0.9)), min(S(700), int(sh * 0.88))
        win.geometry(f"{W}x{H}+{(sw - W) // 2}+{max(0, (sh - H) // 2 - 20)}")
        win.minsize(min(S(720), W), min(S(500), H))
        win.configure(bg=C_BG)
        self.swatches = {}
        self.prev_cache = {}
        self.icons = {}
        self.frame_i = 0
        self.build_header()
        body = tk.Frame(win, bg=C_BG)
        body.pack(fill="both", expand=True)
        side = tk.Frame(body, bg=C_SIDE, width=S(168))
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        self.content = tk.Frame(body, bg=C_BG)
        self.content.pack(side="left", fill="both", expand=True)
        self.pages, self.nav = {}, {}
        tk.Frame(side, bg=C_SIDE, height=S(10)).pack()
        for key, name in self.PAGES:
            pat, col = NAV_ICONS[key]
            self.icons[key] = pix_icon(pat, col, max(2, S(2)))
            b = tk.Label(side, text="  " + T(name), image=self.icons[key], compound="left", font=F(10, "bold"),
                         bg=C_SIDE, fg=C_TXT, anchor="w", padx=S(12), pady=S(9), cursor="hand2")
            b.pack(fill="x", padx=S(8), pady=1)
            b.bind("<Button-1>", lambda e, k=key: self.show(k))
            self.nav[key] = b
            pg = Page(self.content)
            self.pages[key] = pg
            getattr(self, "build_" + key)(pg)
        keys = tk.Frame(side, bg=C_SIDE)
        keys.pack(side="bottom", anchor="w", padx=S(14), pady=S(12))
        for i, (k, t) in enumerate((("Ctrl+Alt+C", "부르기"), ("Ctrl+Alt+Q", "종료"), ("Esc", "커서 돌려받기"))):
            tk.Label(keys, text=k, font=F(8, "bold"), bg=C_SIDE, fg=C_SUB).grid(row=i, column=0, sticky="w")
            tk.Label(keys, text=T(t), font=F(8), bg=C_SIDE, fg=C_SUB).grid(row=i, column=1, sticky="w", padx=S(6))
        win.bind_all("<MouseWheel>", self.on_wheel)
        self.show(getattr(app, "settings_page", "status"))
        self.refresh()
        self.animate()

    # ── 공용 ──
    def var(self, key, kind):
        v = {"b": tk.BooleanVar, "s": tk.StringVar, "i": tk.IntVar, "d": tk.DoubleVar}[kind](value=self.app.s[key])

        def cb(*_):
            try:
                self.app.s[key] = v.get()
            except tk.TclError:
                pass
        v.trace_add("write", cb)
        return v

    def switch(self, parent, key, command=None):
        s = Switch(parent, self.var(key, "b"), command=command)
        s.pack(side="right")
        return s

    def slider(self, parent, key, lo, hi, kind="i", res=1):
        sc = Slider(parent, self.var(key, kind), lo, hi, res)
        sc.pack(side="right")
        return sc

    def seg(self, parent, key, kind, values, labels=None):
        opts = [(v, T(l)) for v, l in zip(values, labels or values)]
        s = Segmented(parent, self.var(key, kind), opts)
        s.pack(side="right")
        return s

    def swatch(self, parent, key, label=None):
        f = tk.Frame(parent, bg=C_CARD)
        d = S(28)
        cv = tk.Canvas(f, width=d + 4, height=d + 4, bg=C_CARD, highlightthickness=0, cursor="hand2")
        cv.pack()

        def draw():
            cv.delete("all")
            cv.create_oval(2, 2, d + 2, d + 2, fill=self.app.s[key], outline=C_LINE, width=2)

        def pick(e=None):
            c = colorchooser.askcolor(color=self.app.s[key], parent=self.win)[1]
            if c:
                self.app.s[key] = c
                draw()
        cv.bind("<Button-1>", pick)
        draw()
        self.swatches[key] = draw
        if label:
            tk.Label(f, text=T(label), font=F(8), bg=C_CARD, fg=C_SUB).pack()
        return f

    def show(self, key):
        for k, pg in self.pages.items():
            pg.pack_forget()
            self.nav[k].config(bg=C_SIDE, fg=C_TXT)
        self.pages[key].pack(fill="both", expand=True)
        self.nav[key].config(bg="#ffffff", fg=C_ACC)
        self.cur_page = self.app.settings_page = key

    def on_wheel(self, e):
        try:
            if str(e.widget).startswith(str(self.win)):
                self.pages[self.cur_page].cv.yview_scroll(int(-e.delta / 120) * 2, "units")
        except Exception:
            pass

    def cat_photo(self, o, z, f=0, eyes="open", a=None, bg=C_HEAD):
        a = self.app.age() if a is None else a
        return cat_portrait(o, a, z, bg, f, eyes)

    # ── 머리말 ──
    def build_header(self):
        h = tk.Frame(self.win, bg=C_HEAD, pady=S(6))
        h.pack(fill="x")
        self.prev = tk.Label(h, bg=C_HEAD)
        self.prev.pack(side="left", padx=(S(14), S(6)))
        mid = tk.Frame(h, bg=C_HEAD)
        mid.pack(side="left", fill="y", pady=S(6))
        self.h_name = tk.Label(mid, text="", font=F(17, "bold"), bg=C_HEAD, fg=C_TXT)
        self.h_name.pack(anchor="w")
        self.h_sub = tk.Label(mid, text="", font=F(10), bg=C_HEAD, fg="#a0644a")
        self.h_sub.pack(anchor="w")
        bars = tk.Frame(mid, bg=C_HEAD)
        bars.pack(anchor="w", pady=(S(6), 0))
        self.h_bars = {}
        for i, (k, n) in enumerate((("hunger", "배부름"), ("fun", "재미"), ("energy", "에너지"), ("affection", "애정"))):
            r, c = divmod(i, 2)
            tk.Label(bars, text=T(n), font=F(8, "bold"), bg=C_HEAD, fg=C_SUB).grid(
                row=r, column=c * 2, sticky="w", padx=(0 if c == 0 else S(14), S(6)))
            b = Bar(bars, BAR_COLORS[k], 110, C_HEAD)
            b.grid(row=r, column=c * 2 + 1, pady=2)
            self.h_bars[k] = b
        btns = tk.Frame(h, bg=C_HEAD)
        btns.pack(side="right", padx=S(16))
        a = self.app
        for t, cmd, kind in (("이리 와!", a.call_cat, "primary"), ("밥 주기", a.feed, "soft"),
                             ("공 던지기", a.play, "soft")):
            Btn(btns, T(t), cmd, kind, C_HEAD, width=12).pack(fill="x", pady=S(2))

    def animate(self):
        if not self.win.winfo_exists():
            return
        self.frame_i += 1
        i = self.frame_i
        eyes = "closed" if i % 28 in (0, 1) else ("happy" if time.time() < self.app.happy_until else "open")
        self.preview_img = self.cat_photo(self.app.s, max(3, S(3)), (i // 2) % 8, eyes)
        self.prev.config(image=self.preview_img)
        self.win.after(130, self.animate)

    # ── 상태 ──
    def build_status(self, pg):
        a = self.app
        c = pg.card("지금 상태")
        grid = tk.Frame(c, bg=C_CARD)
        grid.pack(fill="x")
        self.s_bars = {}
        for i, (k, n) in enumerate((("xp", "성장"), ("hunger", "배부름"), ("fun", "재미"), ("energy", "에너지"),
                                    ("affection", "애정"))):
            tk.Label(grid, text=T(n), font=F(10, "bold"), bg=C_CARD, fg=C_TXT, anchor="w").grid(
                row=i, column=0, sticky="w", pady=S(3))
            b = Bar(grid, BAR_COLORS[k], 300)
            b.grid(row=i, column=1, padx=S(12))
            v = tk.Label(grid, text="", font=F(9), bg=C_CARD, fg=C_SUB, anchor="w")
            v.grid(row=i, column=2, sticky="w")
            self.s_bars[k] = (b, v)
        grid.columnconfigure(0, minsize=S(80))
        c = pg.card("돌봐주기")
        bb = tk.Frame(c, bg=C_CARD)
        bb.pack(anchor="w")
        for t, cmd, kind in (("이리 와!", a.call_cat, "primary"), ("밥 주기", a.feed, "soft"),
                             ("공 던지기", a.play, "soft"),
                             ("재우기", lambda: a.plan([("yawn", {}), ("sleep", {"dur": 40})]), "soft")):
            Btn(bb, T(t), cmd, kind).pack(side="left", padx=(0, S(8)))
        c = pg.card("성장")
        self.switch(row(c, "자라면서 커지기", "아기부터 대왕까지 6단계"), "auto_grow")
        self.switch(row(c, "성장하면 알림 띄우기"), "n_grow")
        self.slider(row(c, "성장 속도"), "growth_speed", 0.5, 20, "d", 0.5)
        self.slider(row(c, "크기 보정"), "size_offset", -2, 5)
        self.slider(row(c, "이동 속도"), "speed", 30, 250)
        self.seg(row(c, "배고픔 속도"), "hunger_rate", "s", ("끔", "느림", "보통", "빠름"))

    # ── 꾸미기 ──
    def build_look(self, pg):
        c = pg.card("이름")
        e = tk.Entry(c, textvariable=self.var("name", "s"), font=F(12, "bold"), relief="flat", bg="#f7f1ea",
                     fg=C_TXT, insertbackground=C_TXT, width=20)
        e.pack(anchor="w", ipady=S(5), ipadx=S(8))
        c = pg.card("프리셋", "누르면 바로 바뀌어요")
        grid = tk.Frame(c, bg=C_CARD)
        grid.pack(anchor="w")
        self.thumbs = []
        for i, (name, vals) in enumerate(PRESETS.items()):
            cell = tk.Frame(grid, bg=C_CARD, highlightbackground=C_LINE, highlightthickness=1, cursor="hand2")
            cell.grid(row=i // 4, column=i % 4, padx=S(4), pady=S(4))
            o = dict(self.app.s)
            o.update(vals)
            ph = self.cat_photo(o, max(2, S(2)), 0, "open", 0.7, C_CARD)
            self.thumbs.append(ph)
            img = tk.Label(cell, image=ph, bg=C_CARD)
            img.pack()
            lb = tk.Label(cell, text=T(name), font=F(9, "bold"), bg=C_CARD, fg=C_TXT)
            lb.pack(pady=(0, S(4)))
            for w in (cell, img, lb):
                w.bind("<Button-1>", lambda e, n=name: self.preset(n))
        c = pg.card("색깔")
        sw = tk.Frame(c, bg=C_CARD)
        sw.pack(anchor="w", pady=(0, S(4)))
        for k, t in (("fur", "털"), ("belly", "배"), ("eye", "눈"), ("spot", "얼룩"), ("spot2", "얼룩2")):
            self.swatch(sw, k, t).pack(side="left", padx=(0, S(14)))
        self.pat_seg = self.seg(row(c, "무늬"), "pattern", "s", ("없음", "줄무늬", "얼룩", "삼색"))
        self.socks_var = self.var("socks", "b")
        Switch(row(c, "흰 양말"), self.socks_var).pack(side="right")
        c = pg.card("액세서리")
        r = row(c, "목줄 + 방울")
        self.switch(r, "collar")
        self.swatch(r, "collar_color").pack(side="right", padx=S(10))
        r = row(c, "나비넥타이")
        self.switch(r, "bowtie")
        self.swatch(r, "bow_color").pack(side="right", padx=S(10))
        self.switch(row(c, "왕관"), "crown")

    def preset(self, name):
        s = self.app.s
        s.update(PRESETS[name])
        for k in ("fur", "belly", "eye", "spot", "spot2"):
            if k in self.swatches:
                self.swatches[k]()
        self.pat_seg.var.set(s["pattern"])
        self.socks_var.set(s["socks"])

    # ── 성격 ──
    def build_mind(self, pg):
        c = pg.card("성격")
        grid = tk.Frame(c, bg=C_CARD)
        grid.pack(fill="x")
        pv = self.var("persona", "s")
        cards = {}

        def draw(*_):
            for n, ws in cards.items():
                on = pv.get() == n
                bg = C_ACC_SOFT if on else C_CARD
                ws[0].config(bg=bg, highlightbackground=C_ACC if on else C_LINE)
                for w in ws[1:]:
                    w.config(bg=bg)
        for i, name in enumerate(PERSONAS):
            fr = tk.Frame(grid, bg=C_CARD, highlightthickness=2, highlightbackground=C_LINE, padx=S(12), pady=S(8),
                          cursor="hand2")
            fr.grid(row=i // 2, column=i % 2, padx=S(4), pady=S(4), sticky="nsew")
            grid.columnconfigure(i % 2, weight=1, uniform="p")
            l1 = tk.Label(fr, text=T(name), font=F(11, "bold"), fg=C_TXT)
            l1.pack(anchor="w")
            l2 = tk.Label(fr, text=T(PERSONA_DESC[name]), font=F(9), fg=C_SUB)
            l2.pack(anchor="w")
            for w in (fr, l1, l2):
                w.bind("<Button-1>", lambda e, n=name: pv.set(n))
            cards[name] = (fr, l1, l2)
        pv.trace_add("write", draw)
        draw()
        c = pg.card("행동")
        for k, t, d in (("b_climb", "창 위로 올라가기", "창 윗변을 뛰어다녀요"),
                        ("b_hunt", "커서 사냥", "커서를 흔들면 덮쳐요"),
                        ("b_follow", "커서 따라다니기", None),
                        ("b_wait", "주인 기다리기", "돌아오면 반겨줘요"),
                        ("b_typing", "타이핑 구경", "쓰는 창 위에 앉아요"),
                        ("b_talk", "말하기", None),
                        ("b_bite", "말풍선 터뜨리면 물기", "말풍선을 누르면 커서를 물러 와요")):
            self.switch(row(c, t, d), k)

    # ── 장난감 ──
    def build_toys(self, pg):
        c = pg.card("털실 공")
        self.switch(row(c, "공 꺼내두기", "던지면 신나서 쫓아가요"), "toy_ball")
        self.swatch(row(c, "털실 색"), "ball_color").pack(side="right")
        Btn(row(c, "지금 던져주기"), T("던지기!"), self.app.play, "soft", small=True).pack(side="right")
        c = pg.card("밥그릇")
        tk.Label(c, text=T("클릭하면 밥, 창 위에 두면 점프, 던지면 분노"), font=F(9), bg=C_CARD, fg=C_SUB).pack(anchor="w")

    # ── 괴롭히기 ──
    def build_annoy(self, pg):
        a = self.app
        c = pg.card("괴롭히기")
        self.switch(row(c, "괴롭히기 켜기"), "annoy_on")
        self.seg(row(c, "빈도"), "annoy_level", "i", (1, 2, 3), ("가끔", "자주", "미친듯이"))
        c = pg.card("분노 모드")
        r = row(c, "밥그릇 던지면 폭주", "하악 · 냥펀치 · 헤어볼 · 삐짐")
        self.switch(r, "b_rage")
        Btn(r, T("테스트"), a.rage, "ghost", small=True).pack(side="right", padx=S(10))
        self.switch(row(c, "빈 밥그릇 시위", "배고프면 그릇을 밀고 와요"), "a_bowlpush")
        c = pg.card("기능")
        for k, t, d, kind in (
                ("a_steal", "커서 물고 도망", None, "steal"),
                ("a_punch", "냥펀치", "커서를 쳐서 날려요", "punch"),
                ("a_lie", "커서 깔고 눕기", None, "lie"),
                ("a_hairball", "헤어볼", "클릭해서 치워요", "hairball"),
                ("a_scratch", "창 긁기", None, "scratch"),
                ("a_knock", "창 떨어뜨리기", "창을 최소화해요", "knock"),
                ("a_push", "창 밀기", None, "push"),
                ("a_zoomies", "우다다", "새벽엔 더 자주", "zoomies"),
                ("a_shed", "털 날리기", None, None),
                ("a_prints", "발자국", None, None),
                ("a_sound", "소리", None, None)):
            r = row(c, t, d)
            self.switch(r, k)
            if kind:
                Btn(r, T("테스트"), lambda kd=kind: a.do_annoy(kd), "ghost", small=True).pack(side="right", padx=S(10))
        c = pg.card("발자국")
        self.slider(row(c, "유지 시간(초)"), "print_life", 3, 90)
        self.swatch(row(c, "발자국 색"), "print_color").pack(side="right")

    # ── 시스템 ──
    def build_system(self, pg):
        a = self.app
        c = pg.card("언어")
        lv = tk.StringVar(value=i18n.LANG)
        sg = Segmented(row(c, "언어"), lv, [(k, n) for k, n in LANGS], command=lambda: self.set_lang(lv.get()))
        sg.pack(side="right")
        c = pg.card("시작")
        self.auto_var = tk.BooleanVar(value=a.s["autostart"])
        Switch(row(c, "Windows 시작 시 실행"), self.auto_var, command=self.toggle_autostart).pack(side="right")
        c = pg.card("정리")
        Btn(row(c, "가운데로 데려오기"), T("데려오기"), self.bring_back, "soft", small=True).pack(side="right")
        Btn(row(c, "자국 지우기"), T("지우기"), a.mess.clear, "soft", small=True).pack(side="right")
        Btn(row(c, "헤어볼 치우기"), T("치우기"), self.clear_hairballs, "soft", small=True).pack(side="right")
        c = pg.card("초기화")
        Btn(row(c, "성장 초기화"), T("초기화"), self.reset_growth, "danger", small=True).pack(side="right")
        Btn(row(c, "설정 초기화"), T("되돌리기"), self.reset_settings, "danger", small=True).pack(side="right")
        Btn(row(c, "고양이 종료"), T("종료"), a.quit, "danger", small=True).pack(side="right")

    def set_lang(self, code):
        self.app.s["lang"] = code
        set_lang(code)
        self.app.settings_page = "system"
        self.win.destroy()
        self.app.open_settings()

    def clear_hairballs(self):
        for hb in self.app.hairballs:
            hb.destroy()
        self.app.hairballs = []

    def toggle_autostart(self):
        on = self.auto_var.get()
        try:
            import winreg
            k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0,
                               winreg.KEY_SET_VALUE)
            if on:
                if getattr(sys, "frozen", False):
                    cmd = f'"{sys.executable}"'
                else:
                    exe = sys.executable.replace("python.exe", "pythonw.exe")
                    cmd = f'"{exe}" "{os.path.join(APP_DIR, "PixelCat.pyw")}"'
                winreg.SetValueEx(k, "PixelCat", 0, winreg.REG_SZ, cmd)
            else:
                try:
                    winreg.DeleteValue(k, "PixelCat")
                except FileNotFoundError:
                    pass
            winreg.CloseKey(k)
            self.app.s["autostart"] = on
        except Exception as e:
            messagebox.showerror("PixelCat", f"{T('자동 실행 설정 실패')}: {e}", parent=self.win)
            self.auto_var.set(not on)

    def bring_back(self):
        a = self.app
        l, t, r, b = a.wa
        a.fx, a.fy = (l + r) / 2, (t + b) / 2
        a.plat = None
        a.air, a.air_kind, a.vx, a.vy = True, "fall", 0, 0
        a.steps = []
        a.start("land_wait")

    def reset_growth(self):
        if messagebox.askyesno("PixelCat", T("정말 처음부터 다시 키울까요?"), parent=self.win):
            self.app.st.update(STATE_DEFAULTS)
            self.app.st["last"] = time.time()
            self.app.last_stage = 0

    def reset_settings(self):
        if messagebox.askyesno("PixelCat", T("모든 설정을 기본값으로 되돌릴까요?"), parent=self.win):
            keep = self.app.s.get("lang", "auto")
            self.app.s.update(DEFAULTS)
            self.app.s["lang"] = keep
            self.app.save()
            self.win.destroy()
            self.app.open_settings()

    def refresh(self):
        if not self.win.winfo_exists():
            return
        a = self.app
        sg = a.stage()
        xp = a.st["xp"]
        nxt = STAGE_XP[sg + 1] if sg + 1 < len(STAGE_XP) else None
        pct = (xp - STAGE_XP[sg]) / (nxt - STAGE_XP[sg]) * 100 if nxt else 100
        self.h_name.config(text=a.s["name"])
        self.win.title(f"{a.s['name']} · PixelCat")
        mood = "화남" if time.time() < a.angry_until else ("자는 중" if a.act == "sleep" else
                                                       ("배고픔" if a.st["hunger"] < 25 else "기분 좋음"))
        self.h_sub.config(text=f"{T(STAGE_NAMES[sg])} · {T(a.s['persona'])} · {T(mood)}")
        for k, b in self.h_bars.items():
            b.set(a.st[k])
        for k, (b, v) in self.s_bars.items():
            if k == "xp":
                b.set(pct)
                v.config(text=f"{T(STAGE_NAMES[sg])}  {xp:.0f}/{nxt}" if nxt else f"{T(STAGE_NAMES[sg])} · {T('최대 성장!')}")
            else:
                b.set(a.st[k])
                v.config(text=f"{a.st[k]:.0f}")
        self.win.after(700, self.refresh)


def main(test=False):
    App(test).run()


if __name__ == "__main__":
    main(test="--test" in sys.argv)
