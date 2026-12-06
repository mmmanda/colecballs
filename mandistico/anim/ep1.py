"""Countryballs Mandístico · EP 1: «La República de MM Manda» (Short vertical 1080x1920).

Uso:
  python3 ep1.py                       -> lista de escenas y tiempos
  python3 ep1.py render [salida.mp4]
  python3 ep1.py preview T1,T2,... prefijo
  python3 ep1.py ficha [salida.png]    -> hoja de diseño de los personajes
"""
import math, os, sys, random
import numpy as np
import cairo
from scipy.spatial import Voronoi

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, '..', '..', 'cabezas', 'anim'))
import engine
from cab import hexc, mix, lighten, darken, setc, circle, ellipse, rrect, fill_stroke, poly, text, star, INK, WHITE
from engine import Audio, Scene, Cam, cam_kf, render_episode, preview, fade
from minipiloto import clamp, seg, ease, ease_out, ease_out_back, lerp, keyframes, pulse, shake

W, H = 1080, 1920
engine.W, engine.H = W, H          # el motor pasa a formato vertical
ANCHOR = 0.40                      # altura de la cámara (deja lugar abajo para los subtítulos)

# ---------------------------------------------------------------- colores
OCEAN = hexc('2a9df4')
ARG_C = hexc('2fcfff')             # territorio argentino
MMM_C = hexc('12e2a8')             # territorio de MM Manda
CHILE = hexc('b3121f')
BOLIVIA = hexc('f7c72f')
PARAGUAY = hexc('0d7a5a')
BRASIL = hexc('0b5d1e')
URUGUAY = hexc('6f8ff0')
FLAG_BLUE = hexc('74acdf')
SUN = hexc('f6b40e')
MM_BG = hexc('2fb7f2')
MM_DARK = hexc('1b3fd0')


# ---------------------------------------------------------------- mapa
def P(lon, lat):
    return (lon + 64.0) * 100.0, (-lat - 35.0) * 115.0


ARG = [(-65.6, -22.1), (-64.3, -22.8), (-62.8, -22.0), (-61.5, -23.3), (-59.5, -24.4), (-57.6, -25.3), (-58.3, -26.9),
       (-58.6, -27.3), (-56.6, -27.5), (-55.7, -27.4), (-54.6, -25.6), (-53.7, -26.2), (-55.7, -28.1), (-57.6, -30.2),
       (-58.1, -33.0), (-58.4, -34.0), (-58.4, -34.6), (-57.2, -35.3), (-56.7, -36.4), (-57.5, -38.0), (-59.0, -38.6),
       (-62.0, -38.9), (-62.3, -40.6), (-65.0, -41.0), (-64.5, -42.5), (-65.0, -43.5), (-67.5, -46.0), (-65.8, -47.8),
       (-67.7, -49.5), (-68.4, -50.2), (-69.0, -51.6), (-68.4, -52.3), (-71.9, -52.0), (-72.3, -50.5), (-73.3, -49.0),
       (-72.0, -47.0), (-71.7, -45.0), (-71.6, -42.0), (-71.9, -40.0), (-71.0, -37.5), (-70.4, -36.0), (-70.0, -33.0),
       (-70.5, -31.0), (-69.7, -28.5), (-68.5, -27.0), (-68.6, -25.0), (-67.0, -23.5), (-66.8, -22.3)]
FUEGO = [(-68.6, -52.6), (-68.6, -54.9), (-66.5, -55.0), (-65.2, -54.6), (-67.0, -53.6), (-68.3, -52.7)]
CHILE_P = [(-69.5, -17.5), (-68.5, -22.0), (-67.0, -23.5), (-68.6, -25.0), (-68.5, -27.0), (-69.7, -28.5), (-70.5, -31.0),
           (-70.0, -33.0), (-70.4, -36.0), (-71.0, -37.5), (-71.9, -40.0), (-71.6, -42.0), (-71.7, -45.0), (-72.0, -47.0),
           (-73.3, -49.0), (-72.3, -50.5), (-71.9, -52.0), (-68.4, -52.3), (-70.0, -53.0), (-71.0, -54.2), (-74.0, -53.0),
           (-75.3, -51.0), (-75.5, -48.0), (-74.5, -45.0), (-73.7, -41.5), (-73.5, -38.0), (-72.6, -36.0), (-71.6, -33.0),
           (-71.5, -30.0), (-70.6, -27.0), (-70.2, -23.0), (-70.3, -18.0)]
BOLIVIA_P = [(-69.5, -17.5), (-69.0, -12.0), (-60.0, -12.0), (-58.0, -16.0), (-58.0, -19.8), (-61.0, -19.5),
             (-62.6, -22.2), (-62.8, -22.0), (-64.3, -22.8), (-65.6, -22.1), (-66.8, -22.3), (-67.0, -23.5), (-68.5, -22.0)]
PARAGUAY_P = [(-62.6, -22.2), (-61.0, -19.5), (-58.0, -19.8), (-57.8, -22.1), (-55.8, -22.3), (-54.4, -24.0),
              (-54.6, -25.6), (-55.7, -27.4), (-56.6, -27.5), (-58.6, -27.3), (-58.3, -26.9), (-57.6, -25.3),
              (-59.5, -24.4), (-61.5, -23.3)]
BRASIL_P = [(-58.0, -16.0), (-60.0, -12.0), (-40.0, -12.0), (-40.0, -22.0), (-44.0, -23.5), (-48.5, -28.5),
            (-50.0, -30.5), (-53.4, -33.7), (-55.6, -30.9), (-57.6, -30.2), (-55.7, -28.1), (-53.7, -26.2),
            (-54.6, -25.6), (-54.4, -24.0), (-55.8, -22.3), (-57.8, -22.1), (-58.0, -19.8)]
URUGUAY_P = [(-57.6, -30.2), (-55.6, -30.9), (-53.4, -33.7), (-54.9, -34.9), (-56.2, -34.9), (-57.9, -34.4),
             (-58.4, -33.9), (-58.1, -33.0)]
COUNTRIES = [(CHILE_P, CHILE), (BOLIVIA_P, BOLIVIA), (PARAGUAY_P, PARAGUAY), (BRASIL_P, BRASIL), (URUGUAY_P, URUGUAY),
             (ARG, ARG_C), (FUEGO, ARG_C)]
ARG_W = [P(*p) for p in ARG]
FUEGO_W = [P(*p) for p in FUEGO]


def inside(pt, poly_):
    x, y = pt
    c = False
    n = len(poly_)
    for i in range(n):
        x1, y1 = poly_[i]
        x2, y2 = poly_[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def _build_cells():
    rr = random.Random(12)
    lands = [[P(*p) for p in pg] for pg, _ in COUNTRIES]
    seeds = []
    x0, y0 = P(-78, -10)
    x1, y1 = P(-38, -57)
    tries = 0
    while len(seeds) < 900 and tries < 60000:
        tries += 1
        pt = (rr.uniform(x0, x1), rr.uniform(y0, y1))
        if any(inside(pt, l) for l in lands):
            # más densidad dentro de Argentina, como en el juego
            if inside(pt, ARG_W) or rr.random() < 0.45:
                seeds.append(pt)
    far = [(-20000, -20000), (20000, -20000), (-20000, 20000), (20000, 20000)]
    vor = Voronoi(np.array(seeds + far))
    cells = []
    for i in range(len(seeds)):
        reg = vor.regions[vor.point_region[i]]
        if -1 in reg or not reg:
            cells.append(None)
            continue
        cells.append([tuple(vor.vertices[v]) for v in reg])
    edges = []
    for (a, b) in vor.ridge_vertices:
        if a >= 0 and b >= 0:
            edges.append((tuple(vor.vertices[a]), tuple(vor.vertices[b])))
    return seeds, cells, edges


SEEDS, CELLS, EDGES = _build_cells()
START_W = P(-63.6, -27.6)
START = min(range(len(SEEDS)), key=lambda i: (SEEDS[i][0] - START_W[0]) ** 2 + (SEEDS[i][1] - START_W[1]) ** 2)
MX, MY = SEEDS[START]
_grow = P(-63.2, -26.6)
ARG_CELLS = [i for i in range(len(SEEDS)) if inside(SEEDS[i], ARG_W) and CELLS[i]]
ORDER = sorted([i for i in ARG_CELLS if i != START],
               key=lambda i: math.hypot(SEEDS[i][0] - _grow[0], (SEEDS[i][1] - _grow[1]) * 0.85))[:24]


def cell_path(cr, i):
    poly(cr, CELLS[i])


def land_path(cr, pts):
    cr.move_to(*pts[0])
    for p in pts[1:]:
        cr.line_to(*p)
    cr.close_path()


def draw_map(cr, cam, owned, flash=None, glow=None, t=0.0):
    """owned: conjunto de celdas de MM Manda. flash: {celda: 0..1} (borde rojo antes de anexar).
    glow: (celda, amt) para el brillo de nacimiento."""
    setc(cr, OCEAN)
    cr.paint()
    cr.save()
    cam.apply(cr)
    lw = 2.2 / cam.z
    for pg, col in COUNTRIES:
        pts = [P(*p) for p in pg]
        land_path(cr, pts)
        setc(cr, col)
        cr.fill()
    # territorio de MM Manda
    cr.save()
    land_path(cr, ARG_W)
    cr.clip()
    for i in owned:
        cell_path(cr, i)
        setc(cr, MMM_C)
        cr.fill()
    if glow:
        i, a = glow
        cell_path(cr, i)
        cr.set_source_rgba(1, 1, 1, 0.75 * a)
        cr.fill()
    cr.restore()
    # bordes de celdas (blancos)
    cr.set_line_width(lw)
    cr.set_source_rgba(1, 1, 1, 0.55)
    for (a, b) in EDGES:
        cr.move_to(*a)
        cr.line_to(*b)
    cr.stroke()
    # contornos de países
    for pg, col in COUNTRIES:
        land_path(cr, [P(*p) for p in pg])
        cr.set_line_width(lw * 1.6)
        cr.set_source_rgba(1, 1, 1, 0.85)
        cr.stroke()
    if flash:
        for i, a in flash.items():
            if a > 0:
                cr.save()
                land_path(cr, ARG_W)
                cr.clip()
                cell_path(cr, i)
                cr.set_source_rgba(0.5, 1, 1, 0.35 * a)
                cr.fill_preserve()
                cr.set_line_width(lw * 3)
                cr.set_source_rgba(0.85, 0.15, 0.2, a)
                cr.stroke()
                cr.restore()
    cr.restore()


# ---------------------------------------------------------------- countryballs
def flag_arg(cr, x, y, r):
    cr.rectangle(x - r, y - r, 2 * r, 2 * r)
    setc(cr, WHITE)
    cr.fill()
    for yy in (y - r, y + r / 3):
        cr.rectangle(x - r, yy, 2 * r, 2 * r / 3)
        setc(cr, FLAG_BLUE)
        cr.fill()
    # sol de mayo
    cr.set_line_width(r * 0.035)
    setc(cr, SUN)
    for k in range(16):
        a = k * math.pi / 8
        l = r * (0.27 if k % 2 else 0.31)
        cr.move_to(x + math.cos(a) * r * 0.13, y + math.sin(a) * r * 0.13)
        cr.line_to(x + math.cos(a) * l, y + math.sin(a) * l)
    cr.stroke()
    circle(cr, x, y, r * 0.13)
    fill_stroke(cr, SUN, r * 0.02, ink=hexc('8a5a00'))


def flag_mmm(cr, x, y, r):
    cr.rectangle(x - r, y - r, 2 * r, 2 * r)
    setc(cr, MM_BG)
    cr.fill()
    pts = [(-0.58, 1.0), (-0.48, 0.2), (-0.32, -0.72), (-0.16, 0.0), (0.08, -0.92), (0.3, 0.2), (0.38, 1.0)]
    poly(cr, [(x + px * r, y + py * r) for px, py in pts])
    setc(cr, MM_DARK)
    cr.fill()
    text(cr, 'M', x - r * 0.06, y + r * 0.62, r * 0.34, INK)


def flag_plain(cr, x, y, r):
    cr.rectangle(x - r, y - r, 2 * r, 2 * r)
    setc(cr, MMM_C)
    cr.fill()


def cb_eyes(cr, x, y, r, kind='normal', look=(0.0, 0.0), face=0.0):
    """Ojos de countryball. face: hacia dónde mira la cara (-1..1)."""
    lx, ly = look
    ex0 = x + (face * 0.28 + lx * 0.08) * r
    ey = y - r * 0.08 + ly * r * 0.07
    sep = r * 0.3
    w, h = r * 0.19, r * 0.25
    if kind == 'wide':
        w, h = r * 0.22, r * 0.3
    for side in (-1, 1):
        ex = ex0 + side * sep
        cr.set_line_width(r * 0.05)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        if kind == 'happy':   # ^ ^
            cr.move_to(ex - w, ey + h * 0.2)
            cr.curve_to(ex - w * 0.5, ey - h * 0.8, ex + w * 0.5, ey - h * 0.8, ex + w, ey + h * 0.2)
            setc(cr, INK)
            cr.stroke()
            continue
        if kind == 'closed':  # durmiendo / tranquilo
            cr.move_to(ex - w, ey)
            cr.curve_to(ex - w * 0.5, ey + h * 0.7, ex + w * 0.5, ey + h * 0.7, ex + w, ey)
            setc(cr, INK)
            cr.stroke()
            continue
        ellipse(cr, ex, ey, w, h)
        fill_stroke(cr, WHITE, r * 0.045)
        if kind in ('half', 'angry', 'smug'):
            cr.save()
            ellipse(cr, ex, ey, w * 1.08, h * 1.08)
            cr.clip()
            if kind == 'half' or kind == 'smug':
                cut = ey - h * (0.05 if kind == 'half' else 0.15)
                cr.rectangle(ex - w * 1.2, ey - h * 1.2, w * 2.4, cut - (ey - h * 1.2))
            else:
                k = side * 0.45
                poly(cr, [(ex - w * 1.2, ey - h * 1.2), (ex + w * 1.2, ey - h * 1.2),
                          (ex + w * 1.2, ey - h * (0.1 - k)), (ex - w * 1.2, ey - h * (0.1 + k))])
            cr.restore()
            cr.save()
            ellipse(cr, ex, ey, w * 1.08, h * 1.08)
            cr.clip()
            if kind == 'angry':
                k = side * 0.45
                poly(cr, [(ex - w * 1.3, ey - h * 1.3), (ex + w * 1.3, ey - h * 1.3),
                          (ex + w * 1.3, ey - h * (0.1 - k)), (ex - w * 1.3, ey - h * (0.1 + k))])
            else:
                cut = ey - h * (0.05 if kind == 'half' else 0.15)
                cr.rectangle(ex - w * 1.3, ey - h * 1.3, w * 2.6, cut - (ey - h * 1.3))
            cr.restore()
            # párpado: se pinta con el color de la piel (se resuelve en cball, que lo dibuja dentro del clip)
            cr.set_line_width(r * 0.045)
            setc(cr, INK)
            if kind == 'angry':
                k = side * 0.45
                cr.move_to(ex - w * 1.05, ey - h * (0.1 + k))
                cr.line_to(ex + w * 1.05, ey - h * (0.1 - k))
            else:
                cut = ey - h * (0.05 if kind == 'half' else 0.15)
                cr.move_to(ex - w * 1.0, cut)
                cr.line_to(ex + w * 1.0, cut)
            cr.stroke()
        if kind == 'sparkle':
            star(cr, ex, ey, w * 0.6, 0.2, 1, hexc('ffd23a'))


def _lid(cr, x, y, r, kind, face, flag, look=(0.0, 0.0)):
    """Tapa la parte de arriba del ojo con la bandera (párpado)."""
    if kind not in ('half', 'angry', 'smug'):
        return
    ex0 = x + (face * 0.28 + look[0] * 0.08) * r
    ey = y - r * 0.08 + look[1] * r * 0.07
    sep = r * 0.3
    w, h = r * 0.19, r * 0.25
    for side in (-1, 1):
        ex = ex0 + side * sep
        cr.save()
        ellipse(cr, ex, ey, w * 1.1, h * 1.1)
        cr.clip()
        if kind == 'angry':
            k = side * 0.45
            poly(cr, [(ex - w * 1.3, ey - h * 1.3), (ex + w * 1.3, ey - h * 1.3),
                      (ex + w * 1.3, ey - h * (0.1 - k)), (ex - w * 1.3, ey - h * (0.1 + k))])
        else:
            cut = ey - h * (0.05 if kind == 'half' else 0.15)
            cr.rectangle(ex - w * 1.3, ey - h * 1.3, w * 2.6, cut - (ey - h * 1.3))
        cr.clip()
        flag(cr, x, y, r)
        cr.restore()
        cr.set_line_width(r * 0.045)
        setc(cr, INK)
        if kind == 'angry':
            k = side * 0.45
            cr.move_to(ex - w * 1.0, ey - h * (0.1 + k) + 0.0)
            cr.line_to(ex + w * 1.0, ey - h * (0.1 - k))
        else:
            cut = ey - h * (0.05 if kind == 'half' else 0.15)
            cr.move_to(ex - w * 0.98, cut)
            cr.line_to(ex + w * 0.98, cut)
        cr.stroke()


FEMALE = set()   # banderas de personajes mujer (delineado alado)


def cball(cr, x, y, r, flag, eyes='normal', look=(0.0, 0.0), face=0.0, alpha=1.0, sx=1.0, sy=1.0, rot=0.0, shadow=True):
    if r <= 1 or alpha <= 0:
        return
    cr.save()
    cr.push_group()
    if shadow:
        ellipse(cr, x + r * 0.08, y + r * 0.95 * sy, r * 0.85 * sx, r * 0.16)
        cr.set_source_rgba(0, 0, 0, 0.25)
        cr.fill()
    cr.translate(x, y + r * (1 - sy))
    cr.rotate(rot)
    cr.scale(sx, sy)
    cr.translate(-x, -y)
    cr.save()
    circle(cr, x, y, r)
    cr.clip()
    flag(cr, x, y, r)
    # sombreado
    g = cairo.RadialGradient(x - r * 0.35, y - r * 0.4, r * 0.1, x, y, r * 1.05)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.0)
    g.add_color_stop_rgba(0.7, 0, 0, 0.1, 0.05)
    g.add_color_stop_rgba(1, 0, 0, 0.15, 0.3)
    cr.set_source(g)
    cr.paint()
    cr.restore()
    eye_kind = eyes
    if eyes in ('half', 'angry', 'smug'):
        cb_eyes(cr, x, y, r, 'normal' if eyes != 'smug' else 'normal', look, face)
        _lid(cr, x, y, r, eyes, face, flag, look)
    else:
        cb_eyes(cr, x, y, r, eye_kind, look, face)
    if flag in FEMALE:
        from catye import cat_eye
        cat_eye(cr, x, y, r, eyes, look, face)
    # brillo
    ellipse(cr, x - r * 0.42, y - r * 0.5, r * 0.3, r * 0.16)
    cr.set_source_rgba(1, 1, 1, 0.45)
    cr.fill()
    circle(cr, x, y, r)
    cr.set_line_width(r * 0.06)
    setc(cr, INK)
    cr.stroke()
    cr.pop_group_to_source()
    cr.paint_with_alpha(alpha)
    cr.restore()


# ---------------------------------------------------------------- textos
SPEAKER_FLAGS = {}   # otros episodios agregan sus hablantes acá


def subtitle(cr, t, lines, y=None):
    """Subtítulo estilo Shorts con la bolita de quien habla."""
    for (t0, t1, sp, txt) in lines:
        if t0 - 0.05 <= t < t1 + 0.25:
            a = seg(t, t0 - 0.05, t0 + 0.1) * (1 - seg(t, t1 + 0.05, t1 + 0.25))
            pop = 0.85 + 0.15 * ease_out_back(seg(t, t0 - 0.05, t0 + 0.15))
            words = txt.split()
            size = 70
            cr.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            cr.set_font_size(size)
            rows, cur = [], ''
            for w_ in words:
                test = (cur + ' ' + w_).strip()
                if cr.text_extents(test).x_advance > 820 and cur:
                    rows.append(cur)
                    cur = w_
                else:
                    cur = test
            rows.append(cur)
            y0 = y or H * 0.70
            cr.save()
            cr.translate(W / 2, y0)
            cr.scale(pop, pop)
            cr.translate(-W / 2, -y0)
            fl = SPEAKER_FLAGS.get(sp) or (flag_arg if sp == 'ARGENTINA' else (flag_mmm if sp == 'MM MANDA' else flag_plain))
            cball(cr, W / 2, y0 - 95, 44, fl, 'normal', shadow=False, alpha=a)
            for k, row in enumerate(rows):
                text(cr, row, W / 2, y0 + k * size * 1.15, size, WHITE, outline=INK, alpha=a)
            cr.restore()
            return


def vignette(cr, amt=0.4):
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0.05, amt)
    cr.set_source(g)
    cr.paint()


def sparkles(cr, x, y, r, t, t0, dur=0.8, n=8):
    k = seg(t, t0, t0 + dur)
    if 0 < k < 1:
        for i in range(n):
            a = i * 2 * math.pi / n + k
            star(cr, x + math.cos(a) * r * (1 + k * 0.8), y + math.sin(a) * r * (1 + k * 0.8), r * 0.16 * (1 - k), a, 1 - k,
                 hexc('fff3a0'))


def qmark(cr, x, y, t, t0, t1, ch='?', size=110, color=None):
    if t0 <= t < t1:
        a = seg(t, t0, t0 + 0.12) * (1 - seg(t, t1 - 0.15, t1))
        s = size * (0.6 + 0.4 * ease_out_back(seg(t, t0, t0 + 0.25)))
        text(cr, ch, x, y, s, color or WHITE, outline=INK, alpha=a)


def zzz(cr, x, y, t, alpha=1.0):
    for i in range(3):
        k = (t * 0.5 + i / 3) % 1
        text(cr, 'z', x + k * 90 + i * 10, y - k * 160, 40 + 40 * k, WHITE, outline=INK, alpha=alpha * (1 - k) * min(1, k * 4))


# ====================================================================== ESCENAS
SCENES = []


def owned_until(n):
    return set([START] + ORDER[:n])


# --- 0. título
def s0_draw(cr, t):
    cam = Cam(MX, MY + 400, 0.5 + 0.05 * t, ANCHOR)
    draw_map(cr, cam, set())
    cr.set_source_rgba(0.02, 0.03, 0.08, 0.72)
    cr.paint()
    a = seg(t, 0.2, 0.6) * (1 - seg(t, 2.4, 2.8))
    k = ease_out_back(seg(t, 0.2, 0.7))
    cr.save()
    cr.translate(W / 2, H * 0.4)
    cr.scale(k, k)
    cr.translate(-W / 2, -H * 0.4)
    text(cr, 'COUNTRYBALLS', W / 2, H * 0.36, 120, WHITE, outline=INK, alpha=a)
    text(cr, 'MANDÍSTICO', W / 2, H * 0.36 + 150, 140, MMM_C, outline=INK, alpha=a)
    cr.restore()
    a2 = seg(t, 0.8, 1.2) * (1 - seg(t, 2.4, 2.8))
    text(cr, 'EP 1 · La República de MM Manda', W / 2, H * 0.36 + 270, 52, WHITE, outline=INK, alpha=a2)
    pk = ease_out_back(seg(t, 1.0, 1.5))
    cball(cr, W / 2 - 150, H * 0.65, 120 * pk, flag_mmm, 'happy', alpha=a2)
    cball(cr, W / 2 + 150, H * 0.65, 140 * pk, flag_arg, 'normal', look=(-1, 0), face=-0.4, alpha=a2)
    fade(cr, seg(t, 2.5, 2.8))


def s0_sound(au, t0):
    for i, n in enumerate((67, 71, 74, 79)):
        au.note(t0 + 0.2 + i * 0.12, n, 0.5, 'pluck', 0.18)
    au.boing(t0 + 1.0, 0.2, 200, 600)
    au.boing(t0 + 1.1, 0.2, 260, 700)
    au.bell(t0 + 0.7, 1318, 0.12, 1.2)


SCENES.append(Scene('titulo', 2.8, s0_draw, s0_sound))

# --- 1. nace un país
N_LINES = [
    (3.0, 5.0, 'MM MANDA', '¿Qué? ¡Soy un nuevo país!'),
    (5.2, 7.4, 'MM MANDA', 'Seré… ¡la República de MM Manda!'),
    (7.6, 9.0, 'MM MANDA', '¡Iré por una bandera!'),
]
R_M = 70.0
R_A = 85.0


def n_draw(cr, t):
    cam = cam_kf(t, [(0, (MX, MY, 2.0)), (1.6, (MX, MY - 40, 2.6)), (9.0, (MX, MY - 50, 2.8)), (11.4, (MX, MY - 50, 2.7))],
                 anchor_y=ANCHOR, shake_amt=(6 if 1.1 < t < 1.4 else 0))
    glow = seg(t, 0.4, 1.2) * (1 - seg(t, 1.2, 1.8)) + 0.5 * pulse(t, 0.8, 0.8)
    draw_map(cr, cam, set([START]) if t >= 1.2 else set(), glow=(START, glow), t=t)
    sx, sy = cam.to_screen(MX, MY - R_M)
    r = R_M * cam.z
    # aparece la bolita
    pk = ease_out_back(seg(t, 1.6, 2.1))
    eyes, look = 'closed', (0.0, 0.0)
    if t >= 2.2:
        eyes = 'normal'
        look = keyframes(t, [(2.2, (0.0, 0.0)), (2.4, (-1.0, 0.0)), (2.7, (1.0, 0.0)), (3.0, (0.0, 0.3))])
    if 3.0 <= t < 5.0:
        eyes, look = 'wide', (0.0, 0.0)
    if 5.0 <= t < 7.6:
        eyes = 'happy'
    if 7.6 <= t < 9.0:
        eyes, look = 'angry', (0.6, -0.6)
    flag = flag_plain
    dy = 0.0
    if 9.0 <= t < 9.35:
        dy = -lerp(0, 1600, ease(seg(t, 9.0, 9.35)))
    elif 9.35 <= t < 9.7:
        dy = -1600
    elif 9.7 <= t < 10.0:
        dy = -lerp(1600, 0, ease_out(seg(t, 9.7, 10.0)))
        flag = flag_mmm
    elif t >= 10.0:
        flag = flag_mmm
        eyes = 'sparkle' if t < 10.9 else 'happy'
    sq = 0.18 * pulse(t, 10.05, 0.35) + 0.12 * pulse(t, 2.05, 0.3)
    bob = 0.0
    for (t0, t1, _, _) in N_LINES:
        if t0 <= t < t1:
            bob = abs(math.sin((t - t0) * 9)) * 10
    if pk > 0:
        cball(cr, sx, sy + dy - bob, r * pk, flag, eyes, look, sx=1 + sq, sy=1 - sq)
    # estela al irse/volver
    if 9.0 <= t < 10.0 and abs(dy) < 1500:
        cr.set_line_width(10)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in (-1, 0, 1):
            cr.move_to(sx + i * r * 0.5, sy + dy - r * 1.1 * (1 if t < 9.35 else -1) * -1)
            cr.line_to(sx + i * r * 0.5, sy + dy + r * 2.2 * (1 if t < 9.35 else -1))
            cr.set_source_rgba(1, 1, 1, 0.6)
            cr.stroke()
    sparkles(cr, sx, sy, r, t, 10.0, 0.9, 10)
    sparkles(cr, sx, sy, r * 0.8, t, 1.6, 0.6, 8)
    qmark(cr, sx + r * 0.9, sy - r * 1.2, t, 2.4, 3.0)
    qmark(cr, sx + r * 1.0, sy - r * 1.2, t, 10.0, 11.0, '!', 120, hexc('ffd23a'))
    if t >= 10.2:
        a = seg(t, 10.2, 10.4) * (1 - seg(t, 11.1, 11.4))
        text(cr, '¡Bandera nueva!', W / 2, sy - r * 1.9, 56, hexc('ffd23a'), outline=INK, alpha=a)
    subtitle(cr, t, N_LINES)
    vignette(cr, 0.35)
    fade(cr, 1 - seg(t, 0, 0.4))


def n_sound(au, t0):
    au.note(t0, 55, 3.0, 'pad', 0.07)
    au.sparkle(t0 + 0.4, 1.0, 0.07, 3)
    au.bell(t0 + 1.2, 988, 0.15, 1.0)
    au.pop(t0 + 1.6, 0.35, 600)
    au.boing(t0 + 2.0, 0.12, 300, 500)
    au.blip(t0 + 2.4, 1200, 0.15)
    # música suave de fondo mientras habla
    prog = [(60, 64, 67), (65, 69, 72), (67, 71, 74), (60, 64, 67)]
    ev = []
    for bar in range(4):
        ch = prog[bar]
        for i in range(4):
            ev.append((bar * 4 + i, ch[i % 3] + 12, 0.5))
    au.seq(t0 + 3.0, 110, ev, 'musicbox', 0.05, until=t0 + 9.0)
    au.whoosh(t0 + 9.0, 0.4, 300, 3000, 0.35)
    au.whoosh(t0 + 9.7, 0.35, 3000, 300, 0.35)
    au.thud(t0 + 10.0, 0.4)
    au.sparkle(t0 + 10.0, 1.0, 0.08, 4)
    for i, n in enumerate((72, 76, 79, 84)):
        au.note(t0 + 10.05 + i * 0.1, n, 0.6, 'pluck', 0.14)


SCENES.append(Scene('nace', 11.4, n_draw, n_sound, N_LINES))

# --- 2. aparece Argentina
A_LINES = [(2.4, 4.6, 'ARGENTINA', '¿Qué? ¿Y este quién es?')]


def a_draw(cr, t):
    cam = cam_kf(t, [(0, (MX, MY - 50, 2.7)), (2.0, (MX, MY + 200, 0.75)), (5.0, (MX, MY + 220, 0.72))], anchor_y=0.3)
    draw_map(cr, cam, set([START]))
    sx, sy = cam.to_screen(MX, MY - R_M)
    cball(cr, sx, sy, R_M * cam.z, flag_mmm, 'happy' if t < 3.0 else 'normal', (0.5, 0.6))
    # Argentina en primer plano, asomando desde abajo
    k = ease_out_back(seg(t, 1.2, 2.2))
    ax, ay = W * 0.68, H + 260 - 620 * k
    eyes = 'half' if t >= 2.4 else 'normal'
    cball(cr, ax, ay, 340, flag_arg, eyes, (-0.9, -0.9), face=-0.5)
    qmark(cr, ax - 330, ay - 360, t, 2.5, 4.8, '?', 140)
    subtitle(cr, t, A_LINES, H * 0.5)
    vignette(cr, 0.35)


def a_sound(au, t0):
    au.whoosh(t0, 1.8, 2500, 400, 0.2)
    au.boing(t0 + 1.3, 0.2, 150, 350)
    au.blip(t0 + 2.5, 900, 0.18)
    au.note(t0 + 2.4, 48, 2.4, 'pad', 0.08)
    au.note(t0 + 2.4, 55, 2.4, 'pad', 0.05)


SCENES.append(Scene('argentina', 5.0, a_draw, a_sound, A_LINES))

# --- 3. la charla
C_LINES = [
    (1.4, 3.6, 'ARGENTINA', 'Che, pibe… ¿vos quién sos?'),
    (4.0, 6.8, 'MM MANDA', '¡Un nuevo país! ¡La República de MM Manda!'),
    (7.2, 9.4, 'ARGENTINA', 'Bueno… agarrá territorio.'),
]
AX_OFF = 190.0


def c_draw(cr, t):
    cam = cam_kf(t, [(0, (MX + 90, MY - 80, 1.9)), (4.0, (MX + 80, MY - 80, 2.1)), (7.0, (MX + 100, MY - 80, 2.0)),
                     (11.0, (MX + 60, MY - 80, 2.1))], anchor_y=ANCHOR)
    draw_map(cr, cam, set([START]))
    # Argentina llega rodando
    k = ease(seg(t, 0.0, 1.0))
    ax_w = lerp(MX + 900, MX + AX_OFF, k)
    if t >= 9.8:
        ax_w = lerp(MX + AX_OFF, MX + 1200, ease(seg(t, 9.8, 11.0)))
    roll = -(ax_w - (MX + AX_OFF)) / R_A
    axs, ays = cam.to_screen(ax_w, MY - R_A)
    mxs, mys = cam.to_screen(MX - 20, MY - R_M)
    # expresiones
    a_eyes, a_look, a_face = 'normal', (-1.0, 0.0), -0.4
    m_eyes, m_look, m_face = 'normal', (1.0, 0.0), 0.4
    if 1.4 <= t < 4.0:
        a_eyes = 'half'
        m_eyes, m_look = 'wide', (1.0, -0.2)
    if 4.0 <= t < 7.2:
        m_eyes = 'happy'
        a_eyes = 'half'
    if 7.2 <= t < 9.6:
        a_eyes, a_face = 'closed', -0.2
        m_eyes, m_look = 'normal', (1.0, -0.2)
    if 9.6 <= t:
        m_eyes = 'sparkle'
        a_eyes = 'happy'
    m_scale = 1.0 + 0.12 * seg(t, 4.0, 4.4) * (1 - seg(t, 6.8, 7.2))
    bob_m = abs(math.sin((t - 4.0) * 9)) * 10 if 4.0 <= t < 6.8 else 0
    bob_a = abs(math.sin(t * 8)) * 8 if (1.4 <= t < 3.6 or 7.2 <= t < 9.4) else 0
    tilt = 0.18 * math.sin(seg(t, 7.4, 8.4) * math.pi) if 7.2 <= t < 9.4 else 0  # encogerse de hombros
    cball(cr, mxs, mys - bob_m, R_M * cam.z * m_scale, flag_mmm, m_eyes, m_look, m_face)
    cball(cr, axs, ays - bob_a, R_A * cam.z, flag_arg, a_eyes, a_look, a_face,
          rot=(roll if t < 1.0 or t >= 9.8 else tilt))
    sparkles(cr, mxs, mys, R_M * cam.z, t, 4.2, 1.2, 10)
    qmark(cr, mxs - R_M * cam.z * 0.9, mys - R_M * cam.z * 1.3, t, 9.5, 10.8, '!', 120, hexc('ffd23a'))
    subtitle(cr, t, C_LINES)
    vignette(cr, 0.35)


def c_sound(au, t0):
    for i in range(5):
        au.thud(t0 + i * 0.2, 0.15)
    au.thud(t0 + 1.0, 0.3)
    au.note(t0 + 1.2, 50, 2.6, 'pad', 0.06)
    au.sparkle(t0 + 4.2, 1.2, 0.06, 6)
    for i, n in enumerate((67, 72, 76, 79)):
        au.note(t0 + 4.0 + i * 0.14, n, 0.6, 'pluck', 0.1)
    au.boing(t0 + 7.6, 0.12, 300, 200)
    au.bell(t0 + 9.6, 1318, 0.15, 1.0)
    for i in range(5):
        au.thud(t0 + 9.9 + i * 0.2, 0.12)


SCENES.append(Scene('charla', 11.0, c_draw, c_sound, C_LINES))

# --- 4. expansión
E_STEP = 0.4
E_T0 = 0.6


def e_draw(cr, t):
    n = int(clamp((t - E_T0) / E_STEP + 1, 0, len(ORDER))) if t >= E_T0 else 0
    cx = sum(SEEDS[i][0] for i in ORDER[:8]) / 8
    cy = sum(SEEDS[i][1] for i in ORDER[:8]) / 8
    cam = cam_kf(t, [(0, (MX, MY - 60, 2.0)), (2.5, (cx, cy, 1.25)), (10.6, (cx, cy + 40, 0.95))], anchor_y=0.42)
    flash = {}
    for k, i in enumerate(ORDER):
        ta = E_T0 + k * E_STEP
        if ta - 0.35 <= t < ta:
            flash[i] = seg(t, ta - 0.35, ta - 0.1)
    draw_map(cr, cam, owned_until(n), flash=flash)
    # +1 flotantes
    for k, i in enumerate(ORDER):
        ta = E_T0 + k * E_STEP
        if ta <= t < ta + 0.8:
            sx, sy = cam.to_screen(*SEEDS[i])
            kk = seg(t, ta, ta + 0.8)
            text(cr, '+1', sx, sy - kk * 90, 46, WHITE, outline=INK, alpha=1 - kk)
    sx, sy = cam.to_screen(MX, MY - R_M)
    hop = abs(math.sin(t * 7)) * 22
    cball(cr, sx, sy - hop, R_M * cam.z * 1.15, flag_mmm, 'happy' if (t * 2) % 2 < 1.5 else 'sparkle', face=0.0)
    # contador
    rrect(cr, W / 2 - 300, 110, 600, 110, 30)
    fill_stroke(cr, hexc('0f1b2e'), 6)
    text(cr, f'TERRITORIO: {n + 1}', W / 2, 190, 64, MMM_C)
    vignette(cr, 0.3)
    fade(cr, seg(t, 10.6, 11.0), (1, 1, 1))


def e_sound(au, t0):
    # música alegre a todo volumen
    prog = [(60, 64, 67), (57, 60, 64), (65, 69, 72), (67, 71, 74)]
    mel, bass = [], []
    for bar in range(8):
        ch = prog[bar % 4]
        for i in range(8):
            mel.append((bar * 4 + i * 0.5, ch[(i * 2) % 3] + 12, 0.4))
        bass.append((bar * 4, ch[0] - 24, 1.8))
        bass.append((bar * 4 + 2, ch[0] - 24, 1.8))
    au.seq(t0 + 0.2, 128, mel, 'pluck', 0.1, until=t0 + 10.8)
    au.seq(t0 + 0.2, 128, bass, 'bass', 0.14, until=t0 + 10.8)
    au.drums(t0 + 0.2, 128, 6, 'x.h.o.h.', 0.14, until=t0 + 10.8)
    for k in range(len(ORDER)):
        au.pop(t0 + E_T0 + k * E_STEP, 0.22, 500 + k * 30)
    au.bell(t0 + 10.6, 1568, 0.15, 1.2)


SCENES.append(Scene('expansion', 11.0, e_draw, e_sound))


# --- 5. final
def f_draw(cr, t):
    cam = cam_kf(t, [(0, (P(-63.5, -38)[0], P(-63.5, -38)[1], 0.40)), (7.0, (P(-63.5, -38)[0], P(-63.5, -38)[1], 0.42))],
                 anchor_y=0.5)
    draw_map(cr, cam, owned_until(len(ORDER)))
    sx, sy = cam.to_screen(MX, MY)
    cball(cr, sx, sy - 40, 95, flag_mmm, 'smug', (0.0, 0.3), 0.0)
    asx, asy = cam.to_screen(*P(-64.5, -40.5))
    cball(cr, asx, asy, 115, flag_arg, 'closed', face=0.2)
    zzz(cr, asx + 80, asy - 110, t)
    a = seg(t, 2.8, 3.4)
    rrect(cr, 90, H * 0.80, W - 180, 230, 40)
    cr.set_source_rgba(0.05, 0.08, 0.15, 0.75 * a)
    cr.fill()
    text(cr, 'CONTINUARÁ…', W / 2, H * 0.80 + 105, 84, WHITE, outline=INK, alpha=a)
    text(cr, 'Countryballs Mandístico · EP 1', W / 2, H * 0.80 + 180, 42, MMM_C, alpha=a)
    fade(cr, 1 - seg(t, 0, 0.4), (1, 1, 1))
    fade(cr, seg(t, 6.4, 7.0))


def f_sound(au, t0):
    for i in range(3):
        au.whoosh(t0 + 0.6 + i * 1.6, 1.0, 180, 120, 0.08)   # ronquidos
    for i, n in enumerate((72, 71, 67, 64, 60)):
        au.note(t0 + 2.8 + i * 0.3, n, 0.8, 'musicbox', 0.1)
    au.note(t0 + 2.8, 48, 3.4, 'pad', 0.08)


SCENES.append(Scene('final', 7.0, f_draw, f_sound))


# ====================================================================== ficha de diseño
def ficha(out):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1920, 1080)
    cr = cairo.Context(surf)
    setc(cr, hexc('e9eef5'))
    cr.paint()
    text(cr, 'Countryballs Mandístico · personajes', 960, 90, 60, INK)
    text(cr, 'República de MM Manda', 520, 200, 48, INK)
    text(cr, 'Argentina', 1440, 200, 48, INK)
    cball(cr, 520, 470, 200, flag_mmm, 'normal', (0.3, 0))
    cball(cr, 1440, 470, 220, flag_arg, 'normal', (-0.3, 0), -0.2)
    kinds = ['normal', 'wide', 'happy', 'sparkle', 'half', 'angry', 'closed', 'smug']
    for i, k in enumerate(kinds):
        x = 140 + i * 235
        cball(cr, x, 860, 85, flag_mmm if i % 2 == 0 else flag_arg, k)
        text(cr, k, x, 1000, 30, INK, weight='normal')
    cball(cr, 900, 470, 90, flag_plain, 'wide')
    text(cr, 'recién nacido', 900, 620, 30, INK, weight='normal')
    surf.write_to_png(out)


# ====================================================================== main
def main():
    args = sys.argv[1:]
    if args and args[0] == 'preview':
        times = [float(v) for v in args[1].split(',')]
        for p in preview(SCENES, times, args[2]):
            print(p)
        return
    if args and args[0] == 'ficha':
        out = args[1] if len(args) > 1 else os.path.join(ROOT, '..', 'diseno', 'personajes.png')
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        ficha(out)
        print(out)
        return
    if args and args[0] == 'render':
        out = args[1] if len(args) > 1 else os.path.join(ROOT, '..', 'video', 'MANDISTICO_EP1.mp4')
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        total, starts = render_episode(SCENES, out)
        print(f'listo: {out} ({total:.1f}s)')
        return
    acc = 0
    for sc in SCENES:
        print(f'{sc.name:12s} {acc:6.1f} -> {acc + sc.dur:6.1f}')
        acc += sc.dur


if __name__ == '__main__':
    main()
