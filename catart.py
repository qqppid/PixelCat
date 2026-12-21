# -*- coding: utf-8 -*-
"""절차적 픽셀 고양이 렌더러.
도형(타원/캡슐/삼각형)으로 뼈대 포즈를 래스터화한 뒤, 외곽선·내부선·음영·얼굴을 찍는다.
모든 포즈는 오른쪽을 본다. 발바닥은 GY 줄에 닿는다."""
import math

GW, GH, GY = 46, 38, 35
CX = 22
KEY = "#ff00ff"


def mix(a, b, t):
    a, b = a.lstrip("#"), b.lstrip("#")
    ra = [int(a[i:i + 2], 16) for i in (0, 2, 4)]
    rb = [int(b[i:i + 2], 16) for i in (0, 2, 4)]
    return "#%02x%02x%02x" % tuple(int(x + (y - x) * t) for x, y in zip(ra, rb))


def palette(o):
    fur, belly = o["fur"], o["belly"]
    return {
        ".": KEY,
        "O": mix(fur, "#120a08", 0.80), "Q": mix(fur, "#120a08", 0.55),
        "F": fur, "H": mix(fur, "#ffffff", 0.30), "D": mix(fur, "#000000", 0.28),
        "B": belly, "b": mix(belly, "#000000", 0.20),
        "S": mix(fur, "#000000", 0.38), "J": o["spot"], "j": o.get("spot2", "#e8963a"),
        "E": o["eye"], "e": mix(o["eye"], "#000000", 0.35), "K": "#140c0c", "W": "#ffffff",
        "N": "#f37c95", "P": "#f7a8b8", "M": "#6e1a26", "T": "#ff8fa3", "R": "#ff9cb0",
        "C": o["collar_color"], "Y": "#ffd23f", "y": "#c99a1a", "A": o["bow_color"],
        "G": "#ffd23f", "g": "#d49b16", "X": "#e9e4dc",
    }


class Grid:
    def __init__(self):
        self.m = [["."] * GW for _ in range(GH)]
        self.p = [[0] * GW for _ in range(GH)]
        self.parts = {0: (False, ())}
        self.n = 0

    def part(self, outline=False, joints=()):
        self.n += 1
        self.parts[self.n] = (outline, tuple(joints))
        return self.n

    def put(self, x, y, mat, pid):
        if 0 <= x < GW and 0 <= y < GH and mat:
            self.m[y][x] = mat
            self.p[y][x] = pid


# ─── 도형 ───
def ellipse(g, cx, cy, rx, ry, ang, fn, pid):
    ca, sa = math.cos(ang), math.sin(ang)
    R = max(rx, ry) + 1
    for y in range(int(cy - R), int(cy + R) + 2):
        for x in range(int(cx - R), int(cx + R) + 2):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            u = dx * ca - dy * sa
            v = dx * sa + dy * ca
            if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                g.put(x, y, fn(u / rx, v / ry, x, y) if callable(fn) else fn, pid)


def capsule(g, p1, p2, r1, r2, fn, pid, t0=0.0, t1=1.0):
    (x1, y1), (x2, y2) = p1, p2
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy or 1e-6
    R = max(r1, r2) + 1
    for y in range(int(min(y1, y2) - R), int(max(y1, y2) + R) + 2):
        for x in range(int(min(x1, x2) - R), int(max(x1, x2) + R) + 2):
            px, py = x + 0.5, y + 0.5
            t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / L2))
            qx, qy = x1 + dx * t, y1 + dy * t
            r = r1 + (r2 - r1) * t
            if (px - qx) ** 2 + (py - qy) ** 2 <= r * r:
                g.put(x, y, fn(t0 + (t1 - t0) * t) if callable(fn) else fn, pid)


def poly(g, pts, r1, r2, fn, pid):
    n = len(pts) - 1
    for i in range(n):
        ta, tb = i / n, (i + 1) / n
        capsule(g, pts[i], pts[i + 1], r1 + (r2 - r1) * ta, r1 + (r2 - r1) * tb, fn, pid, ta, tb)


def tri(g, a, b, c, fn, pid):
    xs, ys = (a[0], b[0], c[0]), (a[1], b[1], c[1])

    def edge(p, q, x, y):
        return (q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0])
    for y in range(int(min(ys)) - 1, int(max(ys)) + 2):
        for x in range(int(min(xs)) - 1, int(max(xs)) + 2):
            px, py = x + 0.5, y + 0.5
            e1, e2, e3 = edge(a, b, px, py), edge(b, c, px, py), edge(c, a, px, py)
            if (e1 >= 0 and e2 >= 0 and e3 >= 0) or (e1 <= 0 and e2 <= 0 and e3 <= 0):
                g.put(x, y, fn, pid)


def curve(x, y, deg, segs, step=1.0):
    pts = [(x, y)]
    th = math.radians(deg)
    for length, k in segs:
        for _ in range(max(1, int(length / step))):
            x += math.cos(th) * step
            y -= math.sin(th) * step
            th += k * step
            pts.append((x, y))
    return pts


# ─── 재질(무늬) ───
def body_fn(o, rx, blobs):
    pat = o["pattern"]

    def fn(u, v, x, y):
        if v > 0.42:
            return "B"
        if pat in ("얼룩", "삼색"):
            for i, (bu, bv, br) in enumerate(blobs):
                if (u - bu) ** 2 + (v - bv) ** 2 < br * br:
                    return "j" if (pat == "삼색" and i % 2) else "J"
        if pat == "줄무늬" and v < 0.25 and ((u * rx + 40) % 3.4) < 1.2:
            return "S"
        if v < -0.62:
            return "H"
        return "F"
    return fn


def head_fn(o, hr):
    pat = o["pattern"]
    blobs = [(-0.45, -0.45, 0.55), (0.15, -0.75, 0.32)]

    def fn(u, v, x, y):
        if v > 0.55:
            return "B"
        if pat in ("얼룩", "삼색"):
            for i, (bu, bv, br) in enumerate(blobs):
                if (u - bu) ** 2 + (v - bv) ** 2 < br * br:
                    return "j" if (pat == "삼색" and i % 2) else "J"
        if pat == "줄무늬" and -0.95 < v < -0.25 and u < 0.35 and ((u * hr + 30) % 2.4) < 0.9:
            return "S"
        if v < -0.6:
            return "H"
        return "F"
    return fn


def tail_fn(o, T):
    pat = o["pattern"]

    def fn(t):
        if pat == "줄무늬" and t > 0.12 and int(t * T / 2.0) % 2 == 0:
            return "S"
        if pat in ("얼룩", "삼색") and t > 0.65:
            return "J"
        return "F"
    return fn


def leg_fn(near, socks):
    def fn(t):
        if t > 0.78 and socks:
            return "B" if near else "b"
        return "F" if near else "D"
    return fn


# ─── 얼굴 도장 ───
def eye_stamp(state, lx, ly):
    if state in ("closed", "sleep"):
        return ["...", "...", "OOO", "..."]
    if state == "happy":
        return ["...", ".O.", "O.O", "..."]
    pc = 1 + max(-1, min(1, lx))
    rows = [["O", "O", "O"], ["E", "E", "E"], ["E", "E", "E"], ["e", "e", "e"]]
    if state == "wide":
        cols = (pc, pc + 1) if pc < 2 else (1, 2)
        for r in (1, 2, 3):
            for c in cols:
                rows[r][c] = "K"
        hl = 0 if cols[0] > 0 else 2
        rows[1][hl] = "W"
    else:
        pr = {-1: (1, 2), 0: (1, 2, 3), 1: (2, 3)}[max(-1, min(1, ly))]
        for r in pr:
            rows[r][pc] = "K"
        rows[1][2 if pc != 2 else 0] = "W"
        if state == "half":
            rows[1] = ["O", "O", "O"]
        elif state == "angry":
            rows[0] = ["O", ".", "."]
            rows[1] = [".", "O", "O"]
    return ["".join(r) for r in rows]


class Head:
    """머리 좌표계: u=앞(오른쪽), v=아래, 단위=픽셀. tilt>0 이면 고개를 듦."""

    def __init__(self, cx, cy, hr, tilt):
        self.cx, self.cy, self.hr, self.t = cx, cy, hr, tilt

    def at(self, u, v):
        c, s = math.cos(self.t), math.sin(self.t)
        return (self.cx + u * c + v * s, self.cy - u * s + v * c)

    def ang(self, deg, r):
        a = math.radians(deg)
        return self.at(math.cos(a) * r, -math.sin(a) * r)


def ears(g, h, state, front):
    hr = h.hr
    if state == "flat":
        spec = ((112, 158, 172, 1.45), (60, 105, 140, 1.45))
    elif state == "perk":
        spec = ((108, 150, 118, 1.8), (50, 92, 66, 1.85))
    else:
        spec = ((110, 152, 126, 1.75), (52, 96, 74, 1.8))
    a1, a2, ap, d = spec[1 if front else 0]
    b1, b2, apex = h.ang(a1, hr * 0.92), h.ang(a2, hr * 0.92), h.ang(ap, hr * d)
    pid = g.part()
    tri(g, b1, b2, apex, "F" if front else "D", pid)
    if front:
        cx = (b1[0] + b2[0] + apex[0]) / 3
        cy = (b1[1] + b2[1] + apex[1]) / 3
        sh = lambda p, k=0.45: (cx + (p[0] - cx) * k, cy + (p[1] - cy) * k + 0.3)
        tri(g, sh(b1), sh(b2), sh(apex, 0.55), "P", pid)


def draw_head(g, o, h, front_ear_state, a):
    hr = h.hr
    ears(g, h, front_ear_state, False)
    pid = g.part(outline=True)
    ellipse(g, h.cx, h.cy, hr, hr * 0.92, h.t, head_fn(o, hr), pid)
    mx, my = h.at(hr * 0.62, hr * 0.38)
    ellipse(g, mx, my, hr * 0.48, hr * 0.36, h.t, "B", pid)
    ears(g, h, front_ear_state, True)
    return pid


def face(g, o, h, eyes, look, mouth, blush):
    hr = h.hr
    ex, ey = h.at(hr * 0.36, -hr * 0.05)
    st = eye_stamp(eyes, look[0], look[1])
    x0, y0 = int(round(ex)) - 1, int(round(ey)) - 2
    for j, row in enumerate(st):
        for i, c in enumerate(row):
            if c != ".":
                g.put(x0 + i, y0 + j, c, -1)
    nx, ny = h.at(hr * 1.02, hr * 0.12)
    g.put(int(nx), int(ny), "N", -1)
    g.put(int(nx) - 1, int(ny), "N", -1)
    mx, my = h.at(hr * 0.92, hr * 0.48)
    if mouth == 0:
        g.put(int(mx), int(my), "Q", -1)
    else:
        rows = 2 if mouth == 1 else 3
        for j in range(rows):
            for i in range(2):
                g.put(int(mx) - i, int(my) + j - (1 if mouth == 2 else 0), "M" if j < rows - 1 else "T", -1)
    if mouth == 3:  # 혀 내밀기 (그루밍)
        g.put(int(nx) + 1, int(my), "T", -1)
        g.put(int(nx) + 1, int(my) + 1, "T", -1)
    if blush:
        bx, by = h.at(hr * 0.25, hr * 0.45)
        g.put(int(bx), int(by), "R", -1)
        g.put(int(bx) + 1, int(by), "R", -1)
    # 수염 (투명한 곳에만)
    wx, wy = h.at(hr * 1.05, hr * 0.4)
    for dx, dy in ((2, -1), (3, -1), (2, 1), (3, 2)):
        x, y = int(wx) + dx, int(wy) + dy
        if 0 <= x < GW and 0 <= y < GH and g.m[y][x] == ".":
            g.m[y][x] = "X"


def accessories(g, o, h):
    hr = h.hr
    if o.get("collar"):
        pid = g.part()
        pts = [h.ang(d, hr * 0.96) for d in range(215, 305, 10)]
        poly(g, pts, 0.75, 0.75, "C", pid)
        bx, by = h.ang(278, hr * 1.12)
        ellipse(g, bx, by, 1.05, 1.05, 0, lambda u, v, x, y: "y" if v > 0.3 else "Y", pid)
    if o.get("bowtie"):
        pid = g.part()
        bx, by = h.ang(282, hr * 1.0)
        tri(g, (bx, by), (bx - 2.6, by - 1.4), (bx - 2.6, by + 1.4), "A", pid)
        tri(g, (bx, by), (bx + 2.6, by - 1.4), (bx + 2.6, by + 1.4), "A", pid)
    if o.get("crown"):
        pid = g.part()
        cx, cy = h.ang(96, hr * 0.9)
        x0, y0 = int(round(cx)) - 2, int(round(cy)) - 3
        for j, row in enumerate(["G.G.G", "GGGGG", "ggggg"]):
            for i, c in enumerate(row):
                if c != ".":
                    g.put(x0 + i, y0 + j, c, pid)


# ─── 후처리 ───
def finish(g):
    out = []
    for y in range(GH):
        for x in range(GW):
            pid = g.p[y][x]
            if pid <= 0:
                continue
            ol, joints = g.parts.get(pid, (False, ()))
            if not ol:
                continue
            if any((x + 0.5 - jx) ** 2 + (y + 0.5 - jy) ** 2 < jr * jr for jx, jy, jr in joints):
                continue
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= nx < GW and 0 <= ny < GH:
                    q = g.p[ny][nx]
                    if 0 < q < pid and g.m[ny][nx] not in ".X":
                        out.append((x, y))
                        break
    for x, y in out:
        g.m[y][x] = "Q"
    edge = []
    for y in range(GH):
        for x in range(GW):
            if g.m[y][x] != ".":
                continue
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= nx < GW and 0 <= ny < GH and g.m[ny][nx] not in ".X":
                    edge.append((x, y))
                    break
    for x, y in edge:
        g.m[y][x] = "O"


# ─── 포즈 ───
def dims(a):
    return dict(brx=6.2 + 3.6 * a, bry=4.1 + 1.3 * a, hr=5.7 + 0.3 * a, L=4.2 + 3.2 * a,
                T=8.0 + 7.0 * a, rl=1.25 + 0.4 * a)


def render(kind, a, f, o, look=(0, 0), eyes="open", mouth=0, ears_st="norm", blush=False):
    """kind: stand walk run sit loaf sleep crouch stalk eat jump fall held groom stretch swat yawn"""
    d = dims(a)
    brx, bry, hr, L, T, rl = d["brx"], d["bry"], d["hr"], d["L"], d["T"], d["rl"]
    socks = o.get("socks", False)
    g = Grid()
    tfn = tail_fn(o, T)
    rp = rl * 1.1
    pawy = GY + 1 - rp
    lyt = 0.12 * -look[1]
    blobs = [(-0.35, -0.35, 0.45), (0.45, -0.1, 0.32), (-0.75, 0.0, 0.3)]

    def leg(pts, near, joint_r=2.6, r0=None):
        pid = g.part(outline=near, joints=[(pts[0][0], pts[0][1], joint_r)])
        poly(g, pts, r0 or rl * 1.15, rl, leg_fn(near, socks), pid)
        x, y = pts[-1]
        ellipse(g, x + 0.4, y, rp * 1.05, rp * 0.9, 0, "B" if socks else ("F" if near else "D"), pid)

    def tail(pts, front=False, base=None):
        pid = g.part(outline=front, joints=[(pts[0][0], pts[0][1], 2.6)] if front else ())
        poly(g, pts, rl * 1.15, rl * 0.85, tfn, pid)

    def body(cx, cy, rx, ry, ang, extra=(), joints=()):
        pid = g.part(outline=True, joints=joints)
        ellipse(g, cx, cy, rx, ry, ang, body_fn(o, rx, blobs), pid)
        for e in extra:
            kind_, *args = e
            if kind_ == "e":
                ellipse(g, *args, body_fn(o, args[2], [(0, -0.2, 0.6)] if o["pattern"] in ("얼룩", "삼색") else []), pid)
            else:
                capsule(g, *args, body_fn(o, 4, []) if False else (lambda t: "F"), pid)
        return pid

    sway = math.sin(f * 0.8)

    if kind in ("stand", "walk", "run"):
        N = 8 if kind == "walk" else 6
        ph = 2 * math.pi * (f % N) / N
        if kind == "run":
            bob = 1.0 * math.sin(ph)
            ang = 0.10 * math.sin(ph + 0.6)
            stride = 3.2 + 2.0 * a
        else:
            bob = 0.45 * math.cos(2 * ph) if kind == "walk" else 0.0
            ang = 0.0
            stride = 1.8 + 1.2 * a
        bcx, bcy = CX - 2, GY + 1 - L - bry * 0.55 + bob
        S = (bcx + brx * 0.58, bcy + bry * 0.15)
        Hp = (bcx - brx * 0.55, bcy + bry * 0.05)
        if kind == "walk":
            offs = {"nb": 0.0, "nf": math.pi / 2, "fb": math.pi, "ff": 1.5 * math.pi}
        else:
            offs = {"nb": 0.0, "fb": 0.5, "nf": math.pi, "ff": math.pi + 0.5}

        def foot(k, fwd):
            if kind == "stand":
                return {"nf": 0.6, "ff": -0.9, "nb": 0.5, "fb": -0.7}[k], 0.0
            p = ph + offs[k]
            dx = stride * math.sin(p)
            lift = max(0.0, math.cos(p)) * (1.6 if kind == "walk" else 2.6)
            return dx, lift

        def front(k, near):
            dx, lift = foot(k, True)
            sx = S[0] - (0 if near else 1.3)
            return [(sx, S[1]), (sx - 0.7 + dx * 0.3, S[1] + L * 0.5 - lift * 0.4), (sx + 0.4 + dx, pawy - lift)]

        def back(k, near):
            dx, lift = foot(k, False)
            hx = Hp[0] - (0 if near else 1.3)
            return [(hx, Hp[1]), (hx + 1.4 + dx * 0.3, Hp[1] + L * 0.35), (hx - 0.9 + dx * 0.7, pawy - L * 0.42 - lift * 0.5),
                    (hx - 0.1 + dx, pawy - lift)]
        if kind == "run":
            tpts = curve(bcx - brx * 0.9, bcy - bry * 0.2, 165 + 8 * sway, [(T, 0.015)])
        else:
            tpts = curve(bcx - brx * 0.9, bcy - bry * 0.35, 108 + 10 * sway, [(T * 0.55, 0.0), (T * 0.45, -0.20)])
        leg(back("fb", False), False)
        leg(front("ff", False), False)
        tail(tpts)
        hd = Head(bcx + brx * 0.92 + hr * 0.18, bcy - bry * 0.55 - hr * 0.5 + bob * 0.4, hr, lyt + ang)
        body(bcx, bcy, brx, bry, ang,
             extra=[("e", Hp[0] + 0.4, Hp[1] - 0.4, 2.5 + 0.9 * a, 3.0 + 0.9 * a, 0.3),
                    ("c", (bcx + brx * 0.5, bcy - bry * 0.2), (hd.cx - 0.5, hd.cy + 0.5), hr * 0.62, hr * 0.62)])
        leg(back("nb", True), True)
        leg(front("nf", True), True)

    elif kind in ("sit", "groom", "swat", "yawn"):
        ang = 1.2
        rx, ry = brx * 0.74, bry * 1.02
        ext = math.sqrt((rx * math.sin(ang)) ** 2 + (ry * math.cos(ang)) ** 2)
        bcx, bcy = CX - 2, GY + 0.6 - ext
        tilt = lyt
        hcx, hcy = bcx + 1.8, bcy - ext - hr * 0.3
        if kind == "groom":
            tilt = -0.35 - 0.12 * (f % 2)
            hcx, hcy = bcx + 2.6, bcy - ext - hr * 0.05 + 0.5 * (f % 2)
        if kind == "yawn":
            tilt = 0.25
        hd = Head(hcx, hcy, hr, tilt)
        S = (bcx + ry * 0.55, bcy - 0.5)
        # 뒤 꼬리(흔들기) 또는 앞으로 감기
        wrap = o.get("_tailwrap", True)
        if not wrap:
            tail(curve(bcx - ry * 0.7, GY - 1.5, 150, [(T * 0.5, -0.02), (T * 0.5, -0.18 + 0.12 * sway)]))
        leg([(S[0] - 1.3, S[1]), (S[0] - 0.9, pawy)], False)
        body(bcx, bcy, rx, ry, ang,
             extra=[("e", bcx - ry * 0.45, GY + 1 - (2.9 + 0.9 * a), 3.2 + 1.0 * a, 2.9 + 0.9 * a, 0.0),
                    ("c", (bcx + 0.5, bcy - ext * 0.5), (hd.cx - 0.6, hd.cy + 0.5), hr * 0.62, hr * 0.62)])
        rpid = g.part(outline=True)
        ellipse(g, bcx + 0.6, GY + 1 - 1.1, 2.0 + 0.5 * a, 1.1, 0, "B" if socks else "F", rpid)
        if kind == "groom" and True:
            px, py = hd.at(hr * 0.9, hr * 0.75)
            leg([S, (S[0] + 1.6, S[1] + 2.5), (px, py)], True)
        elif kind == "swat":
            up = 1.2 * (f % 2)
            leg([S, (S[0] + L * 0.55, S[1] - 1.0), (S[0] + L * 1.0, S[1] - L * 0.35 - up)], True)
        else:
            leg([S, (S[0] + 0.2, pawy)], True)
        if wrap:
            tail(curve(bcx - ry * 0.75, GY - 0.9, 0, [(T * 0.55, 0.0), (T * 0.3, 0.22 + 0.1 * sway)]), front=True)

    elif kind == "loaf":
        bcx, bcy = CX - 1, GY + 1 - bry * 1.08
        hd = Head(bcx + brx * 0.72, bcy - bry * 0.72 - hr * 0.3, hr, lyt)
        body(bcx, bcy, brx * 0.92, bry * 1.08, 0)
        pid = g.part(outline=True)
        ellipse(g, bcx + brx * 0.78, GY + 1 - 1.0, 1.9, 1.0, 0, "B" if socks else "F", pid)
        tail(curve(bcx - brx * 0.75, GY - 0.9, 0, [(T * 0.5, 0.0), (T * 0.25, 0.25 + 0.1 * sway)]), front=True)

    elif kind == "sleep":
        br = 0.25 * math.sin(f * 0.9)
        bcx, bcy = CX - 2, GY + 1 - bry * 1.12 - br
        hd = Head(bcx + brx * 0.6, GY + 1 - hr * 0.88, hr, -0.22)
        body(bcx, bcy, brx * 0.8, bry * 1.12 + br, 0.08)
        tail(curve(bcx - brx * 0.6, GY - 0.9, -4, [(T * 0.65, 0.04), (T * 0.25, 0.3)]), front=True)

    elif kind in ("crouch", "stalk", "eat"):
        wig = (0.8 if f % 2 else -0.8) if kind == "stalk" else 0.0
        bcx, bcy = CX - 2, GY + 1 - bry * 0.9 - 1.6
        ang = -0.08
        S = (bcx + brx * 0.55, bcy + bry * 0.2)
        Hp = (bcx - brx * 0.55 + wig, bcy)
        if kind == "eat":
            hd = Head(bcx + brx + hr * 0.25, GY + 1 - hr * 1.0 + 0.5 * (f % 2), hr, -0.4)
        else:
            hd = Head(bcx + brx * 0.95 + hr * 0.3, bcy - bry * 0.2 - hr * 0.2, hr, lyt * 0.5)
        tw = (0.25 if f % 2 else -0.25) if kind == "stalk" else 0.1 * sway
        leg([(S[0] - 1.3, S[1]), (S[0] - 3.0, bcy + bry + 0.2), (S[0] + 0.0, pawy)], False)
        tail(curve(bcx - brx * 0.9, bcy - bry * 0.2, 176, [(T * 0.7, 0.0), (T * 0.3, tw)]))
        body(bcx, bcy, brx, bry, ang,
             extra=[("e", Hp[0] + 0.3, Hp[1] - 0.3, 2.8 + 0.9 * a, 3.2 + 0.9 * a, 0.2),
                    ("c", (bcx + brx * 0.5, bcy - bry * 0.1), (hd.cx - 0.5, hd.cy + 0.5), hr * 0.6, hr * 0.6)])
        leg([(Hp[0] + 1.2, Hp[1] + 1.0), (Hp[0] + 1.4, pawy)], True, r0=rl * 1.3)
        leg([S, (S[0] - 2.4, bcy + bry + 0.3), (S[0] + 1.2, pawy)], True)

    elif kind in ("jump", "fall"):
        rising = f == 0
        bcx, bcy = CX - 1, GY + 1 - L - bry - 1
        if kind == "jump":
            ang = 0.25 if rising else -0.2
            rx, ry = brx * 1.1, bry * 0.9
        else:
            ang, rx, ry = 0.0, brx, bry
        c, s = math.cos(ang), math.sin(ang)
        rot = lambda u, v: (bcx + u * c + v * s, bcy - u * s + v * c)
        S = rot(rx * 0.6, ry * 0.2)
        Hp = rot(-rx * 0.6, ry * 0.1)
        hd = Head(*rot(rx * 0.95 + hr * 0.35, -ry * 0.4 - hr * 0.35), hr, ang * 0.7)
        if kind == "jump" and rising:
            fpaw, bpaw = (S[0] + L * 0.9, S[1] + L * 0.35), (Hp[0] - L * 0.95, Hp[1] + L * 0.7)
        elif kind == "jump":
            fpaw, bpaw = (S[0] + L * 0.35, S[1] + L * 0.95), (Hp[0] - L * 0.6, Hp[1] + L * 0.8)
        else:
            fpaw, bpaw = (S[0] + L * 0.6, S[1] + L * 0.75), (Hp[0] - L * 0.6, Hp[1] + L * 0.75)
        leg([(Hp[0] - 1.2, Hp[1]), (bpaw[0] - 1.0, bpaw[1] - 0.5)], False)
        leg([(S[0] - 1.2, S[1]), (fpaw[0] - 1.3, fpaw[1] - 0.5)], False)
        tail(curve(Hp[0] - 1.5, Hp[1] - ry * 0.6, 165 if kind == "jump" else 100, [(T, 0.02 if kind == "jump" else -0.08)]))
        body(bcx, bcy, rx, ry, ang,
             extra=[("c", rot(rx * 0.5, -ry * 0.2), (hd.cx - 0.5, hd.cy + 0.5), hr * 0.6, hr * 0.6)])
        leg([Hp, ((Hp[0] + bpaw[0]) / 2, (Hp[1] + bpaw[1]) / 2 + 0.5), bpaw], True)
        leg([S, ((S[0] + fpaw[0]) / 2, (S[1] + fpaw[1]) / 2), fpaw], True)

    elif kind == "held":
        ang = 1.45
        rx, ry = brx * 0.72, bry * 1.1
        bcx, bcy = CX, GY + 1 - L * 0.75 - rx - 1
        c, s = math.cos(ang), math.sin(ang)
        rot = lambda u, v: (bcx + u * c + v * s, bcy - u * s + v * c)
        Hp = rot(-rx * 0.75, 0)
        S = rot(rx * 0.45, ry * 0.4)
        hd = Head(bcx + 0.8, bcy - rx - hr * 0.55, hr, 0.0)
        tail(curve(Hp[0] - 0.5, Hp[1], -95, [(T * 0.6, 0.0), (T * 0.3, 0.18 * sway)]))
        leg([(Hp[0] - 1.3, Hp[1] - 1), (Hp[0] - 1.6, Hp[1] + L * 0.75)], False)
        leg([(S[0] - 1.0, S[1]), (S[0] + 0.2, S[1] + L * 0.6)], False)
        body(bcx, bcy, rx, ry, ang, extra=[("c", rot(rx * 0.5, 0), (hd.cx, hd.cy + 1), hr * 0.6, hr * 0.6)])
        leg([(Hp[0] + 0.6, Hp[1] - 1), (Hp[0] + 0.8, Hp[1] + L * 0.75)], True)
        leg([S, (S[0] + 1.4, S[1] + L * 0.6)], True)

    elif kind == "stretch":
        ang = -0.38
        bcx, bcy = CX - 3, GY + 1 - L * 0.9 - bry * 0.35
        c, s = math.cos(ang), math.sin(ang)
        rot = lambda u, v: (bcx + u * c + v * s, bcy - u * s + v * c)
        S = rot(brx * 0.6, bry * 0.2)
        Hp = rot(-brx * 0.55, bry * 0.1)
        hd = Head(S[0] + hr * 0.9, GY + 1 - hr * 1.15 - 0.6, hr, -0.05)
        tail(curve(Hp[0] - 1.2, Hp[1] - bry * 0.5, 95, [(T * 0.6, -0.02), (T * 0.4, -0.2)]))
        leg([(Hp[0] - 1.3, Hp[1]), (Hp[0] - 1.6, pawy)], False)
        leg([(S[0] - 1, S[1]), (S[0] + L * 1.0, pawy)], False)
        body(bcx, bcy, brx, bry, ang, extra=[("c", rot(brx * 0.6, 0), (hd.cx - 0.5, hd.cy), hr * 0.55, hr * 0.55)])
        leg([Hp, (Hp[0] + 0.6, Hp[1] + L * 0.5), (Hp[0] - 0.2, pawy)], True)
        leg([S, (S[0] + L * 0.6, pawy - 0.8), (S[0] + L * 1.4, pawy)], True)
    else:
        return render("sit", a, f, o, look, eyes, mouth, ears_st, blush)

    draw_head(g, o, hd, ears_st, a)
    accessories(g, o, hd)
    finish(g)
    face(g, o, hd, eyes, look, mouth, blush)
    return g.m, (hd.cx, hd.cy, hd.hr)


def to_photo(tk, grid, pal, z, flip):
    if flip:
        grid = [row[::-1] for row in grid]
    img = tk.PhotoImage(width=GW, height=GH)
    img.put("".join("{" + " ".join(pal[c] for c in row) + "} " for row in grid))
    return img.zoom(z, z) if z > 1 else img
