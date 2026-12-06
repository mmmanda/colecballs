"""CABEZAS - motor de episodios: escenas, audio sintetizado, efectos y subtítulos."""
import math, os, sys, random, subprocess, wave
import numpy as np
import cairo
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.dirname(__file__))
from cab import *
from minipiloto import (clamp, seg, ease, ease_out, ease_out_back, lerp, keyframes, pulse, shake,
                        vignette, bubble, gem_light, gem_rays, speed_lines, steam)

W, H, FPS, SR = 1920, 1080, 30, 44100


# ============================================================== AUDIO
def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


class Audio:
    def __init__(self, dur):
        self.n = int(dur * SR) + SR
        self.L = np.zeros(self.n)
        self.R = np.zeros(self.n)
        self.rng = np.random.default_rng(3)

    # ---- base
    def add(self, sig, at, pan=0.0, gain=1.0):
        i = int(at * SR)
        if i >= self.n or i + len(sig) <= 0:
            return
        if i < 0:
            sig = sig[-i:]
            i = 0
        sig = sig[: self.n - i]
        self.L[i:i + len(sig)] += sig * gain * (1 - max(0, pan))
        self.R[i:i + len(sig)] += sig * gain * (1 + min(0, pan))

    @staticmethod
    def x(length):
        return np.arange(int(length * SR)) / SR

    def env(self, length, a=0.01, d=0.3):
        x = self.x(length)
        return x, np.minimum(1, x / max(a, 1e-4)) * np.exp(-x / d)

    def noise(self, length):
        return self.rng.standard_normal(int(length * SR))

    def filt(self, sig, kind, f):
        if kind == 'bp':
            sos = butter(2, [max(20, f[0]), min(20000, f[1])], btype='band', fs=SR, output='sos')
        else:
            sos = butter(2, min(f, 20000), btype=kind, fs=SR, output='sos')
        return sosfilt(sos, sig)

    # ---- efectos
    def thump(self, at, g=1.0):
        x, e = self.env(0.5, 0.004, 0.09)
        f = 55 + 60 * np.exp(-x * 30)
        self.add(np.sin(2 * np.pi * np.cumsum(f) / SR) * e, at, gain=0.9 * g)

    def blip(self, at, f=660, g=0.25, pan=0.0):
        x, e = self.env(0.25, 0.002, 0.06)
        self.add(np.sin(2 * np.pi * f * x) * e * (1 + 0.5 * np.sin(2 * np.pi * f * 2 * x)), at, pan, g)

    def bell(self, at, f=880, g=0.3, d=1.2):
        x, e = self.env(d * 3, 0.002, d)
        s = sum(np.sin(2 * np.pi * f * k * x) / k ** 1.5 for k in (1, 2.01, 3.03, 4.2))
        self.add(s * e, at, gain=g)

    def whoosh(self, at, length, f0=300, f1=3000, g=0.3, pan=0.0):
        nz = self.noise(length)
        a = self.filt(nz, 'bp', (f0 * 0.7, f0 * 1.4))
        b = self.filt(nz, 'bp', (f1 * 0.7, f1 * 1.4))
        x = self.x(length)[:len(nz)]
        k = x / length
        s = a * (1 - k) + b * k
        e = np.sin(np.pi * k) ** 1.5
        s = s / (np.abs(s).max() + 1e-9)
        self.add(s * e, at, pan, g)

    def boing(self, at, g=0.25, f0=180, f1=600):
        x, e = self.env(0.3, 0.003, 0.12)
        f = f0 + (f1 - f0) * (1 - np.exp(-x * 25))
        self.add(np.sin(2 * np.pi * np.cumsum(f) / SR) * e, at, gain=g)

    def plip(self, at, g=0.3):
        x, e = self.env(0.2, 0.001, 0.05)
        f = 1500 - 900 * x / 0.2
        self.add(np.sin(2 * np.pi * np.cumsum(f) / SR) * e, at, gain=g)

    def pop(self, at, g=0.3, f=500):
        x, e = self.env(0.15, 0.001, 0.03)
        fr = f * (1 + 2 * np.exp(-x * 60))
        self.add(np.sin(2 * np.pi * np.cumsum(fr) / SR) * e, at, gain=g)

    def thud(self, at, g=0.6):
        x, e = self.env(0.35, 0.002, 0.07)
        f = 90 * np.exp(-x * 8) + 40
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * e
        nz = self.filt(self.noise(0.35), 'low', 800) * np.exp(-x * 30)
        self.add(s + nz * 0.5, at, gain=g)

    def zap(self, at, g=0.4):
        x, e = self.env(0.9, 0.003, 0.3)
        f = 2400 * np.exp(-x * 5) + 80
        saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
        nz = self.filt(self.noise(0.9), 'high', 3000) * np.exp(-x * 10)
        self.add((saw * 0.6 + nz * 0.4) * e, at, gain=g)

    def sparkle(self, at, dur, g=0.06, seed=1):
        rr = random.Random(seed)
        tcur = at
        while tcur < at + dur:
            self.blip(tcur, rr.choice([1568, 1760, 2093, 2349, 2637, 3136]), g, rr.uniform(-0.6, 0.6))
            tcur += rr.uniform(0.08, 0.3)

    def rumble(self, at, dur, g=0.4, fade_in=0.5):
        nz = self.filt(self.noise(dur), 'low', 140)
        x = self.x(dur)[:len(nz)]
        e = np.minimum(1, x / fade_in) * np.minimum(1, (dur - x) / 0.3)
        nz /= np.abs(nz).max() + 1e-9
        self.add(nz * e, at, gain=g)

    def roar(self, at, dur, g=0.4):
        """Ola enorme: ruido rosa que crece."""
        nz = self.filt(self.noise(dur), 'low', 900)
        x = self.x(dur)[:len(nz)]
        e = (x / dur) ** 1.5
        nz /= np.abs(nz).max() + 1e-9
        self.add(nz * e, at, gain=g)
        self.rumble(at, dur, g * 0.8, dur * 0.8)

    def step(self, at, g=0.15):
        x, e = self.env(0.08, 0.001, 0.015)
        self.add(self.filt(self.noise(0.08), 'bp', (200, 1200))[:len(e)] * e * 3, at, gain=g)

    def creak(self, at, dur=0.7, g=0.2):
        x = self.x(dur)
        f = 300 + 120 * np.sin(x * 23) + 60 * np.sin(x * 61)
        s = (2 * ((np.cumsum(f) / SR) % 1) - 1) * (0.5 + 0.5 * np.sign(np.sin(x * 140)))
        e = np.sin(np.pi * x / dur)
        self.add(self.filt(s, 'bp', (300, 2500)) * e, at, gain=g)

    def door_slam(self, at, g=0.6):
        self.thud(at, g)
        x, e = self.env(0.4, 0.001, 0.05)
        self.add(self.filt(self.noise(0.4), 'bp', (800, 4000))[:len(e)] * e, at, gain=g * 0.5)

    def glass(self, at, g=0.4):
        for k in range(14):
            self.blip(at + k * 0.012 + random.random() * 0.02, 2500 + random.random() * 4000, g * 0.4, random.uniform(-0.7, 0.7))
        self.add(self.filt(self.noise(0.5), 'high', 4000) * np.exp(-self.x(0.5)[:int(0.5 * SR)] * 9), at, gain=g * 0.6)

    def heart(self, at, g=0.2):
        self.bell(at, 1046, g * 0.6, 0.5)
        self.bell(at + 0.12, 1318, g * 0.6, 0.5)

    def tension(self, at, dur, f0=200, g=0.18):
        x = self.x(dur)
        f = f0 * 2 ** (x * 1.6 / dur * 1.6)
        self.add(np.sin(2 * np.pi * np.cumsum(f) / SR) * (x / dur) ** 2, at, gain=g)

    def hit(self, at, g=0.4, root=55):
        x, e = self.env(3.0, 0.005, 1.1)
        s = np.zeros(len(x))
        for f0 in (root, root * 1.06, root * 1.5, root * 2, root * 2.12, root * 3):
            s += 2 * ((f0 * x) % 1) - 1
        s = self.filt(s / 6, 'low', 1800)
        self.add(s * e, at, gain=g)
        self.thump(at, 1.1)

    def wah(self, at, g=0.3):
        """Trombón triste (wah-wah)."""
        for i, (n, d) in enumerate(((58, 0.35), (57, 0.35), (56, 0.35), (55, 0.9))):
            x = self.x(d)
            vib = 1 + (0.02 * np.sin(2 * np.pi * 6 * x) if i == 3 else 0)
            f = midi(n) * vib
            saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
            e = np.minimum(1, x / 0.03) * np.minimum(1, (d - x) / 0.05)
            self.add(self.filt(saw, 'low', 1200) * e, at + sum(dd for _, dd in ((58, 0.35), (57, 0.35), (56, 0.35))[:i]), gain=g)

    # ---- instrumentos musicales
    def note(self, at, n, dur, inst='pluck', g=0.2, pan=0.0):
        f = midi(n)
        if inst == 'pluck':
            x, e = self.env(dur + 0.4, 0.003, 0.25)
            s = np.sin(2 * np.pi * f * x) + 0.4 * np.sin(4 * np.pi * f * x) * np.exp(-x * 8)
        elif inst == 'musicbox':
            x, e = self.env(dur + 1.2, 0.002, 0.6)
            s = np.sin(2 * np.pi * f * 2 * x) + 0.3 * np.sin(2 * np.pi * f * 4.02 * x) * np.exp(-x * 4)
        elif inst == 'bass':
            x = self.x(dur + 0.1)
            e = np.minimum(1, x / 0.01) * np.exp(-x / max(0.15, dur * 0.8)) * np.minimum(1, (dur + 0.1 - x) / 0.05)
            s = np.sin(2 * np.pi * f * x) + 0.3 * np.sin(4 * np.pi * f * x)
        elif inst == 'pad':
            x = self.x(dur)
            e = np.minimum(1, x / 0.5) * np.minimum(1, (dur - x) / 0.6)
            s = sum(np.sin(2 * np.pi * f * d * x + 0.2 * np.sin(2 * np.pi * 4.5 * x)) for d in (1, 1.003, 0.997)) / 3
        elif inst == 'saw':
            x = self.x(dur + 0.05)
            e = np.minimum(1, x / 0.01) * np.minimum(1, (dur + 0.05 - x) / 0.05)
            s = self.filt(2 * ((f * x) % 1) - 1, 'low', 2200)
        elif inst == 'organ':
            x = self.x(dur)
            e = np.minimum(1, x / 0.02) * np.minimum(1, (dur - x) / 0.08)
            s = np.sin(2 * np.pi * f * x) + 0.5 * np.sin(4 * np.pi * f * x) + 0.25 * np.sin(6 * np.pi * f * x)
        else:
            raise ValueError(inst)
        self.add(s * e, at, pan, g)

    def seq(self, at, bpm, events, inst='pluck', g=0.2, until=None, pan=0.0):
        """events: [(beat, nota_midi, duración_en_beats), ...]"""
        b = 60.0 / bpm
        for (bt, n, d) in events:
            t0 = at + bt * b
            if until is not None and t0 >= until:
                continue
            self.note(t0, n, d * b, inst, g, pan)

    def drums(self, at, bpm, bars, pattern='x.o.x.o.', g=0.25, until=None):
        b = 60.0 / bpm / 2
        for bar in range(bars):
            for i, ch in enumerate(pattern):
                t0 = at + (bar * len(pattern) + i) * b
                if until is not None and t0 >= until:
                    return
                if ch == 'x':
                    self.thump(t0, g * 1.2)
                elif ch == 'o':
                    x, e = self.env(0.15, 0.001, 0.04)
                    self.add(self.filt(self.noise(0.15), 'bp', (1500, 6000))[:len(e)] * e * 2, t0, gain=g)
                elif ch == 'h':
                    x, e = self.env(0.05, 0.001, 0.01)
                    self.add(self.filt(self.noise(0.05), 'high', 7000)[:len(e)] * e * 2, t0, gain=g * 0.5)

    def drone(self, at, dur, g=0.16, root=55):
        x = self.x(dur)
        fade = np.minimum(1, x / 1.5) * np.minimum(1, (dur - x) / 0.6)
        d = (np.sin(2 * np.pi * root * x) * 0.5 + np.sin(2 * np.pi * root * 1.498 * x + np.sin(x * 0.7)) * 0.3
             + np.sin(2 * np.pi * root * 2.005 * x) * 0.12) * (0.75 + 0.25 * np.sin(x * 0.5))
        self.add(d * fade, at, -0.1, g)
        self.add(np.roll(d, 300) * fade, at, 0.1, g)
        wn = self.filt(self.noise(dur), 'low', 400)
        wn /= np.abs(wn).max() + 1e-9
        self.add(wn * fade * (0.6 + 0.4 * np.sin(x * 0.31)), at, gain=g * 0.35)

    def mix_in(self, L, R, at, gain=1.0):
        i = int(at * SR)
        m = min(len(L), self.n - i)
        self.L[i:i + m] += L[:m] * gain
        self.R[i:i + m] += R[:m] * gain

    def write(self, path, dur):
        n = int(dur * SR)
        st = np.stack([self.L[:n], self.R[:n]], 1)
        st /= max(1.0, np.abs(st).max() / 0.9)
        tt = np.arange(n) / SR
        st *= np.minimum(1, (dur - tt) / 0.5)[:, None]
        pcm = (st * 32767).astype(np.int16)
        with wave.open(path, 'wb') as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(pcm.tobytes())


# ============================================================== DIÁLOGOS
def talk(t, lines, who, base=None):
    """Si `who` está hablando en t, devuelve la apertura de boca (0..1); si no, None."""
    for ln in lines:
        t0, t1, sp = ln[0], ln[1], ln[2]
        if sp == who and t0 <= t < t1:
            ph = (t - t0)
            amp = 0.25 + 0.75 * abs(math.sin(ph * 13.0 + 0.3 * math.sin(ph * 5)))
            edge = min(1, (t - t0) / 0.08, (t1 - t) / 0.08)
            return amp * edge
    return None


# ============================================================== CÁMARA
class Cam:
    def __init__(self, cx, cy, z, anchor_y=0.58):
        self.cx, self.cy, self.z, self.ay = cx, cy, z, anchor_y

    def apply(self, cr, p=1.0):
        zp = 1 + (self.z - 1) * p
        cr.translate(W / 2, H * self.ay)
        cr.scale(zp, zp)
        cr.translate(-self.cx * p, -self.cy * p)

    def to_screen(self, x, y):
        return W / 2 + (x - self.cx) * self.z, H * self.ay + (y - self.cy) * self.z


def cam_kf(t, keys, fn=ease, shake_amt=0.0, anchor_y=0.58):
    cx, cy, z = keyframes(t, keys, fn)
    if shake_amt:
        dx, dy = shake(t, shake_amt / z)
        cx += dx
        cy += dy
    return Cam(cx, cy, z, anchor_y)


# ============================================================== FONDOS
def sky(cr, top, bottom):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *top[:3])
    g.add_color_stop_rgb(1, *bottom[:3])
    cr.set_source(g)
    cr.paint()


_rnd = random.Random(11)
CLOUDS = [(_rnd.uniform(-2500, 3500), _rnd.uniform(-900, -500), _rnd.uniform(0.7, 1.4)) for _ in range(12)]
TREES = [(x + _rnd.uniform(-80, 80), _rnd.uniform(0.8, 1.3)) for x in range(-2600, 3600, 340)]
FLOWERS = [(_rnd.uniform(-2600, 3600), _rnd.uniform(20, 300), _rnd.choice([hexc('ff6b7a'), hexc('ffd23a'), WHITE])) for _ in range(90)]


def cloud(cr, x, y, s, alpha=1.0):
    for dx, dy, r in ((-60, 10, 55), (0, -20, 75), (70, 5, 60), (130, 20, 45), (-120, 25, 40)):
        circle(cr, x + dx * s, y + dy * s, r * s)
    cr.set_source_rgba(1, 1, 1, 0.92 * alpha)
    cr.fill()


def tree(cr, x, s):
    rrect(cr, x - 18 * s, -170 * s, 36 * s, 175 * s, 10 * s)
    fill_stroke(cr, hexc('7a4a24'), 5 * s)
    for dx, dy, r in ((0, -260, 110), (-80, -200, 80), (80, -200, 85), (0, -170, 90)):
        circle(cr, x + dx * s, dy * s, r * s)
        fill_stroke(cr, hexc('3fae4c'), 6 * s)
    circle(cr, x - 30 * s, -290 * s, 30 * s)
    cr.set_source_rgba(1, 1, 1, 0.18)
    cr.fill()


def park_bg(cr, t, cam):
    sky(cr, hexc('5ec8ff'), hexc('c9f0ff'))
    # sol
    sx, sy = W * 0.82 - cam.cx * 0.05, H * 0.18
    for k in range(4):
        circle(cr, sx, sy, 90 + k * 40)
        cr.set_source_rgba(1, 0.95, 0.6, 0.12)
        cr.fill()
    circle(cr, sx, sy, 80)
    fill_stroke(cr, hexc('ffe066'), 6, ink=hexc('f5b83d'))
    cr.save()
    cam.apply(cr, 0.2)
    for (x, y, s) in CLOUDS:
        cloud(cr, x + t * 15 * s, y, s)
    cr.restore()
    # colinas lejanas
    cr.save()
    cam.apply(cr, 0.5)
    for i in range(-6, 10):
        circle(cr, i * 520, 380, 470)
        cr.set_source_rgb(0.45, 0.78, 0.45)
        cr.fill()
    cr.restore()
    cr.save()
    cam.apply(cr, 0.8)
    for (x, s) in TREES:
        tree(cr, x, s * 0.9)
    cr.restore()
    # pasto
    cr.save()
    cam.apply(cr, 1.0)
    g = cairo.LinearGradient(0, 0, 0, 800)
    g.add_color_stop_rgb(0, 0.42, 0.82, 0.36)
    g.add_color_stop_rgb(1, 0.22, 0.6, 0.25)
    cr.rectangle(-6000, 0, 14000, 3000)
    cr.set_source(g)
    cr.fill()
    cr.set_line_width(5)
    cr.set_source_rgb(0.3, 0.65, 0.28)
    cr.move_to(-6000, 0)
    cr.line_to(8000, 0)
    cr.stroke()
    for (x, y, c) in FLOWERS:
        for k in range(5):
            a = k * 1.2566
            circle(cr, x + math.cos(a) * 7, y + math.sin(a) * 7, 5)
        setc(cr, c)
        cr.fill()
        circle(cr, x, y, 4)
        setc(cr, GOLD)
        cr.fill()
    cr.restore()


HOUSES = [(x, _rnd.choice([hexc('f2b880'), hexc('9ad1d4'), hexc('f4e285'), hexc('c7a2d8'), hexc('f29e9e')]), _rnd.uniform(380, 560))
          for x in range(-3000, 4000, 430)]


def street_bg(cr, t, cam, night=0.0):
    sky(cr, mix(hexc('6cc9ff'), hexc('141628'), night), mix(hexc('d8f3ff'), hexc('2b2d4a'), night))
    cr.save()
    cam.apply(cr, 0.25)
    for (x, y, s) in CLOUDS[:6]:
        cloud(cr, x + t * 10, y, s, 1 - night)
    cr.restore()
    cr.save()
    cam.apply(cr, 0.9)
    for (x, col, h) in HOUSES:
        rrect(cr, x, -h, 390, h + 10, 8)
        fill_stroke(cr, mix(col, hexc('2a2b40'), night * 0.7), 6)
        poly(cr, [(x - 20, -h), (x + 195, -h - 120), (x + 410, -h)])
        fill_stroke(cr, mix(hexc('b5523b'), hexc('3a2030'), night * 0.6), 6)
        for wx in (x + 50, x + 230):
            rrect(cr, wx, -h + 70, 110, 90, 8)
            fill_stroke(cr, mix(hexc('bfe9ff'), hexc('ffd75e'), night), 5)
        door(cr, x + 150, 0, 90, 150, hexc('6b3e1f'))
    cr.restore()
    cr.save()
    cam.apply(cr, 1.0)
    cr.rectangle(-6000, 0, 14000, 60)
    setc(cr, mix(hexc('c9c9cf'), hexc('4a4a58'), night))
    cr.fill()
    cr.rectangle(-6000, 60, 14000, 3000)
    setc(cr, mix(hexc('5a5c66'), hexc('25262e'), night))
    cr.fill()
    cr.set_line_width(4)
    setc(cr, INK)
    cr.move_to(-6000, 0)
    cr.line_to(8000, 0)
    cr.stroke()
    cr.restore()


LAB_DOORS = []
_r2 = random.Random(21)
for row, (par, y0, sc) in enumerate(((0.35, -40, 0.55), (0.6, -10, 0.78), (1.0, 0, 1.0))):
    xs = -3200
    while xs < 5200:
        code = f'{_r2.randint(1, 99)}\n{_r2.choice("PABCX")}{_r2.randint(1, 40)}'
        col = mix(BROWN, hexc('5b2b8a'), _r2.random() * 0.7)
        LAB_DOORS.append((row, par, xs, y0, sc, code, col, _r2.uniform(0.9, 1.15)))
        xs += _r2.randint(230, 330) * sc


def laberinto_bg(cr, t, cam, special=None):
    """special: dict code->(x) para dibujar puertas concretas en la fila delantera."""
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.2, 0.08, 0.36)
    g.add_color_stop_rgb(0.65, 0.4, 0.22, 0.62)
    g.add_color_stop_rgb(1, 0.25, 0.12, 0.4)
    cr.set_source(g)
    cr.paint()
    # remolinos lejanos
    cr.save()
    cam.apply(cr, 0.1)
    for i in range(8):
        cr.arc(-1200 + i * 500, -500 + (i % 3) * 120, 140 + (i % 4) * 30, t * 0.2 + i, t * 0.2 + i + 4.2)
        cr.set_line_width(10)
        cr.set_source_rgba(0.85, 0.6, 1, 0.08)
        cr.stroke()
    cr.restore()
    for row in (0, 1, 2):
        cr.save()
        par = (0.35, 0.6, 1.0)[row]
        cam.apply(cr, par)
        if row == 2:
            cr.rectangle(-6000, 0, 14000, 3000)
            g2 = cairo.LinearGradient(0, 0, 0, 700)
            g2.add_color_stop_rgb(0, 0.3, 0.16, 0.48)
            g2.add_color_stop_rgb(1, 0.12, 0.05, 0.2)
            cr.set_source(g2)
            cr.fill()
            cr.set_line_width(4)
            cr.set_source_rgba(0.8, 0.6, 1, 0.5)
            cr.move_to(-6000, 0)
            cr.line_to(8000, 0)
            cr.stroke()
        for (rw, p, xs, y0, sc, code, col, hk) in LAB_DOORS:
            if rw != row:
                continue
            if row == 2 and special and any(abs(xs - sx) < 260 for sx in special.values()):
                continue
            dark = 0.55 if row == 0 else (0.3 if row == 1 else 0.0)
            door(cr, xs, y0 + (0 if row == 2 else -60 * (2 - row)), 150 * sc, 270 * sc * hk,
                 mix(col, hexc('1e0d33'), dark), code, font_size=26 * sc, alpha=1.0)
        cr.restore()
    # niebla violeta
    g = cairo.LinearGradient(0, H * 0.3, 0, H * 0.7)
    g.add_color_stop_rgba(0, 0.8, 0.6, 1, 0)
    g.add_color_stop_rgba(0.7, 0.8, 0.6, 1, 0.07)
    g.add_color_stop_rgba(1, 0.8, 0.6, 1, 0)
    cr.rectangle(0, 0, W, H)
    cr.set_source(g)
    cr.fill()


# ============================================================== OBJETOS/EFECTOS
def clothes_pile(cr, x, y, s, shirt, pants, deco=None, alpha=1.0):
    """Ropa caída en el suelo: pantalón con las piernas estiradas y la remera arrugada encima."""
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    # pantalón: dos piernas hacia la derecha
    for dy, ang in ((-8, -0.08), (2, 0.1)):
        cr.save()
        cr.translate(10, dy)
        cr.rotate(ang)
        rrect(cr, 0, -16, 120, 26, 10)
        fill_stroke(cr, pants, 5, alpha=alpha)
        cr.restore()
    rrect(cr, -30, -30, 60, 32, 10)
    fill_stroke(cr, pants, 5, alpha=alpha)
    # remera arrugada (con mangas)
    for sx_, ang in ((-1, -0.5), (1, 0.4)):
        cr.save()
        cr.translate(sx_ * 48, -26)
        cr.rotate(ang)
        rrect(cr, -14, -12, 46 if sx_ > 0 else 40, 22, 9)
        fill_stroke(cr, shirt, 5, alpha=alpha)
        cr.restore()
    cr.move_to(-62, -6)
    cr.curve_to(-62, -60, 62, -66, 60, -6)
    cr.curve_to(30, 4, -30, 4, -62, -6)
    cr.close_path()
    fill_stroke(cr, shirt, 5, alpha=alpha)
    if deco:
        deco(cr, 0, -32, 55, alpha)
    cr.restore()


def portal(cr, x, y, r, t, alpha=1.0, color=(1, 0.12, 0.2)):
    if r <= 1:
        return
    cr.save()
    cr.translate(x, y)
    cr.scale(1, 1.35)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, r * 1.6)
    g.add_color_stop_rgba(0, color[0], color[1], color[2], 0.5 * alpha)
    g.add_color_stop_rgba(1, color[0], color[1], color[2], 0)
    cr.set_source(g)
    circle(cr, 0, 0, r * 1.6)
    cr.fill()
    circle(cr, 0, 0, r)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, r)
    g.add_color_stop_rgba(0, 0.05, 0, 0.02, alpha)
    g.add_color_stop_rgba(0.7, 0.35, 0, 0.06, alpha)
    g.add_color_stop_rgba(1, color[0], color[1], color[2], alpha)
    cr.set_source(g)
    cr.fill()
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(7):
        rr = r * (0.25 + i * 0.11)
        a0 = t * (3 - i * 0.3) + i * 1.3
        cr.arc(0, 0, rr, a0, a0 + 2.2)
        cr.set_line_width(r * 0.04)
        cr.set_source_rgba(1, 0.5, 0.55, 0.6 * alpha)
        cr.stroke()
    circle(cr, 0, 0, r)
    cr.set_line_width(r * 0.06)
    cr.set_source_rgba(1, 0.3, 0.35, alpha)
    cr.stroke()
    cr.restore()


def suction_lines(cr, x, y, t, amt, rad=600):
    if amt <= 0:
        return
    rr = random.Random(int(t * 15))
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(26):
        a = rr.uniform(0, 2 * math.pi)
        k = (t * 2.5 + i / 26) % 1
        r0 = rad * (1 - k)
        cr.move_to(x + math.cos(a) * r0, y + math.sin(a) * r0)
        cr.line_to(x + math.cos(a) * (r0 + 120), y + math.sin(a) * (r0 + 120))
        cr.set_line_width(5)
        cr.set_source_rgba(1, 1, 1, 0.5 * amt * k)
        cr.stroke()


def dizzy_stars(cr, x, y, r, t, alpha=1.0):
    for i in range(3):
        a = t * 5 + i * 2.09
        star(cr, x + math.cos(a) * r * 0.8, y - r * 1.1 + math.sin(a) * r * 0.25, r * 0.16, a, alpha, GOLD)


def tears(cr, x, y, r, t, amt=1.0):
    if amt <= 0:
        return
    for side in (-1, 1):
        for k in range(2):
            ph = (t * 1.4 + k * 0.5 + (0.25 if side > 0 else 0)) % 1
            tx = x + side * r * 0.36
            ty = y + r * 0.05 + ph * r * 0.7
            ellipse(cr, tx, ty, r * 0.06, r * 0.09)
            cr.set_source_rgba(0.55, 0.82, 1, 0.9 * amt * (1 - ph))
            cr.fill()


def hearts(cr, x, y, t, t0, alpha=1.0):
    for i in range(5):
        k = clamp((t - t0 - i * 0.18) / 1.6)
        if k <= 0 or k >= 1:
            continue
        hx = x + math.sin(i * 2.3 + k * 4) * 60
        hy = y - k * 220
        s = 22 * (0.6 + 0.6 * math.sin(k * math.pi))
        cr.save()
        cr.translate(hx, hy)
        cr.move_to(0, s * 0.35)
        cr.curve_to(-s * 1.2, -s * 0.5, -s * 0.4, -s * 1.2, 0, -s * 0.4)
        cr.curve_to(s * 0.4, -s * 1.2, s * 1.2, -s * 0.5, 0, s * 0.35)
        cr.set_source_rgba(1, 0.35, 0.45, alpha * (1 - k) * 1.3)
        cr.fill()
        cr.restore()


def eroded(cr, draw_fn, holes, amount, t=0.0):
    """Dibuja `draw_fn(cr)` con agujeros que crecen (amount 0..1). holes: [(x,y,rmax,delay)]."""
    if amount <= 0:
        draw_fn(cr)
        return
    cr.push_group()
    draw_fn(cr)
    cr.set_operator(cairo.OPERATOR_ATOP)  # borde brillante sólo sobre el personaje
    for (hx, hy, rm, d) in holes:
        k = clamp((amount - d) / 0.35)
        if k > 0:
            circle(cr, hx + math.sin(t * 7 + hx) * 2, hy, rm * k + 7 + 3 * math.sin(t * 30 + hy))
            cr.set_source_rgba(1, 0.35, 0.5, 0.95)
            cr.fill()
    cr.set_operator(cairo.OPERATOR_CLEAR)
    for (hx, hy, rm, d) in holes:
        k = clamp((amount - d) / 0.35)
        if k > 0:
            circle(cr, hx + math.sin(t * 7 + hx) * 2, hy, rm * k)
            cr.fill()
    cr.set_operator(cairo.OPERATOR_OVER)
    cr.pop_group_to_source()
    cr.paint()


def make_holes(x, y, r, n=22, seed=1):
    rr = random.Random(seed)
    out = []
    for i in range(n):
        a = rr.uniform(0, 2 * math.pi)
        d = r * math.sqrt(rr.random()) * 1.05
        out.append((x + math.cos(a) * d, y + math.sin(a) * d, rr.uniform(0.25, 0.5) * r, rr.uniform(0, 0.65)))
    return out


def letterbox_text(cr, s, alpha=1.0, y=None):
    """Rótulo grande (fechas, lugares)."""
    if alpha <= 0:
        return
    y = y or H * 0.16
    cr.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(64)
    ext = cr.text_extents(s)
    rrect(cr, W / 2 - ext.width / 2 - 40, y - 70, ext.width + 80, 100, 22)
    cr.set_source_rgba(0.05, 0.05, 0.08, 0.75 * alpha)
    cr.fill()
    text(cr, s, W / 2, y, 64, WHITE, alpha=alpha)


def fade(cr, amt, color=(0.04, 0.035, 0.06)):
    if amt > 0:
        cr.set_source_rgba(color[0], color[1], color[2], amt)
        cr.paint()


def thought(cr, x, y, s, draw_icon, alpha=1.0):
    """Globo de pensamiento con un icono dibujado dentro."""
    if alpha <= 0:
        return
    for i, (dx, dy, rr) in enumerate(((-s * 0.9, s * 1.25, s * 0.12), (-s * 0.6, s * 0.95, s * 0.18))):
        circle(cr, x + dx, y + dy, rr)
        fill_stroke(cr, WHITE, s * 0.05, alpha=alpha)
    ellipse(cr, x, y, s * 1.25, s * 0.85)
    fill_stroke(cr, WHITE, s * 0.07, alpha=alpha)
    cr.save()
    draw_icon(cr, x, y, s * 0.55, alpha)
    cr.restore()


def icon_phone(cr, x, y, s, alpha=1.0):
    rrect(cr, x - s * 0.35, y - s * 0.6, s * 0.7, s * 1.2, s * 0.12)
    fill_stroke(cr, hexc('3a3d4a'), s * 0.08, alpha=alpha)
    rrect(cr, x - s * 0.27, y - s * 0.48, s * 0.54, s * 0.86, s * 0.06)
    cr.set_source_rgba(0.5, 0.85, 1, alpha)
    cr.fill()


def icon_taxi(cr, x, y, s, alpha=1.0):
    rrect(cr, x - s, y - s * 0.2, s * 2, s * 0.6, s * 0.25)
    fill_stroke(cr, GOLD, s * 0.08, alpha=alpha)
    rrect(cr, x - s * 0.55, y - s * 0.6, s * 1.1, s * 0.5, s * 0.2)
    fill_stroke(cr, GOLD, s * 0.08, alpha=alpha)
    for wx in (x - s * 0.55, x + s * 0.55):
        circle(cr, wx, y + s * 0.42, s * 0.22)
        fill_stroke(cr, hexc('3a3a44'), s * 0.06, alpha=alpha)


def icon_door(cr, x, y, s, alpha=1.0, label='?'):
    door(cr, x - s * 0.45, y + s * 0.7, s * 0.9, s * 1.4, BROWN, label, font_size=s * 0.45, alpha=alpha)


def icon_head(cr, x, y, s, alpha=1.0):
    matheo_head(cr, x, y, s * 0.6, 'normal', 'smile', alpha=alpha)


def icon_house(cr, x, y, s, alpha=1.0):
    rrect(cr, x - s * 0.6, y - s * 0.2, s * 1.2, s * 0.8, s * 0.06)
    fill_stroke(cr, hexc('f2b880'), s * 0.07, alpha=alpha)
    poly(cr, [(x - s * 0.75, y - s * 0.2), (x, y - s * 0.8), (x + s * 0.75, y - s * 0.2)])
    fill_stroke(cr, hexc('b5523b'), s * 0.07, alpha=alpha)


# ============================================================== EPISODIO
class Scene:
    def __init__(self, name, dur, draw, sound=None, lines=()):
        self.name, self.dur, self.draw, self.sound, self.lines = name, dur, draw, sound, list(lines)


def fmt_srt(t):
    ms = int(round(t * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


def render_episode(scenes, out, title='CABEZAS'):
    starts = []
    acc = 0.0
    for sc in scenes:
        starts.append(acc)
        acc += sc.dur
    total = acc
    au = Audio(total)
    for sc, s0 in zip(scenes, starts):
        if sc.sound:
            sc.sound(au, s0)
    wav = out.replace('.mp4', '.wav')
    au.write(wav, total)
    # subtítulos
    srt = out.replace('.mp4', '.srt')
    k = 1
    with open(srt, 'w', encoding='utf-8') as f:
        for sc, s0 in zip(scenes, starts):
            for ln in sc.lines:
                t0, t1, sp, txt = ln[:4]
                if not txt:
                    continue
                f.write(f'{k}\n{fmt_srt(s0 + t0)} --> {fmt_srt(s0 + t1)}\n{sp}: {txt}\n\n')
                k += 1
    nframes = int(round(total * FPS))
    tmp = out.replace('.mp4', '.tmp.mp4')
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', tmp],
                          stdin=subprocess.PIPE)
    si = 0
    for f in range(nframes):
        T = f / FPS
        while si + 1 < len(scenes) and T >= starts[si + 1]:
            si += 1
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        cr = cairo.Context(surf)
        scenes[si].draw(cr, T - starts[si])
        ff.stdin.write(bytes(surf.get_data()))
        if f % 300 == 0:
            print(f'  {scenes[si].name}: frame {f}/{nframes}', flush=True)
    ff.stdin.close()
    ff.wait()
    # normalización de volumen
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-c:v', 'copy', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11',
                    '-ar', '44100', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
    os.remove(tmp)
    os.remove(wav)
    return total, starts


def preview(scenes, times, prefix):
    starts = []
    acc = 0.0
    for sc in scenes:
        starts.append(acc)
        acc += sc.dur
    outs = []
    for T in times:
        si = max(i for i, s in enumerate(starts) if s <= T)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        cr = cairo.Context(surf)
        scenes[si].draw(cr, T - starts[si])
        p = f'{prefix}_{T:06.1f}.png'
        surf.write_to_png(p)
        outs.append(p)
    return outs


# ============================================================== GLOBOS DE DIÁLOGO CON ICONOS
def _txt_k(txt):
    return 1.0 if len(txt) < 2 else (0.72 if len(txt) < 3 else 0.6)


TEXT_ICONS = set()


def _slot(ic):
    """Ancho relativo que ocupa un icono dentro del globo."""
    if ic in TEXT_ICONS and len(ic) > 2:
        return max(1.0, 0.66 * _txt_k(ic) * len(ic) + 0.15)
    return 1.0


def _ico_text(cr, x, y, s, txt, color=INK, rot=0.0):
    cr.save()
    cr.translate(x, y)
    cr.rotate(rot)
    k = _txt_k(txt)
    text(cr, txt, 0, s * 0.36, s * k, color)
    cr.restore()


def _mini_face(cr, x, y, s, base=WHITE, eyes_=None, mouth_=None):
    shaded_ball(cr, x, y, s * 0.46, base, darken(base, 0.15), lw=s * 0.05)
    if eyes_:
        eyes_(cr, x, y, s * 0.46)
    if mouth_:
        mouth_(cr, x, y, s * 0.46)


def _ico_no(cr, x, y, s):
    circle(cr, x, y, s * 0.4)
    cr.set_line_width(s * 0.12)
    cr.set_source_rgb(0.9, 0.1, 0.15)
    cr.stroke()
    cr.move_to(x - s * 0.28, y - s * 0.28)
    cr.line_to(x + s * 0.28, y + s * 0.28)
    cr.stroke()


def _ico_angry(cr, x, y, s):
    cr.set_line_width(s * 0.13)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgb(0.9, 0.1, 0.15)
    for a in (0.785, 2.356, 3.927, 5.498):
        cx, cy = x + math.cos(a) * s * 0.22, y + math.sin(a) * s * 0.22
        cr.move_to(cx + math.cos(a + 1.2) * s * 0.17, cy + math.sin(a + 1.2) * s * 0.17)
        cr.curve_to(cx, cy, cx, cy, cx + math.cos(a - 1.2) * s * 0.17, cy + math.sin(a - 1.2) * s * 0.17)
        cr.stroke()


def _ico_heart(cr, x, y, s, broken=False):
    cr.save()
    cr.translate(x, y + s * 0.05)
    k = s * 0.42
    cr.move_to(0, k * 0.75)
    cr.curve_to(-k * 1.3, -k * 0.2, -k * 0.55, -k * 1.15, 0, -k * 0.4)
    cr.curve_to(k * 0.55, -k * 1.15, k * 1.3, -k * 0.2, 0, k * 0.75)
    fill_stroke(cr, hexc('ff4d6a'), s * 0.05)
    if broken:
        cr.move_to(0, -k * 0.4)
        cr.line_to(-k * 0.15, 0)
        cr.line_to(k * 0.12, k * 0.2)
        cr.line_to(0, k * 0.75)
        cr.set_line_width(s * 0.08)
        setc(cr, WHITE)
        cr.stroke()
    cr.restore()


def _ico_arrow(cr, x, y, s, d=1):
    cr.save()
    cr.translate(x, y)
    cr.scale(d, 1)
    poly(cr, [(-s * 0.4, -s * 0.12), (s * 0.05, -s * 0.12), (s * 0.05, -s * 0.3), (s * 0.42, 0),
              (s * 0.05, s * 0.3), (s * 0.05, s * 0.12), (-s * 0.4, s * 0.12)])
    fill_stroke(cr, hexc('3a8dff'), s * 0.05)
    cr.restore()


def _ico_eye(cr, x, y, s):
    cr.move_to(x - s * 0.45, y)
    cr.curve_to(x - s * 0.2, y - s * 0.35, x + s * 0.2, y - s * 0.35, x + s * 0.45, y)
    cr.curve_to(x + s * 0.2, y + s * 0.35, x - s * 0.2, y + s * 0.35, x - s * 0.45, y)
    fill_stroke(cr, WHITE, s * 0.07)
    circle(cr, x, y, s * 0.16)
    setc(cr, INK)
    cr.fill()


def _ico_sweat(cr, x, y, s):
    sweat(cr, x - s * 0.75 * 0.5 / 0.5 * 0 - s * 0.6, y + s * 0.2, s * 0.9)


def _ico_dots(cr, x, y, s):
    for i in (-1, 0, 1):
        circle(cr, x + i * s * 0.28, y + s * 0.1, s * 0.08)
        setc(cr, INK)
        cr.fill()


def _ico_wave(cr, x, y, s):
    cr.move_to(x - s * 0.45, y + s * 0.35)
    cr.curve_to(x - s * 0.4, y - s * 0.3, x + s * 0.3, y - s * 0.5, x + s * 0.4, y - s * 0.05)
    cr.curve_to(x + s * 0.2, y - s * 0.2, x, y, x + s * 0.1, y + s * 0.35)
    cr.close_path()
    fill_stroke(cr, GEM_R, s * 0.05)


def _ico_run(cr, x, y, s):
    matheo_head(cr, x + s * 0.12, y, s * 0.3, 'scared', 'o', look=(1, 0))
    cr.set_line_width(s * 0.06)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    setc(cr, INK)
    for i in (-1, 0, 1):
        cr.move_to(x - s * 0.25, y + i * s * 0.16)
        cr.line_to(x - s * 0.48, y + i * s * 0.16)
    cr.stroke()


def _face_eyes(style):
    def f(cr, x, y, r):
        eyes(cr, x, y, r, style)
    return f


def _face_mouth(kind):
    def f(cr, x, y, r):
        mouth(cr, x, y, r, kind)
    return f


def _ico_plead(cr, x, y, s):  # cara suplicante :3 con ojos brillantes
    r = s * 0.46
    shaded_ball(cr, x, y, r, hexc('eebd93'), hexc('c98f62'), lw=s * 0.05)
    for side in (-1, 1):
        circle(cr, x + side * r * 0.36, y - r * 0.1, r * 0.2)
        setc(cr, INK)
        cr.fill()
        circle(cr, x + side * r * 0.36 - r * 0.06, y - r * 0.16, r * 0.08)
        setc(cr, WHITE)
        cr.fill()
    _ico_text(cr, x, y + r * 0.42, s * 0.42, 'ω', MOUTH)


def _ico_matheo_h(cr, x, y, s):
    r = s * 0.46
    shaded_ball(cr, x, y, r, SKIN, SKIN_SH, lw=s * 0.05)
    cr.save()
    circle(cr, x, y, r)
    cr.clip()
    ellipse(cr, x, y - r * 0.9, r * 1.1, r * 0.5)
    setc(cr, HAIR)
    cr.fill()
    cr.restore()
    eyes(cr, x, y + r * 0.05, r, 'normal')


ICONS = {
    '?': lambda cr, x, y, s: _ico_text(cr, x, y, s, '?', hexc('2f6fe0')),
    '!': lambda cr, x, y, s: _ico_text(cr, x, y, s, '!', hexc('e0262f')),
    '!?': lambda cr, x, y, s: _ico_text(cr, x, y, s, '!?', hexc('e0262f')),
    '!!': lambda cr, x, y, s: _ico_text(cr, x, y, s, '!!', hexc('e0262f')),
    ':3': lambda cr, x, y, s: _ico_text(cr, x, y, s, ':3', INK),
    ':^': lambda cr, x, y, s: _ico_text(cr, x, y, s, ':^', INK),
    ':(': lambda cr, x, y, s: _ico_text(cr, x, y, s, ':(', INK),
    ':D': lambda cr, x, y, s: _ico_text(cr, x, y, s, ':D', INK),
    '...': _ico_dots,
    'no': _ico_no,
    'angry': _ico_angry,
    'heart': _ico_heart,
    'broken': lambda cr, x, y, s: _ico_heart(cr, x, y, s, True),
    'phone': lambda cr, x, y, s: icon_phone(cr, x, y, s * 0.6),
    'taxi': lambda cr, x, y, s: icon_taxi(cr, x, y, s * 0.42),
    'house': lambda cr, x, y, s: icon_house(cr, x, y, s * 0.6),
    'door': lambda cr, x, y, s: icon_door(cr, x, y, s * 0.6),
    'gem_g': lambda cr, x, y, s: gem(cr, x, y, s * 0.36, 'green'),
    'gem_r': lambda cr, x, y, s: gem(cr, x, y, s * 0.36, 'red'),
    'arrow': lambda cr, x, y, s: _ico_arrow(cr, x, y, s, 1),
    'arrow_l': lambda cr, x, y, s: _ico_arrow(cr, x, y, s, -1),
    'eye': _ico_eye,
    'sweat': lambda cr, x, y, s: sweat(cr, x - s * 2.25, y + s * 1.0, s * 3.0),
    'wave': _ico_wave,
    'run': _ico_run,
    'plead': _ico_plead,
    'laugh': lambda cr, x, y, s: or_head(cr, x, y, s * 0.42, 'grin', glow=0),
    'or': lambda cr, x, y, s: or_head(cr, x, y, s * 0.42, 'smirk', glow=0),
    'head': lambda cr, x, y, s: matheo_head(cr, x, y, s * 0.42, 'normal', 'sad'),
    'head_scared': lambda cr, x, y, s: matheo_head(cr, x, y, s * 0.42, 'scared', 'scream', open_amt=0.6),
    'sad': lambda cr, x, y, s: (matheo_head(cr, x, y, s * 0.42, 'sad', 'sad'), tears(cr, x, y, s * 0.42, 0.3)),
    'matheo_h': _ico_matheo_h,
    'abuela': lambda cr, x, y, s: abuela_head(cr, x, y + s * 0.05, s * 0.36, 'smile', clothes='color'),
    'abuela_x': lambda cr, x, y, s: eroded(cr, lambda c: abuela_head(c, x, y + s * 0.05, s * 0.36, 'o', clothes='color'),
                                           make_holes(x, y, s * 0.36, 5, 2), 0.45),
    'exe': lambda cr, x, y, s: exe_head(cr, x, y, s * 0.42, 'grin'),
    'star': lambda cr, x, y, s: star(cr, x, y, s * 0.42, 0, 1, GOLD),
    'boom': lambda cr, x, y, s: star(cr, x, y, s * 0.45, 0.3, 1, hexc('ff9a3a')),
}

# emoticones de texto extra (pedidos por el autor)
for _e in [':<', ':)', ':,(', ':0', '>:(', '>:)', '>:<', '>:>', ':L', '._.', '-_-', '0-0', '7///7', '•-•', 'UwU', '7w7', '0∆0', '>∆<', '0o0', '>0<']:
    ICONS.setdefault(_e, (lambda e: lambda cr, x, y, s: _ico_text(cr, x, y, s, e, INK))(_e))
TEXT_ICONS.update([':<', ':)', ':,(', ':0', '>:(', '>:)', '>:<', '>:>', ':L', '._.', '-_-', '0-0', '7///7', '•-•', 'UwU', '7w7', '0∆0', '>∆<', '0o0', '>0<'])
TEXT_ICONS.update(['?', '!', '!?', '!!', ':3', ':^', ':(', ':D'])


def speech(cr, x, y, icons, alpha=1.0, pop=1.0, size=80, tail_dx=0.0):
    """Globo de diálogo con iconos. (x,y) = punta de la cola (sobre el personaje)."""
    if alpha <= 0 or not icons:
        return
    n = len(icons)
    pad = size * 0.32
    slots = [_slot(ic) * size for ic in icons]
    bw = sum(slots) + (n - 1) * size * 0.15 + pad * 2
    bh = size + pad * 2
    bx = x - bw / 2 + tail_dx
    bx = min(max(bx, 20), W - bw - 20)
    by = y - bh - size * 0.45
    by = max(by, 20)
    cr.save()
    k = ease_out_back(clamp(pop))
    cx, cy = bx + bw / 2, by + bh
    cr.translate(cx, cy)
    cr.scale(k, k)
    cr.translate(-cx, -cy)
    # sombra
    rrect(cr, bx + 6, by + 8, bw, bh, bh * 0.45)
    cr.set_source_rgba(0, 0, 0, 0.25 * alpha)
    cr.fill()
    # cola
    tx = min(max(x, bx + bh * 0.4), bx + bw - bh * 0.4)
    cr.move_to(tx - size * 0.22, by + bh - 4)
    cr.line_to(x, min(y, by + bh + size * 0.5))
    cr.line_to(tx + size * 0.22, by + bh - 4)
    cr.close_path()
    fill_stroke(cr, WHITE, size * 0.07, alpha=alpha)
    rrect(cr, bx, by, bw, bh, bh * 0.45)
    fill_stroke(cr, WHITE, size * 0.07, alpha=alpha)
    cr.move_to(tx - size * 0.18, by + bh - 2)
    cr.line_to(tx + size * 0.18, by + bh - 2)
    cr.set_line_width(size * 0.12)
    setc(cr, WHITE, alpha)
    cr.stroke()
    # iconos
    ix0 = bx + pad
    for i, ic in enumerate(icons):
        ix = ix0 + slots[i] / 2
        ix0 += slots[i] + size * 0.15
        iy = by + pad + size / 2
        cr.save()
        cr.push_group()
        ICONS[ic](cr, ix, iy, size)
        cr.pop_group_to_source()
        cr.paint_with_alpha(alpha)
        cr.restore()
    cr.restore()


def say(cr, cam, t, lines, who, wx, wy, size=80):
    """Dibuja el globo de iconos de la línea activa de `who`. (wx,wy) = punto sobre la cabeza (mundo)."""
    for ln in lines:
        if len(ln) < 5 or ln[2] != who:
            continue
        t0, t1, icons = ln[0], ln[1], ln[4]
        if not (t0 - 0.05 <= t < t1 + 0.4):
            continue
        phases = icons if icons and isinstance(icons[0], (list, tuple)) else [icons]
        frac = clamp((t - t0) / max(0.01, t1 - t0), 0, 0.999)
        ph = phases[int(frac * len(phases))]
        pstart = t0 + (t1 - t0) * int(frac * len(phases)) / len(phases)
        pop = seg(t, pstart - 0.05, pstart + 0.2)
        alpha = 1 - seg(t, t1 + 0.15, t1 + 0.4)
        sx, sy = cam.to_screen(wx, wy) if cam is not None else (wx, wy)
        speech(cr, sx, sy, ph, alpha, pop, size)
        return
