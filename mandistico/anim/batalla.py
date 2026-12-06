"""Utilidades de pelea por territorio para «El Nuevo Mundo» (rounds del torneo)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mundo as M
from mundo import W, H, cball, FLAGS, OWNER, SEEDS, ADJ, CELLS, text
from cab import hexc, setc, rrect, fill_stroke, INK, WHITE
from minipiloto import seg, ease, ease_out_back, lerp, clamp


def conquest_order(attacker_cells, target_cells, start=None):
    """Orden en que el atacante va tomando las celdas objetivo (BFS desde la frontera).
    Si no hay frontera (islas), ordena por distancia."""
    att = set(attacker_cells)
    tgt = set(target_cells)
    if start:
        frontier = list(start)
    else:
        frontier = [i for i in tgt if any(j in att for j in ADJ[i])]
    order, seen = [], set()
    while frontier:
        nxt = []
        for i in frontier:
            if i in seen or i not in tgt:
                continue
            seen.add(i)
            order.append(i)
            nxt += [j for j in ADJ[i] if j in tgt and j not in seen]
        frontier = nxt
    rest = [i for i in tgt if i not in seen]
    if rest:
        cx = sum(SEEDS[i][0] for i in att) / len(att)
        cy = sum(SEEDS[i][1] for i in att) / len(att)
        rest.sort(key=lambda i: math.hypot(SEEDS[i][0] - cx, SEEDS[i][1] - cy))
        order += rest
    return order


class Timeline:
    """Cambios de dueño en el tiempo: (t, celda, nuevo_dueño)."""

    def __init__(self, base=None):
        self.base = dict(base or OWNER)
        self.events = []

    def take(self, t0, step, cells, who):
        for k, i in enumerate(cells):
            self.events.append((t0 + k * step, i, who))
        return t0 + len(cells) * step

    def owner(self, t):
        o = dict(self.base)
        for (te, i, who) in sorted(self.events):
            if te <= t:
                o[i] = who
        return o

    def flash(self, t, win=0.35):
        f = {}
        for (te, i, who) in self.events:
            if te - win <= t < te:
                f[i] = seg(t, te - win, te - 0.05)
        return f

    def popups(self, cr, cam, t, dur=0.7):
        for (te, i, who) in self.events:
            if te <= t < te + dur:
                k = seg(t, te, te + dur)
                x, y = cam.to_screen(*SEEDS[i])
                text(cr, '+1', x, y - k * 60, 34, WHITE, outline=INK, alpha=1 - k)

    def center(self, t, name):
        o = self.owner(t)
        cs = [i for i, n in o.items() if n == name]
        if not cs:
            return None
        return (sum(SEEDS[i][0] for i in cs) / len(cs), sum(SEEDS[i][1] for i in cs) / len(cs))


def round_card(cr, t, num, a, b, dur=4.0):
    """Cartel negro «ROUND N!!» con los nombres apareciendo."""
    cr.set_source_rgb(0.02, 0.02, 0.04)
    cr.paint()
    k = ease_out_back(seg(t, 0.2, 0.6))
    cr.save()
    cr.translate(W / 2, H * 0.42)
    cr.scale(k, k)
    text(cr, num, 0, 0, 140, WHITE, outline=INK)
    cr.restore()
    for (name, x, t0, face) in ((a, W * 0.27, 1.0, 0.4), (b, W * 0.73, 1.6, -0.4)):
        kk = ease_out_back(seg(t, t0, t0 + 0.4))
        if kk > 0:
            cball(cr, x, H * 0.68, 110 * kk, FLAGS[name], 'angry', (face * 2, 0), face, shadow=False)
            text(cr, {'EE. UU.': 'EE. UU.', 'MM MANDA': 'MM Manda'}.get(name, name.title()), x, H * 0.68 + 170, 56, WHITE, outline=INK,
                 alpha=seg(t, t0, t0 + 0.3))
    if t > 2.2:
        text(cr, 'VS', W / 2, H * 0.68, 90, hexc('ffd23a'), outline=INK, alpha=seg(t, 2.2, 2.4))


def winner_banner(cr, t, t0, name, color=None):
    if t < t0:
        return
    a = seg(t, t0, t0 + 0.3)
    k = ease_out_back(seg(t, t0, t0 + 0.5))
    cr.save()
    cr.translate(W / 2, 130)
    cr.scale(k, k)
    rrect(cr, -520, -70, 1040, 140, 36)
    setc(cr, color or hexc('1d2433'))
    cr.fill()
    nm = {'ARGENTINA': 'ARGENTINA', 'GUATEMALA': 'GUATEMALA'}.get(name, name)
    text(cr, f'¡GANA {nm}!', 50, 0, 70, hexc('ffd23a'), outline=INK, alpha=a)
    cball(cr, -445, 0, 50, FLAGS[name], 'happy', shadow=False, alpha=a)
    cr.restore()
