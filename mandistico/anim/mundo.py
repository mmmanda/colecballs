"""El Nuevo Mundo: mapa remoldeado, banderas y utilidades para la película (horizontal 1920x1080).

Cada país conserva su tamaño relativo (Rusia el más grande, Andorra chiquita), pero con otra forma.
"""
import math, os, sys, random
import numpy as np
import cairo
from scipy.spatial import Voronoi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ep1
import engine
from cab import hexc, setc, circle, ellipse, rrect, fill_stroke, poly, text, star, INK, WHITE, darken, lighten
from minipiloto import clamp, seg, ease, ease_out, ease_out_back, lerp, pulse

W, H = 1920, 1080
engine.W, engine.H = W, H
ep1.W, ep1.H = W, H
cball = ep1.cball

OCEAN = hexc('2a9df4')

# ---------------------------------------------------------------- países
# nombre: (color, tamaño en celdas, semilla (x, y))
PAISES = {
    'RUSIA':      (hexc('e0604f'), 190, (-100, -780)),
    'CANADÁ':     (hexc('8c3a2b'), 125, (-1350, -560)),
    'EE. UU.':    (hexc('e0b22a'), 118, (-1350, -40)),
    'CHINA':      (hexc('c9302c'), 115, (750, -420)),
    'BRASIL':     (hexc('1f8a3a'), 105, (-80, 330)),
    'AUSTRALIA':  (hexc('c9b07a'), 95, (1050, 620)),
    'ARGENTINA':  (hexc('5fd0f5'), 60, (-950, 620)),
    'MÉXICO':     (hexc('2fae3c'), 45, (1350, -20)),
    'COLOMBIA':   (hexc('7a1420'), 26, (-620, -120)),
    'ALEMANIA':   (hexc('22408c'), 18, (-430, -330)),
    'INGLATERRA': (hexc('b5a6e8'), 30, (-1560, 1000)),
    'URUGUAY':    (hexc('3f7fe0'), 10, (300, 760)),
    'GUATEMALA':  (hexc('7b2f9e'), 10, (430, 860)),
    'MM MANDA':   (hexc('00f0c0'), 3, (1720, 120)),
    'ANDORRA':    (hexc('f2a7c3'), 1, (320, -120)),
}


def _blob(cx, cy, r, seed):
    rr = random.Random(seed)
    ph = [rr.uniform(0, 6.28) for _ in range(3)]
    pts = []
    for k in range(64):
        a = k / 64 * 2 * math.pi
        d = r * (1 + 0.10 * math.sin(3 * a + ph[0]) + 0.06 * math.sin(7 * a + ph[1]) + 0.03 * math.sin(13 * a + ph[2]))
        pts.append((cx + math.cos(a) * d, cy + math.sin(a) * d * 0.9))
    return pts


BLOBS = [_blob(*b, seed=i) for i, b in enumerate((
    (-1150, -300, 780), (0, -520, 820), (900, -150, 760), (-300, 380, 720), (850, 560, 560),
    (-850, 560, 520), (1550, 120, 360), (-1250, 150, 520), (300, 650, 520)))]
ISLES = [_blob(*b, seed=50 + i) for i, b in enumerate(((-1560, 1000, 150), (-1300, 1080, 95), (-1700, 860, 80)))]
LAND = BLOBS + ISLES


def _inside(pt, pg):
    x, y = pt
    c = False
    n = len(pg)
    for i in range(n):
        x1, y1 = pg[i]
        x2, y2 = pg[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def _land(x, y):
    return 1.0 if any(_inside((x, y), pg) for pg in LAND) else -1.0


def land_clip(cr):
    for pg in LAND:
        cr.move_to(*pg[0])
        for p in pg[1:]:
            cr.line_to(*p)
        cr.close_path()
    cr.set_fill_rule(cairo.FILL_RULE_WINDING)


def _build():
    rr = random.Random(42)
    seeds = []
    while len(seeds) < 1300:
        p = (rr.uniform(-2000, 2000), rr.uniform(-1300, 1300))
        if _land(*p) > 0:
            seeds.append(p)
    # el mar alrededor también tiene semillas, para que las celdas de la costa no sean gigantes
    sea = []
    for i in range(-22, 23):
        for j in range(-15, 16):
            p = (i * 100.0, j * 100.0)
            if _land(*p) < 0:
                sea.append(p)
    pts = np.array(seeds + sea + [(-9000, -9000), (9000, -9000), (-9000, 9000), (9000, 9000)])
    vor = Voronoi(pts)
    cells = []
    for i in range(len(seeds)):
        reg = vor.regions[vor.point_region[i]]
        cells.append(None if (-1 in reg or not reg) else [tuple(vor.vertices[v]) for v in reg])
    adj = {i: set() for i in range(len(seeds))}
    for a, b in vor.ridge_points:
        if a < len(seeds) and b < len(seeds):
            adj[a].add(b)
            adj[b].add(a)
    return seeds, cells, adj


SEEDS, CELLS, ADJ = _build()
VALID = [i for i in range(len(SEEDS)) if CELLS[i]]
ISLE = {i for i in VALID if any(_inside(SEEDS[i], pg) for pg in ISLES)}


def _assign():
    owner = {}
    names = list(PAISES)
    frontier = {}
    for n in names:
        sx, sy = PAISES[n][2]
        s = min((i for i in VALID if i not in owner), key=lambda i: (SEEDS[i][0] - sx) ** 2 + (SEEDS[i][1] - sy) ** 2)
        owner[s] = n
        frontier[n] = [s]
    count = {n: 1 for n in names}
    grew = True
    while grew:
        grew = False
        for n in names:
            if count[n] >= PAISES[n][1]:
                continue
            sx, sy = PAISES[n][2]
            cand = set()
            for c in frontier[n]:
                for j in ADJ[c]:
                    if CELLS[j] and j not in owner and ((j in ISLE) == (n == 'INGLATERRA')):
                        cand.add(j)
            if not cand:
                continue
            j = min(cand, key=lambda i: (SEEDS[i][0] - sx) ** 2 + (SEEDS[i][1] - sy) ** 2)
            owner[j] = n
            frontier[n].append(j)
            count[n] += 1
            grew = True
    for i in ISLE:      # todas las islas son de Inglaterra
        owner[i] = 'INGLATERRA'
    # el resto: países de relleno (grises suaves) sin nombre
    rr = random.Random(5)
    fillers = [hexc(c) for c in ('9c8f7a', 'b7c29a', '8fa6a0', 'c7a189', 'c4b48a', '9fb37e', 'd1b9a0')]
    k = 0
    for i in VALID:
        if i in owner:
            continue
        name = f'_r{k}'
        k += 1
        col = fillers[k % len(fillers)]
        stack = [i]
        size = rr.randint(14, 40)
        got = 0
        while stack and got < size:
            c = stack.pop(0)
            if c in owner:
                continue
            owner[c] = name
            got += 1
            for j in ADJ[c]:
                if CELLS[j] and j not in owner and j not in ISLE:
                    stack.append(j)
        PAISES[name] = (col, got, SEEDS[i])
    return owner


OWNER = _assign()


def cells_of(name, owner=None):
    owner = owner or OWNER
    return [i for i, n in owner.items() if n == name]


def center_of(name, owner=None):
    cs = cells_of(name, owner)
    return (sum(SEEDS[i][0] for i in cs) / len(cs), sum(SEEDS[i][1] for i in cs) / len(cs))


def draw_world(cr, cam, owner=None, appear=None, t=0.0, flash=None, colors=None, glitch=0.0):
    """appear: función celda -> 0..1 (para que el mapa se vaya armando)."""
    owner = owner or OWNER
    setc(cr, OCEAN)
    cr.paint()
    cr.save()
    cam.apply(cr)
    lw = 2.0 / cam.z
    rr = random.Random(int(t * 12))
    if appear is None:
        land_clip(cr)
        cr.set_line_width(lw * 5)
        cr.set_source_rgba(1, 1, 1, 0.95)
        cr.stroke()
    cr.save()
    land_clip(cr)
    cr.clip()
    for i, n in owner.items():
        a = 1.0 if appear is None else appear(i)
        if a <= 0:
            continue
        col = (colors or {}).get(n, PAISES[n][0])
        cr.save()
        if a < 1:
            cx, cy = SEEDS[i]
            s = ease_out_back(a)
            cr.translate(cx, cy)
            cr.scale(s, s)
            cr.translate(-cx, -cy)
        if glitch and rr.random() < glitch * 0.3:
            cr.translate(rr.uniform(-40, 40) * glitch, 0)
            col = (rr.random(), rr.random(), rr.random())
        poly(cr, CELLS[i])
        setc(cr, col)
        cr.fill_preserve()
        cr.set_line_width(lw)
        cr.set_source_rgba(1, 1, 1, 0.5)
        cr.stroke()
        cr.restore()
    # contorno de fronteras entre países distintos
    cr.set_line_width(lw * 2.2)
    cr.set_source_rgba(1, 1, 1, 0.9)
    for i, n in owner.items():
        if appear is not None and appear(i) < 1:
            continue
        for j in ADJ[i]:
            if j > i and j in owner and owner[j] != n:
                # arista compartida: vértices comunes
                common = [p for p in CELLS[i] if any(abs(p[0] - q[0]) < 1e-6 and abs(p[1] - q[1]) < 1e-6 for q in CELLS[j])]
                if len(common) >= 2:
                    cr.move_to(*common[0])
                    cr.line_to(*common[1])
    cr.stroke()
    if flash:
        for i, a in flash.items():
            if a > 0:
                poly(cr, CELLS[i])
                cr.set_line_width(lw * 3)
                cr.set_source_rgba(0.9, 0.15, 0.2, a)
                cr.stroke()
    cr.restore()
    cr.restore()


# ---------------------------------------------------------------- banderas
def _bands(cr, x, y, r, cols, vertical=False):
    n = len(cols)
    for k, c in enumerate(cols):
        if vertical:
            cr.rectangle(x - r + k * 2 * r / n, y - r, 2 * r / n + 1, 2 * r)
        else:
            cr.rectangle(x - r, y - r + k * 2 * r / n, 2 * r, 2 * r / n + 1)
        setc(cr, hexc(c))
        cr.fill()


def flag_mmm2(cr, x, y, r):
    """La bandera nueva de MM Manda: fondo azul, círculo verde agua y una corona celeste claro."""
    cr.rectangle(x - r, y - r, 2 * r, 2 * r)
    setc(cr, hexc('0066ff'))
    cr.fill()
    circle(cr, x, y, r * 0.66)
    setc(cr, hexc('00ffc8'))
    cr.fill()
    s_ = 0.62
    P_ = lambda px, py: (x + px * r * s_, y + py * r * s_)
    cr.move_to(*P_(-0.62, 0.55))
    cr.curve_to(*P_(-0.66, 0.1), *P_(-0.62, -0.42), *P_(-0.47, -0.42))
    cr.curve_to(*P_(-0.36, -0.42), *P_(-0.33, -0.25), *P_(-0.3, -0.1))
    cr.curve_to(*P_(-0.25, -0.5), *P_(-0.17, -0.58), *P_(-0.06, -0.58))
    cr.curve_to(*P_(0.05, -0.58), *P_(0.1, -0.4), *P_(0.13, -0.25))
    cr.curve_to(*P_(0.2, -0.6), *P_(0.3, -0.72), *P_(0.42, -0.72))
    cr.curve_to(*P_(0.58, -0.72), *P_(0.6, -0.4), *P_(0.6, -0.1))
    cr.curve_to(*P_(0.6, 0.2), *P_(0.64, 0.45), *P_(0.66, 0.62))
    cr.curve_to(*P_(0.3, 0.56), *P_(-0.2, 0.54), *P_(-0.7, 0.6))
    cr.curve_to(*P_(-0.75, 0.56), *P_(-0.7, 0.5), *P_(-0.62, 0.55))
    cr.close_path()
    setc(cr, hexc('9afcff'))
    cr.fill()


def flag_mexico(cr, x, y, r):
    _bands(cr, x, y, r, ('006847', 'ffffff', 'ce1126'), True)
    circle(cr, x, y, r * 0.2)
    fill_stroke(cr, hexc('8a5a2b'), r * 0.03)


def flag_uk(cr, x, y, r):
    cr.rectangle(x - r, y - r, 2 * r, 2 * r)
    setc(cr, hexc('012169'))
    cr.fill()
    for w_, c in ((0.4, 'ffffff'), (0.16, 'c8102e')):
        cr.set_line_width(r * w_)
        setc(cr, hexc(c))
        cr.move_to(x - r, y - r)
        cr.line_to(x + r, y + r)
        cr.move_to(x + r, y - r)
        cr.line_to(x - r, y + r)
        cr.stroke()
    for w_, c in ((0.5, 'ffffff'), (0.3, 'c8102e')):
        cr.set_line_width(r * w_)
        setc(cr, hexc(c))
        cr.move_to(x - r, y)
        cr.line_to(x + r, y)
        cr.move_to(x, y - r)
        cr.line_to(x, y + r)
        cr.stroke()


def flag_uruguay(cr, x, y, r):
    for k in range(9):
        cr.rectangle(x - r, y - r + k * 2 * r / 9, 2 * r, 2 * r / 9 + 1)
        setc(cr, hexc('0038a8') if k % 2 else WHITE)
        cr.fill()
    cr.rectangle(x - r, y - r, r, r * 1.0)
    setc(cr, WHITE)
    cr.fill()
    circle(cr, x - r * 0.5, y - r * 0.5, r * 0.22)
    fill_stroke(cr, hexc('fcd116'), r * 0.03, ink=hexc('7b5c00'))


def flag_guatemala(cr, x, y, r):
    _bands(cr, x, y, r, ('4997d0', 'ffffff', '4997d0'), True)
    circle(cr, x, y, r * 0.2)
    fill_stroke(cr, hexc('6ab04c'), r * 0.03)


def flag_colombia(cr, x, y, r):
    cr.rectangle(x - r, y - r, 2 * r, r)
    setc(cr, hexc('fcd116'))
    cr.fill()
    cr.rectangle(x - r, y, 2 * r, r / 2)
    setc(cr, hexc('003893'))
    cr.fill()
    cr.rectangle(x - r, y + r / 2, 2 * r, r / 2)
    setc(cr, hexc('ce1126'))
    cr.fill()


def flag_germany(cr, x, y, r):
    _bands(cr, x, y, r, ('111111', 'dd0000', 'ffce00'))


def flag_canada(cr, x, y, r):
    _bands(cr, x, y, r, ('d52b1e', 'ffffff', 'ffffff', 'd52b1e'), True)
    s = r * 0.32
    pts = [(0, -1), (0.25, -0.5), (0.6, -0.65), (0.45, 0), (0.75, 0.1), (0.15, 0.55), (0.1, 1), (-0.1, 1),
           (-0.15, 0.55), (-0.75, 0.1), (-0.45, 0), (-0.6, -0.65), (-0.25, -0.5)]
    poly(cr, [(x + px * s, y + py * s) for px, py in pts])
    setc(cr, hexc('d52b1e'))
    cr.fill()


def flag_usa(cr, x, y, r):
    for k in range(13):
        cr.rectangle(x - r, y - r + k * 2 * r / 13, 2 * r, 2 * r / 13 + 1)
        setc(cr, hexc('b22234') if k % 2 == 0 else WHITE)
        cr.fill()
    cr.rectangle(x - r, y - r, r * 0.95, r * 1.08)
    setc(cr, hexc('3c3b6e'))
    cr.fill()
    for i in range(4):
        for j in range(3):
            circle(cr, x - r * 0.85 + i * r * 0.24, y - r * 0.8 + j * r * 0.3, r * 0.05)
            setc(cr, WHITE)
            cr.fill()


def flag_russia(cr, x, y, r):
    _bands(cr, x, y, r, ('ffffff', '0039a6', 'd52b1e'))


def flag_andorra(cr, x, y, r):
    _bands(cr, x, y, r, ('10069f', 'fedf00', 'd0103a'), True)


def flag_china(cr, x, y, r):
    cr.rectangle(x - r, y - r, 2 * r, 2 * r)
    setc(cr, hexc('de2910'))
    cr.fill()
    star(cr, x - r * 0.45, y - r * 0.45, r * 0.28, 0.0, color=hexc('ffde00'))


def flag_brasil(cr, x, y, r):
    cr.rectangle(x - r, y - r, 2 * r, 2 * r)
    setc(cr, hexc('009c3b'))
    cr.fill()
    poly(cr, [(x, y - r * 0.7), (x + r * 0.9, y), (x, y + r * 0.7), (x - r * 0.9, y)])
    setc(cr, hexc('ffdf00'))
    cr.fill()
    circle(cr, x, y, r * 0.35)
    setc(cr, hexc('002776'))
    cr.fill()


def flag_australia(cr, x, y, r):
    cr.rectangle(x - r, y - r, 2 * r, 2 * r)
    setc(cr, hexc('012169'))
    cr.fill()
    for (sx, sy, s) in ((0.4, -0.4, 0.14), (0.6, 0.1, 0.12), (0.3, 0.5, 0.12), (-0.4, 0.45, 0.2)):
        star(cr, x + sx * r, y + sy * r, r * s, 0.0, color=WHITE)


def flag_tierra(cr, x, y, r):
    cr.rectangle(x - r, y - r, 2 * r, 2 * r)
    setc(cr, hexc('2f7fe0'))
    cr.fill()
    rr = random.Random(7)
    for (bx, by, br) in ((-0.5, -0.4, 0.38), (-0.25, 0.35, 0.3), (0.45, -0.2, 0.42), (0.55, 0.45, 0.22), (0.0, -0.75, 0.2)):
        cr.save()
        cr.translate(x + bx * r, y + by * r)
        cr.scale(br * r, br * r * 0.8)
        cr.move_to(1, 0)
        for k in range(1, 13):
            a = k / 12 * 2 * math.pi
            d = 1 + rr.uniform(-0.25, 0.25)
            cr.line_to(math.cos(a) * d, math.sin(a) * d)
        cr.close_path()
        cr.restore()
        setc(cr, hexc('3fae4a'))
        cr.fill()


FLAGS = {
    'MM MANDA': flag_mmm2, 'ARGENTINA': ep1.flag_arg, 'MÉXICO': flag_mexico, 'INGLATERRA': flag_uk,
    'URUGUAY': flag_uruguay, 'GUATEMALA': flag_guatemala, 'COLOMBIA': flag_colombia, 'ALEMANIA': flag_germany,
    'CANADÁ': flag_canada, 'EE. UU.': flag_usa, 'RUSIA': flag_russia, 'ANDORRA': flag_andorra, 'CHINA': flag_china,
    'BRASIL': flag_brasil, 'AUSTRALIA': flag_australia, 'TIERRA': flag_tierra,
}


def top_hat(cr, x, y, r, rot=0.0, alpha=1.0):
    """Galera. (x, y) = centro del ala; r = radio de la bola que la lleva."""
    cr.save()
    cr.translate(x, y)
    cr.rotate(rot)
    rrect(cr, -r * 0.42, -r * 0.75, r * 0.84, r * 0.75, r * 0.06)
    fill_stroke(cr, hexc('1c1c22'), r * 0.04)
    cr.rectangle(-r * 0.42, -r * 0.22, r * 0.84, r * 0.12)
    setc(cr, hexc('c0303a'))
    cr.fill()
    ellipse(cr, 0, 0, r * 0.66, r * 0.1)
    fill_stroke(cr, hexc('1c1c22'), r * 0.04)
    cr.restore()


def tierra(cr, x, y, r, eyes='normal', look=(0, 0), hat=True, hat_rot=0.0, alpha=1.0, rot=0.0, sx=1, sy=1, face=0.0):
    cball(cr, x, y, r, flag_tierra, eyes, look, face, alpha=alpha, rot=rot, sx=sx, sy=sy)
    if hat:
        top_hat(cr, x + r * 0.15, y - r * 0.82, r, -0.15 + hat_rot, alpha)


def paper_hat(cr, x, y, r):
    poly(cr, [(x - r * 0.45, y), (x + r * 0.45, y), (x, y - r * 0.7)])
    fill_stroke(cr, hexc('f4f1e6'), r * 0.04)


# ---------------------------------------------------------------- subtítulos (horizontal)
def subtitle(cr, t, lines, y=None):
    for ln in lines:
        t0, t1, sp, txt = ln[:4]
        if t0 - 0.05 <= t < t1 + 0.25:
            a = seg(t, t0 - 0.05, t0 + 0.1) * (1 - seg(t, t1 + 0.05, t1 + 0.25))
            pop = 0.9 + 0.1 * ease_out_back(seg(t, t0 - 0.05, t0 + 0.15))
            size = 46
            cr.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            cr.set_font_size(size)
            rows, cur = [], ''
            for w_ in txt.split():
                test = (cur + ' ' + w_).strip()
                if cr.text_extents(test).x_advance > 1300 and cur:
                    rows.append(cur)
                    cur = w_
                else:
                    cur = test
            rows.append(cur)
            y0 = y or (H - 60 - (len(rows) - 1) * size * 1.15)
            cr.save()
            cr.translate(W / 2, y0)
            cr.scale(pop, pop)
            cr.translate(-W / 2, -y0)
            fl = FLAGS.get(sp)
            wmax = max(cr.text_extents(r_).x_advance for r_ in rows)
            bw = wmax + (110 if fl else 60)
            rrect(cr, W / 2 - bw / 2 - (30 if fl else 0) + (20 if fl else 0), y0 - size * 0.85,
                  bw + (20 if fl else 0), size * 1.15 * len(rows) + size * 0.5, 26)
            cr.set_source_rgba(0.02, 0.03, 0.08, 0.6 * a)
            cr.fill()
            if fl:
                cball(cr, W / 2 - wmax / 2 - 50, y0 - 4, 30, fl, 'normal', shadow=False, alpha=a)
            for k, row in enumerate(rows):
                text(cr, row, W / 2 + (20 if fl else 0), y0 + k * size * 1.15, size, WHITE, outline=INK, alpha=a)
            cr.restore()
            return


def space_bg(cr, t, seed=3):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.03, 0.03, 0.1)
    g.add_color_stop_rgb(1, 0.08, 0.04, 0.16)
    cr.set_source(g)
    cr.paint()
    rr = random.Random(seed)
    for i in range(220):
        x, y = rr.uniform(0, W), rr.uniform(0, H)
        a = 0.4 + 0.5 * abs(math.sin(t * rr.uniform(0.5, 2) + i))
        circle(cr, x, y, rr.uniform(0.8, 2.6))
        cr.set_source_rgba(1, 1, 1, a)
        cr.fill()


def speech_word(cr, x, y, s, t, t0, t1, size=60, color=WHITE):
    a = seg(t, t0, t0 + 0.12) * (1 - seg(t, t1 - 0.15, t1))
    if a <= 0:
        return
    k = ease_out_back(seg(t, t0, t0 + 0.25))
    cr.save()
    cr.translate(x, y)
    cr.scale(k, k)
    text(cr, s, 0, 0, size, color, outline=INK, alpha=a)
    cr.restore()
