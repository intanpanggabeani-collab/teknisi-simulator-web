"""Teknisi Simulator: Instalasi Listrik Rumah (Pygame, tema elektronika).
Jalankan langsung:  python teknisi_game.py --level 1
atau lewat launcher Streamlit:  streamlit run app.py
"""
import argparse
import array
import math
import random
import time

import pygame

from data import LESSON, build, get_level, key, load, rupiah, save

W, H, OY, WH = 900, 700, 88, 560
# Palet elektronika: papan PCB hijau gelap, silkscreen, pad emas, LED neon
BOARD, GRID, TRACE = (8, 32, 28), (18, 56, 48), (14, 66, 54)
METAL, METAL_HI, METAL_LO = (50, 58, 70), (88, 102, 118), (30, 36, 44)
GOLD, AMBER, CYAN = (222, 184, 72), (255, 184, 0), (0, 229, 255)
LEDG, LEDR, DARK = (57, 255, 120), (255, 59, 80), (4, 14, 12)
INK, MUT, EDGE = (214, 232, 226), (120, 160, 150), (30, 100, 80)
COL = {"P": (235, 64, 64), "N": (41, 141, 235), "G": (160, 225, 55)}
LIGHT = {"P": (255, 160, 160), "N": (160, 210, 255), "G": (220, 255, 150)}
F = {}


def txt(surf, t, x, y, font="12", col=INK, anchor="l"):
    im = F[font].render(t, True, col)
    r = im.get_rect()
    if anchor == "m":
        r.midtop = (x, y)
    elif anchor == "r":
        r.topright = (x, y)
    else:
        r.topleft = (x, y)
    surf.blit(im, r)


def wrap(t, font, width):
    lines, cur = [], ""
    for w in t.split():
        if F[font].size((cur + " " + w).strip())[0] > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    return lines + [cur]


def glow(surf, pos, r, col, a=100):
    g = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
    for rr, al in ((r, a // 4), (r * 3 // 4, a // 2), (r // 2, a * 3 // 4), (r // 4, a)):
        pygame.draw.circle(g, (*col, al), (r, r), max(1, rr))
    surf.blit(g, (pos[0] - r, pos[1] - r))


def star(surf, cx, cy, r, on):
    pts = [(cx + (r if i % 2 == 0 else r * .45) * math.cos(-math.pi / 2 + i * math.pi / 5),
            cy + (r if i % 2 == 0 else r * .45) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]
    if on:
        glow(surf, (cx, cy), int(r * 1.8), AMBER, 90)
    pygame.draw.polygon(surf, AMBER if on else (50, 70, 66), pts)


def dashed(surf, col, rect, w=2, dash=7, gap=5):
    x, y, ww, hh = rect
    for x1, y1, x2, y2 in ((x, y, x + ww, y), (x, y + hh, x + ww, y + hh), (x, y, x, y + hh), (x + ww, y, x + ww, y + hh)):
        ln = math.hypot(x2 - x1, y2 - y1)
        for i in range(int(ln // (dash + gap)) + 1):
            a, b = i * (dash + gap) / ln, min(1, (i * (dash + gap) + dash) / ln)
            if a < 1:
                pygame.draw.line(surf, col, (x1 + (x2 - x1) * a, y1 + (y2 - y1) * a), (x1 + (x2 - x1) * b, y1 + (y2 - y1) * b), w)


def screw(surf, x, y):
    pygame.draw.circle(surf, METAL_HI, (x, y), 5)
    pygame.draw.circle(surf, METAL_LO, (x, y), 5, 1)
    pygame.draw.line(surf, METAL_LO, (x - 3, y - 1), (x + 3, y + 1), 2)


def make_bg():
    r = random.Random(7)
    bg = pygame.Surface((900, WH))
    bg.fill(BOARD)
    for x in range(10, 900, 22):
        for y in range(10, WH, 22):
            bg.set_at((x, y), GRID)
    for _ in range(26):
        x, y = r.randrange(0, 900, 22), r.randrange(0, WH, 22)
        pts = [(x, y)]
        for _ in range(r.randint(2, 4)):
            d, n = r.choice([(1, 0), (0, 1), (1, 1), (-1, 1), (-1, 0), (0, -1)]), r.randint(2, 6) * 22
            x, y = x + d[0] * n, y + d[1] * n
            pts.append((x, y))
        pygame.draw.lines(bg, TRACE, False, pts, 3)
        pygame.draw.circle(bg, TRACE, pts[0], 5)
        pygame.draw.circle(bg, TRACE, pts[-1], 5)
    return bg


def curve(p, q):
    mx, pts = (p[0] + q[0]) / 2, []
    for i in range(25):
        t = i / 24
        u = 1 - t
        pts.append((u ** 3 * p[0] + 3 * u * u * t * mx + 3 * u * t * t * mx + t ** 3 * q[0],
                    u ** 3 * p[1] + 3 * u * u * t * p[1] + 3 * u * t * t * q[1] + t ** 3 * q[1]))
    return pts


def seg_dist(p, a, b):
    ax, ay, bx, by = a[0], a[1], b[0], b[1]
    dx, dy = bx - ax, by - ay
    t = 0 if dx == dy == 0 else max(0, min(1, ((p[0] - ax) * dx + (p[1] - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(p[0] - ax - t * dx, p[1] - ay - t * dy)


def explain(a, b):
    f = lambda p: any(x.endswith(p) for x in (a, b))
    if f(".in"):
        return "Phase (merah) dari MCB masuk ke saklar. Saklar membuka atau menutup jalur."
    if f(".out") and not any(x.startswith("m") for x in (a, b)):
        return "Phase keluar dari saklar menuju lampu (seri dengan saklar)."
    if "N" in (a, b):
        return "Netral (biru) kembali ke bus N, jadi rangkaian tertutup."
    if "G" in (a, b):
        return "Ground (kuning-hijau) menyalurkan arus bocor ke tanah."
    return "Stop kontak mengambil phase langsung dari MCB, tanpa lewat saklar."


class Sfx:
    def __init__(s):
        s.mute, s.ready, s.cache = False, False, {}
        try:
            pygame.mixer.init(22050, -16, 1, 256)
            s.ready = True
        except pygame.error:
            pass

    def tone(s, f, d, wave="sine", vol=.25):
        if s.mute or not s.ready:
            return
        k = (f, d, wave)
        if k not in s.cache:
            n, buf = int(22050 * d), array.array("h")
            for i in range(n):
                v = math.sin(2 * math.pi * f * i / 22050)
                if wave == "square":
                    v = 1 if v > 0 else -1
                elif wave == "saw":
                    v = 2 * ((f * i / 22050) % 1) - 1
                buf.append(int(32767 * vol * (1 - i / n) * v))
            s.cache[k] = pygame.mixer.Sound(buffer=buf.tobytes())
        s.cache[k].play()

    def ok(s): s.tone(660, .12)
    def bad(s): s.tone(180, .25, "square")
    def zap(s): s.tone(90, .45, "saw", .4)
    def place(s): s.tone(440, .08)
    def win(s): s.tone(880, .45)


class Game:
    def __init__(s, lid):
        s.S, s.L, s.sfx = load(), get_level(lid), Sfx()
        s.B = build(s.L)
        s.ids = {o["id"] for o in s.B["items"]}
        s.max = 3 + (1 if s.S["gloves"] else 0)
        s.lives = s.max
        s.fl = [key(a, b) for a, b in s.L.get("fault", [])]
        s.w = list(s.fl)
        s.on, s.mist, s.t0, s.tfin = True, 0, time.time(), 0
        s.lit, s.pl, s.sel, s.drag, s.dpos, s.hint = set(), set(), None, None, (0, 0), None
        s.state, s.shake, s.spark, s.result = "play", 0, 0, None
        s.quit = s.restart = False
        s.bg = make_bg()
        s.say("Misi: " + s.L["task"] + " MCB masih menyala! Matikan dulu, lalu klik kotak putus-putus untuk memasang komponen, baru tarik kabelnya."
              + (" Ini instalasi lama: periksa panel dulu, mungkin ada kabel nyasar." if s.L.get("fault") else ""))

    # ---------- logika ----------
    def say(s, t, kind=""):
        s.msg = (t, kind)

    def elapsed(s):
        return s.tfin if s.state != "play" else int(time.time() - s.t0)

    def hurt(s, t):
        s.lives -= 1
        s.mist += 1
        s.spark, s.shake = 25, 20
        s.sfx.zap()
        s.say(t, "bad")
        if s.lives <= 0:
            s.state, s.tfin = "over", int(time.time() - s.t0)

    def vis(s, tid):
        o = tid.split(".")[0]
        return not (o in s.ids and o not in s.pl)

    def shock(s, what):
        s.on, s.lit, s.sel = False, set(), None
        s.hurt(f"KESETRUM! MCB masih menyala. Matikan MCB dulu sebelum {what}.")

    def connect(s, a, b):
        T, k = s.B["T"], key(a, b)
        if k in s.w:
            return s.say("Kabel itu sudah terpasang.")
        if any(key(r[0], r[1]) == k for r in s.B["req"]):
            s.w.append(k)
            s.hint = None
            s.sfx.ok()
            return s.say("Sambungan benar. " + explain(a, b), "ok")
        ks = "".join(sorted([T[a][2], T[b][2]]))
        if ks not in ("PP", "NN", "GG"):
            names = {"NP": "Phase bertemu netral", "GP": "Phase menyentuh ground", "GN": "Netral bertemu ground"}
            return s.hurt(f"KORSLET! {names[ks]}. Nyawa berkurang.")
        lamp = any(x.startswith("l") and x.endswith(".L") for x in (a, b))
        mcb = any(x.startswith("m") and x.endswith(".out") for x in (a, b))
        s.mist += 1
        s.sfx.bad()
        s.say("Salah! Kabel phase harus ke saklar dulu." if lamp and mcb else
              "Salah! Beban ini harus memakai MCB jalurnya sendiri (pembagian beban)." if mcb else
              "Salah! Ingat: phase > saklar > lampu, netral > bus N, stop kontak ambil phase dari MCB.", "bad")

    def lights(s):
        s.lit, w, items = set(), set(s.w), {o["id"]: o for o in s.B["items"]}
        for o in items.values():
            if o["t"] == "l":
                sw = items[o["sw"]]
                if key(f"m{sw['m']}.out", sw["id"] + ".in") in w and key(sw["id"] + ".out", o["id"] + ".L") in w and key(o["id"] + ".N", "N") in w:
                    s.lit.add(o["id"])
            elif o["t"] == "o":
                if key(f"m{o['m']}.out", o["id"] + ".L") in w and key(o["id"] + ".N", "N") in w and (not s.L.get("g") or key(o["id"] + ".G", "G") in w):
                    s.lit.add(o["id"])

    def powered(s):
        """Terminal berfase yang terjangkau dari MCB (untuk animasi arus)."""
        T, adj = s.B["T"], {}
        for k in s.w:
            a, b = k.split("|")
            adj.setdefault(a, set()).add(b)
            adj.setdefault(b, set()).add(a)
        for o in s.B["items"]:
            if o["t"] == "s":
                adj.setdefault(o["id"] + ".in", set()).add(o["id"] + ".out")
                adj.setdefault(o["id"] + ".out", set()).add(o["id"] + ".in")
        seen = {t for t in T if t.startswith("m")}
        stack = list(seen)
        while stack:
            for nb in adj.get(stack.pop(), ()):
                if nb not in seen and T[nb][2] == "P":
                    seen.add(nb)
                    stack.append(nb)
        return seen

    def toggle(s):
        if s.state != "play":
            return
        if s.on:
            s.on, s.lit = False, set()
            return s.say("MCB dimatikan. Aman untuk memasang kabel.", "ok")
        un = [o["nm"] for o in s.B["items"] if o["id"] not in s.pl]
        if un:
            return s.say("Pasang dulu komponen: " + ", ".join(un[:3]) + (" dan lainnya" if len(un) > 3 else "") + ".", "bad")
        if any(k in s.fl for k in s.w):
            return s.hurt("KORSLET! ELCB trip: ada kabel nyasar di instalasi lama. Telusuri kabel dari panel, lalu klik kabel yang salah untuk melepasnya.")
        s.on, s.hint = True, None
        s.lights()
        ms = [r for r in s.B["req"] if key(r[0], r[1]) not in s.w]
        if not ms:
            return s.win()
        s.mist += 1
        s.sfx.bad()
        s.say(("ELCB trip! " if s.L.get("g") else "") + "Belum berfungsi: " + "; ".join(r[2] for r in ms[:2])
              + (f" (+{len(ms) - 2} lagi)" if len(ms) > 2 else "") + ". Matikan MCB lalu lengkapi.", "bad")

    def win(s):
        t, L = int(time.time() - s.t0), s.L
        st = max(1, 3 - (1 if s.mist >= 3 else 0) - (1 if t > L["par"] else 0))
        reward = 50000 if L.get("tut") else st * 50000 * L["id"]
        S = load()
        S["money"] += reward
        if L.get("tut"):
            S["tut"] = True
        else:
            S["stars"][str(L["id"])] = max(S["stars"].get(str(L["id"]), 0), st)
            S["unlocked"] = max(S["unlocked"], min(5, L["id"] + 1))
        save(S)
        s.state, s.tfin, s.result = "win", t, (st, reward)
        s.sfx.win()
        s.say("Semua lampu dan stop kontak menyala!", "ok")

    def tespen(s):
        if s.state != "play":
            return
        un = next((o for o in s.B["items"] if o["id"] not in s.pl), None)
        if un:
            s.hint = None
            return s.say("Tespen: pasang dulu " + un["nm"] + ".")
        fk = next((k for k in s.w if k in s.fl), None)
        if fk:
            s.hint = fk.split("|")
            return s.say("Tespen: titik yang berkedip punya kabel yang tidak seharusnya ada. Klik kabelnya untuk melepas.")
        r = next((r for r in s.B["req"] if key(r[0], r[1]) not in s.w), None)
        if not r:
            return s.say("Semua sambungan sudah terpasang.", "ok")
        s.hint = [r[0], r[1]]
        s.say("Tespen: " + r[2] + ".")

    def reset(s):
        if s.state == "play":
            s.w = [k for k in s.w if k in s.fl]
            s.lit, s.hint = set(), None
            s.say("Semua kabel pemasangan dicabut.")

    # ---------- input ----------
    def buttons(s):
        defs = [("MATIKAN MCB" if s.on else "NYALAKAN MCB", 250, s.toggle)]
        if s.S["tespen"] or s.L.get("tut"):
            defs.append(("Tespen", 110, s.tespen))
        defs += [("Cabut kabel", 140, s.reset), ("Suara: " + ("mati" if s.sfx.mute else "nyala"), 130, lambda: setattr(s.sfx, "mute", not s.sfx.mute)),
                 ("Keluar", 100, lambda: setattr(s, "quit", True))]
        out, x = [], 10
        for lab, w, fn in defs:
            out.append((lab, pygame.Rect(x, 654, w, 38), fn))
            x += w + 10
        return out

    def overlay_btns(s):
        b = pygame.Rect(230, 170, 440, 380)
        lab = ("Ulangi", "Selesai") if s.state == "win" else ("Ulangi level", "Keluar")
        return [(lab[0], pygame.Rect(b.x + 20, b.bottom - 60, 190, 44), lambda: setattr(s, "restart", True)),
                (lab[1], pygame.Rect(b.right - 210, b.bottom - 60, 190, 44), lambda: setattr(s, "quit", True))]

    def term_at(s, x, y):
        best, bd = None, 13
        for tid, (tx, ty, _) in s.B["T"].items():
            d = math.hypot(tx - x, ty - y)
            if s.vis(tid) and d < bd:
                best, bd = tid, d
        return best

    def down(s, pos):
        if s.state != "play":
            for _, r, fn in s.overlay_btns():
                if r.collidepoint(pos):
                    fn()
            return
        for _, r, fn in s.buttons():
            if r.collidepoint(pos):
                return fn()
        x, y = pos[0], pos[1] - OY
        if not 0 <= y < WH:
            return
        tid = s.term_at(x, y)
        if tid:
            if s.on:
                return s.shock("memasang kabel")
            if s.sel and s.sel != tid:
                a, s.sel = s.sel, None
                return s.connect(a, tid)
            s.drag, s.dpos = tid, (x, y)
            return
        for o in s.B["items"]:
            if o["id"] not in s.pl and pygame.Rect(o["x"], o["y"], 96, 64).collidepoint(x, y):
                if s.on:
                    return s.shock("memasang komponen")
                s.pl.add(o["id"])
                s.sfx.place()
                return s.say("Komponen terpasang. Sekarang tarik kabelnya.", "ok")
        T = s.B["T"]
        for k in list(s.w):
            a, b = k.split("|")
            pts = curve(T[a][:2], T[b][:2])
            if any(seg_dist((x, y), pts[i], pts[i + 1]) < 8 for i in range(24)):
                if s.on:
                    return s.shock("melepas kabel")
                s.w.remove(k)
                s.hint = None
                s.sfx.ok()
                return s.say("Kabel nyasar berhasil dilepas. Instalasi jadi lebih aman!" if k in s.fl else "Kabel dilepas.", "ok" if k in s.fl else "")

    def move(s, pos):
        if s.drag:
            s.dpos = (pos[0], pos[1] - OY)

    def up(s, pos):
        if not s.drag or s.state != "play":
            s.drag = None
            return
        f, s.drag = s.drag, None
        t = s.term_at(pos[0], pos[1] - OY)
        if t and t != f:
            s.sel = None
            s.connect(f, t)
        elif t == f:
            s.sel = None if s.sel == f else f

    # ---------- gambar ----------
    def draw_item(s, ws, o):
        x, y = int(o["x"]), int(o["y"])
        if o["id"] not in s.pl:
            dashed(ws, (150, 200, 185), (x, y, 96, 64))
            txt(ws, "+ " + o["nm"], x + 48, y + 24, "11", (150, 200, 185), "m")
            return
        pygame.draw.rect(ws, (20, 38, 44), (x, y, 96, 64), border_radius=10)
        pygame.draw.rect(ws, (70, 120, 130), (x, y, 96, 64), 2, border_radius=10)
        txt(ws, o["nm"], x + 48, y + 69, "11", (170, 215, 200), "m")
        cx, cy, lit = x + 60, y + 32, o["id"] in s.lit
        if o["t"] == "l":
            if lit:
                glow(ws, (cx, cy), 40, (255, 214, 80), 120)
            pygame.draw.circle(ws, (255, 232, 130) if lit else (52, 66, 70), (cx, cy - 2), 14)
            pygame.draw.circle(ws, (240, 160, 20) if lit else (140, 160, 160), (cx, cy - 2), 14, 2)
            pygame.draw.lines(ws, (255, 120, 0) if lit else (140, 160, 160), False, [(cx - 5, cy + 6), (cx - 3, cy - 3), (cx, cy + 2), (cx + 3, cy - 3), (cx + 5, cy + 6)], 2)
            pygame.draw.rect(ws, METAL_HI, (cx - 7, cy + 12, 14, 8), border_radius=2)
        elif o["t"] == "s":
            pygame.draw.rect(ws, (205, 214, 218), (cx - 15, cy - 18, 30, 36), border_radius=5)
            pygame.draw.rect(ws, METAL_LO, (cx - 8, cy - 11, 16, 22), border_radius=3)
            pygame.draw.rect(ws, METAL_HI, (cx - 8, cy - 11, 16, 11), border_radius=3)
        else:
            pygame.draw.rect(ws, (205, 214, 218), (cx - 17, cy - 17, 34, 34), border_radius=7)
            for dx in (-6, 6):
                pygame.draw.circle(ws, METAL_LO, (cx + dx, cy - 2), 3)
            if s.L.get("g"):
                pygame.draw.rect(ws, COL["G"], (cx - 5, cy + 7, 10, 4), border_radius=2)
            if lit:
                glow(ws, (cx + 13, cy - 21), 10, LEDG, 160)
            pygame.draw.circle(ws, LEDG if lit else (60, 80, 76), (cx + 13, cy - 21), 4)
        for tid, (tx, ty, _) in s.B["T"].items():
            if tid.startswith(o["id"] + "."):
                n = tid.split(".")[1]
                lab = {"L": "L", "N": "N", "G": "G", "in": "masuk", "out": "keluar"}[n]
                if n == "out":
                    txt(ws, lab, tx - 9, ty - 6, "11", (150, 200, 185), "r")
                else:
                    txt(ws, lab, tx + 9, ty - 6, "11", (150, 200, 185))

    def draw(self, scr):
        s = self
        scr.fill(DARK)
        ws = s.bg.copy()
        T, L, now = s.B["T"], s.L, time.time()
        # panel distribusi (logam)
        pygame.draw.rect(ws, METAL, (10, 14, 186, 532), border_radius=12)
        pygame.draw.rect(ws, METAL_HI, (10, 14, 186, 532), 2, border_radius=12)
        for sx, sy in ((22, 26), (184, 26), (22, 534), (184, 534)):
            screw(ws, sx, sy)
        txt(ws, "PANEL DISTRIBUSI", 103, 24, "12b", AMBER, "m")
        for i, n in enumerate(L["mcb"]):
            y = 90 + i * 90
            pygame.draw.rect(ws, (226, 232, 236), (26, y, 140, 60), border_radius=6)
            pygame.draw.rect(ws, METAL_LO, (26, y, 140, 60), 2, border_radius=6)
            pygame.draw.rect(ws, METAL_LO, (34, y + 8, 20, 44), border_radius=4)
            ly = y + 10 if s.on else y + 30
            pygame.draw.rect(ws, LEDG if s.on else LEDR, (36, ly, 16, 20), border_radius=3)
            txt(ws, n, 62, y + 10, "11", (20, 30, 36))
            txt(ws, "ON" if s.on else "OFF", 62, y + 34, "12b", (20, 120, 60) if s.on else (190, 30, 50))
        pygame.draw.rect(ws, COL["N"], (26, 404, 170, 12), border_radius=3)
        pygame.draw.line(ws, LIGHT["N"], (28, 407), (194, 407), 1)
        txt(ws, "BUS NETRAL (N)", 26, 386, "11", LIGHT["N"])
        if L.get("g"):
            for i in range(0, 170, 20):
                pygame.draw.rect(ws, COL["G"] if (i // 20) % 2 == 0 else (230, 190, 0), (26 + i, 474, 20, 12))
            txt(ws, "BUS GROUND", 26, 456, "11", LIGHT["G"])
        # ruang (silkscreen)
        bh = s.B["bh"]
        for r, n in enumerate(L["rooms"]):
            y = int(14 + r * bh)
            zone = pygame.Surface((658, int(bh - 8)), pygame.SRCALPHA)
            pygame.draw.rect(zone, (0, 0, 0, 80), zone.get_rect(), border_radius=12)
            ws.blit(zone, (236, y))
            pygame.draw.rect(ws, (90, 150, 135), (236, y, 658, int(bh - 8)), 2, border_radius=12)
            txt(ws, n.upper(), 250, y + 8, "11", (150, 210, 190))
        for o in s.B["items"]:
            s.draw_item(ws, o)
        # kabel berinsulasi + arus mengalir
        seen = s.powered() if s.on else set()
        for k in s.w:
            a, b = k.split("|")
            kind, pts = T[a][2], curve(T[a][:2], T[b][:2])
            pygame.draw.lines(ws, (0, 0, 0), False, pts, 8)
            pygame.draw.lines(ws, COL[kind], False, pts, 5)
            pygame.draw.lines(ws, LIGHT[kind], False, [(px, py - 1) for px, py in pts], 1)
            hot = False
            if s.on and kind == "P":
                hot = a in seen and b in seen
            elif s.on and kind == "N":
                other = b if a == "N" else a
                hot = other.split(".")[0] in s.lit
            if hot:
                for j in range(4):
                    px, py = pts[int(((now * 0.9 + j / 4) % 1) * 24)]
                    glow(ws, (int(px), int(py)), 9, (255, 240, 130), 170)
        if s.drag:
            pygame.draw.line(ws, CYAN, T[s.drag][:2], s.dpos, 3)
        # pad solder (terminal)
        pulse = 2 * math.sin(now * 9)
        for tid, (tx, ty, k) in T.items():
            if not s.vis(tid):
                continue
            pygame.draw.circle(ws, GOLD, (tx, ty), 10)
            pygame.draw.circle(ws, (40, 34, 10), (tx, ty), 10, 1)
            pygame.draw.circle(ws, COL[k], (tx, ty), 6)
            pygame.draw.circle(ws, LIGHT[k], (tx - 2, ty - 2), 2)
            if s.sel == tid or (s.hint and tid in s.hint):
                pygame.draw.circle(ws, CYAN, (tx, ty), int(15 + pulse), 3)
        if s.spark > 0:
            glow(ws, (470, 330), 130, (255, 212, 59), 110)
            pygame.draw.polygon(ws, (255, 244, 170), [(470, 190), (390, 340), (448, 340), (415, 470), (530, 290), (472, 290)])
            s.spark -= 1
        ox = 0
        if s.shake > 0:
            ox = 8 if (s.shake // 3) % 2 else -8
            s.shake -= 1
        scr.blit(ws, (ox, OY))
        s.draw_hud(scr)
        if s.state != "play":
            s.draw_overlay(scr)

    def draw_hud(s, scr):
        L = s.L
        pygame.draw.rect(scr, DARK, (0, 0, W, 46))
        pygame.draw.line(scr, CYAN, (0, 45), (W, 45), 1)
        txt(scr, "LATIHAN" if L.get("tut") else f"LEVEL {L['id']}", 12, 12, "18b", AMBER)
        for i in range(s.max):
            c = (200 + i * 26, 23)
            if i < s.lives:
                glow(scr, c, 14, LEDG, 120)
            pygame.draw.circle(scr, LEDG if i < s.lives else (60, 36, 40), c, 8)
            pygame.draw.circle(scr, (10, 40, 30), c, 8, 1)
        e = s.elapsed()
        pygame.draw.rect(scr, (2, 10, 8), (320, 8, 96, 30), border_radius=4)
        pygame.draw.rect(scr, EDGE, (320, 8, 96, 30), 1, border_radius=4)
        txt(scr, f"{e // 60:02d}:{e % 60:02d}", 368, 10, "lcd", LEDG, "m")
        pygame.draw.rect(scr, (10, 4, 6), (428, 8, 112, 30), border_radius=4)
        pygame.draw.rect(scr, (110, 30, 40), (428, 8, 112, 30), 1, border_radius=4)
        txt(scr, f"ERR {s.mist:02d}", 484, 10, "lcd", LEDR, "m")
        txt(scr, L.get("client", "SEKOLAH TEKNISI").upper(), W - 12, 15, "14b", MUT, "r")
        t, kind = s.msg
        pygame.draw.rect(scr, DARK, (10, 50, 880, 38), border_radius=6)
        led = {"bad": LEDR, "ok": LEDG}.get(kind, AMBER)
        pygame.draw.rect(scr, (110, 30, 40) if kind == "bad" else EDGE, (10, 50, 880, 38), 1, border_radius=6)
        glow(scr, (22, 69), 9, led, 150)
        pygame.draw.circle(scr, led, (22, 69), 4)
        for i, ln in enumerate(wrap(t, "11", 840)[:3]):
            txt(scr, ln, 36, 51 + i * 12, "11", (255, 150, 165) if kind == "bad" else (150, 255, 190) if kind == "ok" else INK)
        pygame.draw.rect(scr, DARK, (0, 648, W, 52))
        pygame.draw.line(scr, EDGE, (0, 648), (W, 648), 1)
        mp = pygame.mouse.get_pos()
        for lab, r, fn in s.buttons():
            first = lab.endswith("MCB")
            hov = r.collidepoint(mp)
            if first:
                bg = (150, 30, 44) if s.on else (16, 110, 60)
                pygame.draw.rect(scr, bg, r, border_radius=8)
                pygame.draw.rect(scr, LEDR if s.on else LEDG, r, 2, border_radius=8)
            else:
                pygame.draw.rect(scr, (22, 50, 44) if hov else (12, 30, 26), r, border_radius=8)
                pygame.draw.rect(scr, CYAN if hov else EDGE, r, 2, border_radius=8)
            txt(scr, lab, r.centerx, r.y + 10, "14b", INK, "m")

    def draw_overlay(s, scr):
        dim = pygame.Surface((W, H), pygame.SRCALPHA)
        dim.fill((2, 8, 8, 200))
        scr.blit(dim, (0, 0))
        b, win = pygame.Rect(230, 170, 440, 380), s.state == "win"
        pygame.draw.rect(scr, (8, 24, 22), b, border_radius=14)
        pygame.draw.rect(scr, LEDG if win else LEDR, b, 3, border_radius=14)
        if win:
            tut = s.L.get("tut")
            txt(scr, "LULUS SEKOLAH TEKNISI" if tut else "ORDERAN SELESAI", b.centerx, b.y + 18, "18b", LEDG, "m")
            y = b.y + 60
            if not tut:
                for i in range(3):
                    star(scr, b.centerx - 50 + i * 50, y + 22, 22, i < s.result[0])
                y += 58
            e = s.tfin
            txt(scr, f"Waktu {e // 60}:{e % 60:02d} | {s.mist} kesalahan", b.centerx, y, "14b", INK, "m")
            txt(scr, f"Bayaran {rupiah(s.result[1])}", b.centerx, y + 20, "14b", AMBER, "m")
            y += 52
            for item in LESSON[s.L["id"]]:
                for j, ln in enumerate(wrap(item, "12", 390)):
                    txt(scr, ("> " if j == 0 else "  ") + ln, b.x + 24, y, "12", MUT)
                    y += 16
                y += 4
        else:
            txt(scr, "SISTEM PADAM: GAME OVER", b.centerx, b.y + 20, "18b", LEDR, "m")
            for i, ln in enumerate(wrap("Nyawa habis. Teknisi sungguhan juga selalu berhenti dan memeriksa ulang sebelum lanjut.", "14", 380)):
                txt(scr, ln, b.centerx, b.y + 80 + i * 20, "14", MUT, "m")
        mp = pygame.mouse.get_pos()
        for lab, r, _ in s.overlay_btns():
            hov = r.collidepoint(mp)
            pygame.draw.rect(scr, AMBER if hov else (200, 142, 0), r, border_radius=8)
            txt(scr, lab, r.centerx, r.y + 12, "14b", (26, 18, 0), "m")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--level", type=int, default=1)
    a = ap.parse_args()
    pygame.init()
    mono = "consolas,couriernew,dejavusansmono,menlo,monospace"
    for n, sz, b in (("11", 11, 0), ("12", 12, 0), ("12b", 12, 1), ("14", 14, 0), ("14b", 14, 1), ("18b", 18, 1), ("lcd", 22, 1)):
        F[n] = pygame.font.SysFont(mono, sz, bold=bool(b))
    scr = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Teknisi Simulator - Instalasi Listrik Rumah")
    clock, g = pygame.time.Clock(), Game(a.level)
    while not g.quit:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                g.quit = True
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                g.down(e.pos)
            elif e.type == pygame.MOUSEMOTION:
                g.move(e.pos)
            elif e.type == pygame.MOUSEBUTTONUP and e.button == 1:
                g.up(e.pos)
        if g.restart:
            g = Game(a.level)
        g.draw(scr)
        pygame.display.flip()
        clock.tick(60)
    pygame.quit()


if __name__ == "__main__":
    main()
