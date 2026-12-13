"""CABEZAS - librería de dibujo vectorial de personajes (pycairo).

Todas las funciones dibujan en un contexto cairo `cr` centradas en (x, y).
`r` es el radio de la cabeza en píxeles. Las expresiones se eligen con strings.
"""
import math
import cairo

# ---------------------------------------------------------------- paleta
def hexc(h, a=1.0):
    h = h.lstrip('#')
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

INK = hexc('1d1b26')          # contorno
WHITE = hexc('fbfaf6')
WHITE_SH = hexc('d9dbe6')
MOUTH = hexc('e0262f')        # rojo boca
MOUTH_IN = hexc('6e0f1a')     # interior boca
TONGUE = hexc('ff6b7a')
SKIN = hexc('f4c9a0')
SKIN_SH = hexc('d99e74')
RED = hexc('e8202b')
RED_SH = hexc('9c0f1d')
SALMON = hexc('f29a8c')
SALMON_SH = hexc('c46e6a')
GREY = hexc('9aa0ab')
BLUE = hexc('2f6fe0')
BLUE_SH = hexc('1f4aa8')
BROWN = hexc('7a4a24')
BROWN_SH = hexc('583317')
BLACK = hexc('23222b')
BLACK_SH = hexc('121118')
HAIR = hexc('1f1c24')
EYE_BROWN = hexc('7b4a22')
GEM_G = hexc('2fe05a')
GEM_G_SH = hexc('0e8f39')
GEM_R = hexc('ff2338')
GEM_R_SH = hexc('9b0016')
GOLD = hexc('ffd23a')


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(4))


def lighten(c, t):
    return mix(c, (1, 1, 1, c[3]), t)


def darken(c, t):
    return mix(c, (0, 0, 0, c[3]), t)


def setc(cr, c, alpha=1.0):
    cr.set_source_rgba(c[0], c[1], c[2], c[3] * alpha)


# ---------------------------------------------------------------- primitivas
def circle(cr, x, y, r):
    cr.new_sub_path()
    cr.arc(x, y, r, 0, 2 * math.pi)


def ellipse(cr, x, y, rx, ry):
    cr.save()
    cr.translate(x, y)
    cr.scale(max(rx, 0.01), max(ry, 0.01))
    cr.new_sub_path()
    cr.arc(0, 0, 1, 0, 2 * math.pi)
    cr.restore()


def rrect(cr, x, y, w, h, rad):
    rad = min(rad, w / 2, h / 2)
    cr.new_sub_path()
    cr.arc(x + w - rad, y + rad, rad, -math.pi / 2, 0)
    cr.arc(x + w - rad, y + h - rad, rad, 0, math.pi / 2)
    cr.arc(x + rad, y + h - rad, rad, math.pi / 2, math.pi)
    cr.arc(x + rad, y + rad, rad, math.pi, 3 * math.pi / 2)
    cr.close_path()


def fill_stroke(cr, fill, lw, ink=INK, alpha=1.0):
    setc(cr, fill, alpha)
    cr.fill_preserve()
    cr.set_line_width(lw)
    setc(cr, ink, alpha)
    cr.stroke()


def poly(cr, pts):
    cr.move_to(*pts[0])
    for p in pts[1:]:
        cr.line_to(*p)
    cr.close_path()


def shaded_ball(cr, x, y, r, base, shade, alpha=1.0, lw=None, sx=1.0, sy=1.0, ink=INK):
    """Esfera de dibujo animado: degradado radial + brillo + contorno."""
    lw = lw if lw is not None else max(1.5, r * 0.085)
    cr.save()
    cr.translate(x, y)
    cr.scale(sx, sy)
    g = cairo.RadialGradient(-r * 0.35, -r * 0.4, r * 0.1, 0, 0, r * 1.05)
    hi = lighten(base, 0.35)
    g.add_color_stop_rgba(0, hi[0], hi[1], hi[2], alpha)
    g.add_color_stop_rgba(0.55, base[0], base[1], base[2], alpha)
    g.add_color_stop_rgba(1, shade[0], shade[1], shade[2], alpha)
    circle(cr, 0, 0, r)
    cr.set_source(g)
    cr.fill_preserve()
    cr.set_line_width(lw / max(sx, sy))
    setc(cr, ink, alpha)
    cr.stroke()
    # brillo
    ellipse(cr, -r * 0.42, -r * 0.5, r * 0.16, r * 0.09)
    cr.set_source_rgba(1, 1, 1, 0.55 * alpha)
    cr.fill()
    cr.restore()


def ground_shadow(cr, x, y, r, alpha=0.35):
    ellipse(cr, x, y, r * 0.9, r * 0.16)
    cr.set_source_rgba(0, 0, 0, alpha)
    cr.fill()


# ---------------------------------------------------------------- ojos
def _glint(cr, x, y, s, alpha):
    circle(cr, x, y, s)
    cr.set_source_rgba(1, 1, 1, alpha)
    cr.fill()


def eyes(cr, x, y, r, style='normal', look=(0, 0), blink=0.0, alpha=1.0, color=INK, which='both'):
    """Ojos. look=(dx,dy) en [-1,1]. blink 0..1 cierra los párpados."""
    lx, ly = look
    sep = r * 0.36
    ey = y - r * 0.12 + ly * r * 0.08
    sides = {'both': (-1, 1), 'left': (-1,), 'right': (1,)}[which]
    for side in sides:
        ex = x + side * sep + lx * r * 0.14
        w, h = r * 0.27, r * 0.32
        if style in ('normal', 'scared', 'angry', 'sad', 'worried', 'surprised'):
            if style == 'scared':
                w, h = r * 0.2, r * 0.22
            if style == 'surprised':
                w, h = r * 0.3, r * 0.36
            hh = h * (1 - blink)
            if hh < h * 0.12:
                cr.set_line_width(r * 0.06)
                setc(cr, color, alpha)
                cr.move_to(ex - w / 2, ey)
                cr.line_to(ex + w / 2, ey)
                cr.stroke()
                continue
            if style == 'angry':
                # ojo con el borde superior inclinado hacia el centro (simétrico)
                ox, ix = ex + side * w / 2, ex - side * w / 2
                pts = [(ox, ey - hh / 2), (ix, ey - hh / 2 + hh * 0.42), (ix, ey + hh / 2), (ox, ey + hh / 2)]
                poly(cr, pts)
                setc(cr, color, alpha)
                cr.set_line_join(cairo.LINE_JOIN_ROUND)
                cr.set_line_width(w * 0.22)
                cr.fill_preserve()
                cr.stroke()
                _glint(cr, ex + lx * w * 0.22, ey + hh * 0.18 + ly * hh * 0.1, w * 0.17, alpha)
            else:
                rrect(cr, ex - w / 2, ey - hh / 2, w, hh, w * 0.32)
                setc(cr, color, alpha)
                cr.fill()
                _glint(cr, ex + lx * w * 0.22, ey - hh * 0.05 + ly * hh * 0.12, w * 0.18, alpha)
            if style in ('angry', 'sad', 'worried', 'scared'):
                # ceja
                cr.set_line_width(r * 0.07)
                cr.set_line_cap(cairo.LINE_CAP_ROUND)
                setc(cr, color, alpha)
                inner = ex - side * w * 0.6
                outer = ex + side * w * 0.6
                by = ey - h * 0.85
                if style == 'angry':
                    cr.move_to(outer, by - r * 0.05)
                    cr.line_to(inner, by + r * 0.07)
                else:
                    cr.move_to(outer, by + r * 0.04)
                    cr.line_to(inner, by - r * 0.07)
                cr.stroke()
        elif style == 'closed':
            cr.set_line_width(r * 0.07)
            cr.set_line_cap(cairo.LINE_CAP_ROUND)
            setc(cr, color, alpha)
            cr.move_to(ex - w * 0.6, ey)
            cr.line_to(ex + w * 0.6, ey)
            cr.stroke()
        elif style == 'squeeze':  # > <
            cr.set_line_width(r * 0.07)
            cr.set_line_cap(cairo.LINE_CAP_ROUND)
            setc(cr, color, alpha)
            d = -side
            cr.move_to(ex - d * w * 0.5, ey - h * 0.35)
            cr.line_to(ex + d * w * 0.4, ey)
            cr.line_to(ex - d * w * 0.5, ey + h * 0.35)
            cr.stroke()
        elif style == 'happy':
            cr.set_line_width(r * 0.07)
            cr.set_line_cap(cairo.LINE_CAP_ROUND)
            setc(cr, color, alpha)
            cr.arc(ex, ey + h * 0.15, w * 0.5, math.pi * 1.1, math.pi * 1.9)
            cr.stroke()
        elif style == 'irritated':  # ojo rojo irritado
            ellipse(cr, ex, ey, w * 0.6, h * 0.5)
            fill_stroke(cr, hexc('ff8a8a'), r * 0.04, alpha=alpha)
            circle(cr, ex, ey, w * 0.18)
            setc(cr, color, alpha)
            cr.fill()
            cr.set_line_width(r * 0.02)
            cr.set_source_rgba(0.8, 0, 0, alpha)
            for k in range(3):
                a = k * 2.1 + 0.3
                cr.move_to(ex + math.cos(a) * w * 0.25, ey + math.sin(a) * h * 0.2)
                cr.line_to(ex + math.cos(a) * w * 0.55, ey + math.sin(a) * h * 0.42)
            cr.stroke()
        elif style == 'pupil':  # solo pupila
            circle(cr, ex, ey, r * 0.06)
            setc(cr, color, alpha)
            cr.fill()
        elif style == 'bang':  # «!»
            setc(cr, color, alpha)
            rrect(cr, ex - r * 0.05, ey - h * 0.6, r * 0.1, h * 0.8, r * 0.05)
            cr.fill()
            circle(cr, ex, ey + h * 0.45, r * 0.055)
            cr.fill()


def eyes_or(cr, x, y, r, look=(0, 0), alpha=1.0, glow=0.0, color=RED):
    """Ojos rojos puntiagudos de OR (dos triángulos que forman un ceño)."""
    lx, ly = look
    ey = y - r * 0.12 + ly * r * 0.08
    for side in (-1, 1):
        ex = x + side * r * 0.34 + lx * r * 0.14
        pts = [(ex - side * r * 0.24, ey - r * 0.02),   # punta interior
               (ex + side * r * 0.2, ey - r * 0.22),    # punta exterior alta
               (ex + side * r * 0.13, ey + r * 0.14)]
        if glow > 0:
            cr.save()
            poly(cr, pts)
            cr.set_line_width(r * 0.25)
            cr.set_source_rgba(1, 0.2, 0.2, 0.1 * glow * alpha)
            cr.stroke()
            cr.restore()
        poly(cr, pts)
        fill_stroke(cr, color, r * 0.05, alpha=alpha)
        cx_ = sum(p[0] for p in pts) / 3 + lx * r * 0.03
        cy_ = sum(p[1] for p in pts) / 3
        circle(cr, cx_, cy_, r * 0.045)
        setc(cr, INK, alpha)
        cr.fill()


def or_cracks(cr, x, y, r, alpha=1.0):
    """Marcas rojas tipo grietas bajo los ojos de OR."""
    cr.set_line_width(r * 0.045)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    setc(cr, RED, alpha * 0.9)
    for side in (-1, 1):
        sx0 = x + side * r * 0.3
        cr.move_to(sx0, y + r * 0.05)
        cr.line_to(sx0 + side * r * 0.05, y + r * 0.22)
        cr.line_to(sx0 - side * r * 0.02, y + r * 0.32)
        cr.line_to(sx0 + side * r * 0.06, y + r * 0.48)
        cr.stroke()


def eyes_exe(cr, x, y, r, look=(0, 0), alpha=1.0, color=INK, glint=RED, outline=False):
    """Ojos negros afilados de Exe."""
    lx, ly = look
    ey = y - r * 0.14 + ly * r * 0.08
    for side in (-1, 1):
        ex = x + side * r * 0.34 + lx * r * 0.14
        pts = [(ex - side * r * 0.26, ey + r * 0.02),
               (ex + side * r * 0.24, ey - r * 0.2),
               (ex + side * r * 0.2, ey + r * 0.12),
               (ex - side * r * 0.05, ey + r * 0.16)]
        poly(cr, pts)
        if outline:
            cr.set_line_join(cairo.LINE_JOIN_ROUND)
            fill_stroke(cr, color, r * 0.05, alpha=alpha)
        else:
            setc(cr, color, alpha)
            cr.fill()
        cx_ = sum(p[0] for p in pts) / 4 + lx * r * 0.03
        cy_ = sum(p[1] for p in pts) / 4
        circle(cr, cx_, cy_, r * 0.042)
        setc(cr, glint, alpha)
        cr.fill()


def eyes_abuela(cr, x, y, r, look=(0, 0), alpha=1.0, blink=0.0):
    """Ojos marrones con contorno grueso + anteojos de señora."""
    lx, ly = look
    ey = y - r * 0.12 + ly * r * 0.06
    for side in (-1, 1):
        ex = x + side * r * 0.34 + lx * r * 0.12
        h = r * 0.15 * (1 - blink)
        ellipse(cr, ex, ey, r * 0.14, max(h, 0.5))
        fill_stroke(cr, WHITE, r * 0.06, alpha=alpha)
        if blink < 0.7:
            circle(cr, ex + lx * r * 0.04, ey, r * 0.075)
            setc(cr, EYE_BROWN, alpha)
            cr.fill()
            circle(cr, ex + lx * r * 0.04, ey, r * 0.035)
            setc(cr, INK, alpha)
            cr.fill()
            _glint(cr, ex - r * 0.03, ey - r * 0.04, r * 0.022, alpha)
        # anteojos de señora (marco fino ovalado)
        rrect(cr, ex - r * 0.22, ey - r * 0.17, r * 0.44, r * 0.32, r * 0.13)
        cr.set_line_width(r * 0.035)
        setc(cr, hexc('8a5a2b'), alpha)
        cr.stroke()
        ellipse(cr, ex - r * 0.08, ey - r * 0.08, r * 0.06, r * 0.03)
        cr.set_source_rgba(1, 1, 1, 0.5 * alpha)
        cr.fill()
    # puente
    cr.set_line_width(r * 0.035)
    setc(cr, hexc('8a5a2b'), alpha)
    cr.move_to(x - r * 0.12 + lx * r * 0.12, ey - r * 0.04)
    cr.curve_to(x - r * 0.04, ey - r * 0.1, x + r * 0.04, ey - r * 0.1, x + r * 0.12 + lx * r * 0.12, ey - r * 0.04)
    cr.stroke()


# ---------------------------------------------------------------- bocas
def mouth(cr, x, y, r, kind='sad', look=(0, 0), alpha=1.0, open_amt=1.0, color=MOUTH):
    lx = look[0]
    mx = x + lx * r * 0.14
    my = y + r * 0.38
    w = r * 0.42
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    lw = r * 0.075
    if kind == 'sad':
        cr.set_line_width(lw)
        setc(cr, color, alpha)
        cr.move_to(mx - w / 2, my + r * 0.07)
        cr.curve_to(mx - w / 4, my - r * 0.07, mx + w / 4, my - r * 0.07, mx + w / 2, my + r * 0.07)
        cr.stroke()
    elif kind == 'smile':
        cr.set_line_width(lw)
        setc(cr, color, alpha)
        cr.move_to(mx - w / 2, my - r * 0.04)
        cr.curve_to(mx - w / 4, my + r * 0.1, mx + w / 4, my + r * 0.1, mx + w / 2, my - r * 0.04)
        cr.stroke()
    elif kind == 'flat':
        cr.set_line_width(lw)
        setc(cr, color, alpha)
        cr.move_to(mx - w * 0.35, my)
        cr.line_to(mx + w * 0.35, my)
        cr.stroke()
    elif kind == 'wavy':
        cr.set_line_width(lw * 0.8)
        setc(cr, color, alpha)
        cr.move_to(mx - w / 2, my)
        for i in range(1, 7):
            cr.line_to(mx - w / 2 + w * i / 6, my + (r * 0.04 if i % 2 else -r * 0.04))
        cr.stroke()
    elif kind == 'smirk':
        cr.set_line_width(lw)
        setc(cr, color, alpha)
        cr.move_to(mx - w / 2, my + r * 0.02)
        cr.curve_to(mx - w / 6, my + r * 0.06, mx + w / 4, my + r * 0.02, mx + w / 2, my - r * 0.1)
        cr.stroke()
    elif kind in ('scream', 'open', 'o', 'talk'):
        if kind == 'scream':
            rx, ry = w * 0.55, r * 0.26 * open_amt
        elif kind == 'o':
            rx, ry = w * 0.2, r * 0.13 * open_amt
        elif kind == 'talk':
            rx, ry = w * 0.35, r * 0.12 * open_amt
        else:
            rx, ry = w * 0.4, r * 0.18 * open_amt
        ry = max(ry, r * 0.02)
        cr.save()
        ellipse(cr, mx, my + ry * 0.3, rx, ry)
        setc(cr, MOUTH_IN, alpha)
        cr.fill_preserve()
        cr.clip_preserve()
        ellipse(cr, mx, my + ry * 1.1, rx * 0.7, ry * 0.55)
        setc(cr, TONGUE, alpha)
        cr.fill()
        cr.reset_clip()
        ellipse(cr, mx, my + ry * 0.3, rx, ry)
        cr.set_line_width(lw * 0.7)
        setc(cr, color, alpha)
        cr.stroke()
        cr.restore()
    elif kind == 'tri':  # grito triangular del original
        cr.save()
        poly(cr, [(mx, my - r * 0.12), (mx - w * 0.55, my + r * 0.25 * open_amt), (mx + w * 0.55, my + r * 0.25 * open_amt)])
        setc(cr, MOUTH_IN, alpha)
        cr.fill_preserve()
        cr.set_line_width(lw * 0.7)
        setc(cr, color, alpha)
        cr.stroke()
        cr.restore()
    elif kind == 'grin':  # sonrisa malvada con dientes
        cr.save()
        cr.move_to(mx - w * 0.7, my - r * 0.06)
        cr.curve_to(mx - w * 0.3, my + r * 0.3, mx + w * 0.3, my + r * 0.3, mx + w * 0.7, my - r * 0.06)
        cr.curve_to(mx + w * 0.3, my + r * 0.08, mx - w * 0.3, my + r * 0.08, mx - w * 0.7, my - r * 0.06)
        cr.close_path()
        setc(cr, MOUTH_IN, alpha)
        cr.fill_preserve()
        cr.clip_preserve()
        setc(cr, WHITE, alpha)
        for i in range(-3, 4):
            tx = mx + i * w * 0.18
            poly(cr, [(tx - w * 0.08, my), (tx + w * 0.08, my), (tx, my + r * 0.09)])
            cr.fill()
        cr.reset_clip()
        cr.move_to(mx - w * 0.7, my - r * 0.06)
        cr.curve_to(mx - w * 0.3, my + r * 0.3, mx + w * 0.3, my + r * 0.3, mx + w * 0.7, my - r * 0.06)
        cr.curve_to(mx + w * 0.3, my + r * 0.08, mx - w * 0.3, my + r * 0.08, mx - w * 0.7, my - r * 0.06)
        cr.set_line_width(lw * 0.6)
        setc(cr, INK, alpha)
        cr.stroke()
        cr.restore()


# ---------------------------------------------------------------- extras
def arm_hand(cr, x0, y0, x1, y1, r, color=WHITE, alpha=1.0, bend=0.3):
    """Brazo con mano tipo dibujo animado desde (x0,y0) hasta la mano en (x1,y1)."""
    mxp = (x0 + x1) / 2 + (y1 - y0) * bend
    myp = (y0 + y1) / 2 - (x1 - x0) * bend
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for lw, c in ((r * 0.2, INK), (r * 0.12, color)):
        cr.move_to(x0, y0)
        cr.curve_to(mxp, myp, mxp, myp, x1, y1)
        cr.set_line_width(lw)
        setc(cr, c, alpha)
        cr.stroke()
    circle(cr, x1, y1, r * 0.17)
    fill_stroke(cr, color, r * 0.05, alpha=alpha)


def blush(cr, x, y, r, amt, look=(0, 0)):
    if amt <= 0:
        return
    for side in (-1, 1):
        ellipse(cr, x + side * r * 0.5 + look[0] * r * 0.1, y + r * 0.18, r * 0.14, r * 0.07)
        cr.set_source_rgba(1, 0.35, 0.4, 0.5 * amt)
        cr.fill()


def anger_overlay(cr, x, y, r, amt):
    """Tiñe la cabeza de rojo (Matheo enojado)."""
    if amt <= 0:
        return
    cr.save()
    circle(cr, x, y, r * 0.98)
    cr.clip()
    g = cairo.LinearGradient(x, y + r, x, y - r)
    g.add_color_stop_rgba(0, 0.93, 0.1, 0.15, 0.95 * amt)
    g.add_color_stop_rgba(min(1, 0.35 + amt * 0.65), 0.93, 0.1, 0.15, 0.85 * amt)
    g.add_color_stop_rgba(1, 0.93, 0.1, 0.15, 0.0)
    cr.set_source(g)
    cr.paint()
    cr.restore()
    if amt > 0.6:  # venita
        a = (amt - 0.6) / 0.4
        vx, vy = x + r * 0.55, y - r * 0.6
        cr.set_line_width(r * 0.06)
        cr.set_source_rgba(0.5, 0, 0.05, a)
        for ang in (0.6, 2.2, 3.8, 5.4):
            cr.move_to(vx + math.cos(ang) * r * 0.04, vy + math.sin(ang) * r * 0.04)
            cr.line_to(vx + math.cos(ang) * r * 0.14, vy + math.sin(ang) * r * 0.14)
        cr.stroke()


def bump(cr, x, y, r, alpha=1.0):
    """Chichón + rayitas de dolor."""
    bx, by = x + r * 0.15, y - r * 0.92
    ellipse(cr, bx, by, r * 0.22, r * 0.16)
    fill_stroke(cr, hexc('ffb3b3'), r * 0.06, alpha=alpha)
    cr.set_line_width(r * 0.05)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    setc(cr, INK, alpha)
    for dx, ang in ((-0.35, -2.2), (0.15, -1.57), (0.6, -0.9)):
        sx0 = bx + dx * r * 0.6
        cr.move_to(sx0 + math.cos(ang) * r * 0.22, by + math.sin(ang) * r * 0.22)
        cr.line_to(sx0 + math.cos(ang) * r * 0.4, by + math.sin(ang) * r * 0.4)
    cr.stroke()


def sweat(cr, x, y, r, alpha=1.0):
    sx0, sy0 = x + r * 0.75, y - r * 0.35
    cr.move_to(sx0, sy0 - r * 0.15)
    cr.curve_to(sx0 + r * 0.1, sy0, sx0 + r * 0.08, sy0 + r * 0.1, sx0, sy0 + r * 0.1)
    cr.curve_to(sx0 - r * 0.08, sy0 + r * 0.1, sx0 - r * 0.1, sy0, sx0, sy0 - r * 0.15)
    fill_stroke(cr, hexc('8fd3ff'), r * 0.03, alpha=alpha)


# ---------------------------------------------------------------- CABEZAS
def matheo_head(cr, x, y, r, eye='normal', mth='sad', look=(0, 0), anger=0.0, blink=0.0,
                alpha=1.0, sx=1.0, sy=1.0, open_amt=1.0, bumped=False, sweating=False, which='both'):
    """Matheo en el Mundo de las Cabezas: blanco puro."""
    shaded_ball(cr, x, y, r, WHITE, WHITE_SH, alpha, sx=sx, sy=sy)
    cr.save()
    cr.translate(x, y)
    cr.scale(sx, sy)
    cr.translate(-x, -y)
    anger_overlay(cr, x, y, r, anger)
    eyes(cr, x, y, r, eye, look, blink, alpha, which=which)
    mouth(cr, x, y, r, mth, look, alpha, open_amt)
    cr.restore()
    if bumped:
        bump(cr, x, y, r, alpha)
    if sweating:
        sweat(cr, x, y, r, alpha)


def or_head(cr, x, y, r, mth='smirk', look=(0, 0), alpha=1.0, glow=0.5, sx=1.0, sy=1.0,
            arm=None, open_amt=1.0, anger=0.0):
    """OR (Ojos Rojos). arm=(hx,hy) posición de la mano, o None."""
    if arm is not None:
        side = 1 if arm[0] >= x else -1
        arm_hand(cr, x + side * r * 0.85, y + r * 0.25, arm[0], arm[1], r, WHITE, alpha)
    shaded_ball(cr, x, y, r, WHITE, WHITE_SH, alpha, sx=sx, sy=sy)
    cr.save()
    cr.translate(x, y)
    cr.scale(sx, sy)
    cr.translate(-x, -y)
    anger_overlay(cr, x, y, r, anger)
    eyes_exe(cr, x, y, r, look, alpha, color=RED, glint=INK, outline=True)
    mouth(cr, x, y, r, mth, look, alpha, open_amt)
    cr.restore()


def exe_head(cr, x, y, r, mth='grin', look=(0, 0), alpha=1.0, invisible=0.0, sx=1.0, sy=1.0,
             arm=None, open_amt=1.0, aura=0.0):
    """Exe. invisible 0..1 mezcla hacia la paleta apagada (salmón/gris) y baja opacidad."""
    base = mix(RED, SALMON, invisible)
    shade = mix(RED_SH, SALMON_SH, invisible)
    eye_c = mix(INK, GREY, invisible)
    a = alpha * (1 - 0.45 * invisible)
    if aura > 0:
        for k in range(3):
            circle(cr, x, y, r * (1.15 + 0.18 * k))
            cr.set_source_rgba(1, 0.1, 0.15, 0.12 * aura / (k + 1))
            cr.fill()
    if arm is not None:
        side = 1 if arm[0] >= x else -1
        arm_hand(cr, x + side * r * 0.85, y + r * 0.2, arm[0], arm[1], r, base, a)
    shaded_ball(cr, x, y, r, base, shade, a, sx=sx, sy=sy, ink=mix(INK, hexc('6b2a3a'), invisible))
    cr.save()
    cr.translate(x, y)
    cr.scale(sx, sy)
    cr.translate(-x, -y)
    eyes_exe(cr, x, y, r, look, a, eye_c, mix(hexc('ffdd55'), GREY, invisible))
    mouth(cr, x, y, r, mth, look, a, open_amt, color=mix(MOUTH_IN, hexc('6b2a3a'), invisible))
    cr.restore()


def abuela_head(cr, x, y, r, mth='sad', look=(0, 0), alpha=1.0, clothes='color', blink=0.0,
                open_amt=1.0, sx=1.0, sy=1.0, parts=('ball', 'eyes', 'mouth', 'hair')):
    """Abuela-cabeza: color piel, pelo negro en bollos, anteojos de señora.
    clothes: None | 'raw' (blanco/negro recién llegada) | 'color' (azul/marrón).
    parts permite «borrarla» por partes."""
    if 'hair' in parts:
        for dx in (-0.42, 0.42):
            circle(cr, x + dx * r, y - r * 0.82, r * 0.3)
            fill_stroke(cr, HAIR, r * 0.06, alpha=alpha)
        circle(cr, x, y - r * 0.95, r * 0.24)
        fill_stroke(cr, HAIR, r * 0.06, alpha=alpha)
    if 'ball' in parts:
        shaded_ball(cr, x, y, r, SKIN, SKIN_SH, alpha, sx=sx, sy=sy)
        cr.save()
        circle(cr, x, y, r * 0.96)
        cr.clip()
        # pelo: casquete
        ellipse(cr, x, y - r * 0.95, r * 0.95, r * 0.38)
        setc(cr, HAIR, alpha)
        cr.fill()
        if clothes:
            top_c, bot_c = (WHITE, BLACK) if clothes == 'raw' else (BLUE, BROWN)
            cr.rectangle(x - r, y + r * 0.28, 2 * r, r * 0.42)
            setc(cr, top_c, alpha)
            cr.fill()
            cr.rectangle(x - r, y + r * 0.7, 2 * r, r * 0.4)
            setc(cr, bot_c, alpha)
            cr.fill()
            if clothes == 'raw':
                for i in range(6):
                    circle(cr, x - r * 0.7 + i * r * 0.28, y + r * 0.45 + (i % 2) * r * 0.1, r * 0.05)
                    setc(cr, MOUTH, alpha)
                    cr.fill()
            cr.set_line_width(r * 0.04)
            setc(cr, INK, alpha * 0.6)
            cr.move_to(x - r, y + r * 0.28)
            cr.line_to(x + r, y + r * 0.28)
            cr.move_to(x - r, y + r * 0.7)
            cr.line_to(x + r, y + r * 0.7)
            cr.stroke()
        cr.restore()
        circle(cr, x, y, r)
        cr.set_line_width(max(1.5, r * 0.085))
        setc(cr, INK, alpha)
        cr.stroke()
        # nariz en T suave
        cr.set_line_width(r * 0.05)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        setc(cr, SKIN_SH, alpha)
        cr.move_to(x + look[0] * r * 0.14, y + 0.0 * r)
        cr.line_to(x + look[0] * r * 0.14, y + r * 0.14)
        cr.stroke()
    if 'eyes' in parts:
        eyes_abuela(cr, x, y, r, look, alpha, blink)
    elif 'eye1' in parts:
        circle(cr, x - r * 0.34, y - r * 0.12, r * 0.12)
        fill_stroke(cr, WHITE, r * 0.06, alpha=alpha)
        circle(cr, x - r * 0.34, y - r * 0.12, r * 0.06)
        setc(cr, EYE_BROWN, alpha)
        cr.fill()
    elif 'pupil' in parts:
        circle(cr, x - r * 0.34, y - r * 0.12, r * 0.05)
        setc(cr, INK, alpha)
        cr.fill()
    if 'mouth' in parts:
        mouth(cr, x, y, r, mth, look, alpha, open_amt)


# ---------------------------------------------------------------- HUMANOS
def human(cr, x, feet_y, h, skin=SKIN, hair=HAIR, shirt=BLUE, pants=BLUE_SH, shoes=INK,
          face=None, hair_style='short', walk=0.0, arm_l=(-0.4,), arm_r=(0.4,), alpha=1.0,
          shirt_deco=None, facing=0, helmet=False, hat=False, cup=False, phone=False, scale_y=1.0,
          shirt_sh=None, pants_sh=None):
    """Humano estilo chibi. h = altura total. face(cr, x, y, r) dibuja la cara.
    arm_l/arm_r: ángulos (rad, desde la vertical hacia afuera) de los brazos."""
    r = h * 0.24
    hy = feet_y - h + r
    torso_top = hy + r * 0.85
    torso_h = h * 0.3
    tw = r * 1.25
    leg_top = torso_top + torso_h - r * 0.1
    leg_len = feet_y - leg_top
    lw = r * 0.34
    shirt_sh = shirt_sh or darken(shirt, 0.25)
    pants_sh = pants_sh or darken(pants, 0.25)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    # piernas
    for side, ph in ((-1, 0), (1, math.pi)):
        sw = math.sin(walk * 2 * math.pi + ph) * 0.35 if walk else 0
        lx0 = x + side * tw * 0.22
        fx = lx0 + math.sin(sw) * leg_len
        fy = leg_top + math.cos(sw) * leg_len
        for w_, c in ((lw + r * 0.1, INK), (lw, pants)):
            cr.move_to(lx0, leg_top)
            cr.line_to(fx, fy - r * 0.08)
            cr.set_line_width(w_)
            setc(cr, c, alpha)
            cr.stroke()
        ellipse(cr, fx + (facing or side) * r * 0.08, fy, r * 0.24, r * 0.12)
        fill_stroke(cr, shoes, r * 0.05, alpha=alpha)
    # brazos
    def arm(side, ang):
        ax0 = x + side * tw * 0.48
        ay0 = torso_top + r * 0.2
        L = torso_h * 0.95
        hx = ax0 + side * math.sin(ang[0]) * L
        hy_ = ay0 + math.cos(ang[0]) * L
        for w_, c in ((r * 0.36, INK), (r * 0.26, shirt)):
            cr.move_to(ax0, ay0)
            cr.line_to(hx, hy_)
            cr.set_line_width(w_)
            setc(cr, c, alpha)
            cr.stroke()
        circle(cr, hx, hy_, r * 0.16)
        fill_stroke(cr, skin, r * 0.05, alpha=alpha)
        return hx, hy_
    hl = arm(-1, arm_l)
    # torso
    rrect(cr, x - tw / 2, torso_top, tw, torso_h, r * 0.3)
    g = cairo.LinearGradient(x - tw / 2, 0, x + tw / 2, 0)
    g.add_color_stop_rgba(0, *shirt[:3], alpha)
    g.add_color_stop_rgba(1, *shirt_sh[:3], alpha)
    cr.set_source(g)
    cr.fill_preserve()
    cr.set_line_width(r * 0.08)
    setc(cr, INK, alpha)
    cr.stroke()
    # cintura (pantalón)
    cr.save()
    rrect(cr, x - tw / 2, torso_top, tw, torso_h, r * 0.3)
    cr.clip()
    cr.rectangle(x - tw / 2, torso_top + torso_h * 0.78, tw, torso_h)
    setc(cr, pants, alpha)
    cr.fill()
    cr.restore()
    if shirt_deco:
        shirt_deco(cr, x, torso_top + torso_h * 0.38, r, alpha)
    hr = arm(1, arm_r)
    if phone:
        rrect(cr, hr[0] - r * 0.12, hr[1] - r * 0.38, r * 0.24, r * 0.4, r * 0.05)
        fill_stroke(cr, hexc('3a3d4a'), r * 0.04, alpha=alpha)
        rrect(cr, hr[0] - r * 0.08, hr[1] - r * 0.33, r * 0.16, r * 0.28, r * 0.03)
        cr.set_source_rgba(0.5, 0.85, 1, alpha)
        cr.fill()
    if cup:
        rrect(cr, hr[0] - r * 0.14, hr[1] - r * 0.3, r * 0.28, r * 0.34, r * 0.05)
        fill_stroke(cr, WHITE, r * 0.04, alpha=alpha)
    # cabeza
    shaded_ball(cr, x, hy, r, skin, darken(skin, 0.18), alpha)
    if hair_style == 'short':
        cr.save()
        circle(cr, x, hy, r)
        cr.clip()
        cr.move_to(x - r * 1.1, hy - r * 0.15)
        cr.curve_to(x - r * 0.9, hy - r * 1.3, x + r * 0.9, hy - r * 1.3, x + r * 1.1, hy - r * 0.15)
        for i in range(6, -1, -1):
            cr.line_to(x - r * 1.1 + i * r * 0.367, hy - r * (0.42 if i % 2 else 0.25))
        cr.close_path()
        setc(cr, hair, alpha)
        cr.fill()
        cr.restore()
        circle(cr, x, hy, r)
        cr.set_line_width(r * 0.085)
        setc(cr, INK, alpha)
        cr.stroke()
        # mechón
        cr.move_to(x - r * 0.1, hy - r * 0.95)
        cr.curve_to(x, hy - r * 1.35, x + r * 0.35, hy - r * 1.3, x + r * 0.3, hy - r * 1.1)
        cr.curve_to(x + r * 0.2, hy - r * 1.05, x + r * 0.1, hy - r * 1.0, x + r * 0.1, hy - r * 0.95)
        fill_stroke(cr, hair, r * 0.06, alpha=alpha)
    elif hair_style == 'bun':
        for dx in (-0.5, 0.5):
            circle(cr, x + dx * r, hy - r * 0.8, r * 0.3)
            fill_stroke(cr, HAIR, r * 0.06, alpha=alpha)
        cr.save()
        circle(cr, x, hy, r)
        cr.clip()
        ellipse(cr, x, hy - r * 0.95, r * 0.95, r * 0.45)
        setc(cr, HAIR, alpha)
        cr.fill()
        cr.restore()
        circle(cr, x, hy, r)
        cr.set_line_width(r * 0.085)
        setc(cr, INK, alpha)
        cr.stroke()
    elif hair_style == 'bald':  # pelado con pelo a los costados (Ramiro)
        cr.save()
        circle(cr, x, hy, r)
        cr.clip()
        for side in (-1, 1):
            ellipse(cr, x + side * r * 1.02, hy - r * 0.05, r * 0.28, r * 0.42)
            setc(cr, hexc('6b5a4e'), alpha)
            cr.fill()
        cr.restore()
        circle(cr, x, hy, r)
        cr.set_line_width(r * 0.085)
        setc(cr, INK, alpha)
        cr.stroke()
    elif hair_style == 'cap':  # gorra (Tomi)
        cr.save()
        circle(cr, x, hy, r)
        cr.clip()
        cr.rectangle(x - r, hy - r, 2 * r, r * 0.55)
        setc(cr, hexc('2c2b33'), alpha)
        cr.fill()
        cr.restore()
        circle(cr, x, hy, r)
        cr.set_line_width(r * 0.085)
        setc(cr, INK, alpha)
        cr.stroke()
        side = facing or 1
        ellipse(cr, x + side * r * 0.75, hy - r * 0.45, r * 0.45, r * 0.12)
        fill_stroke(cr, hexc('2c2b33'), r * 0.05, alpha=alpha)
    if helmet:
        cr.save()
        rrect(cr, x - r * 1.08, hy - r * 1.2, r * 2.16, r * 1.38, r * 0.45)
        fill_stroke(cr, hexc('8b919c'), r * 0.09, alpha=alpha)
        rrect(cr, x - r * 0.85, hy - r * 0.62, r * 1.7, r * 0.5, r * 0.2)
        g = cairo.LinearGradient(0, hy - r * 0.62, 0, hy - r * 0.12)
        g.add_color_stop_rgba(0, 0.15, 0.17, 0.22, alpha)
        g.add_color_stop_rgba(1, 0.32, 0.36, 0.45, alpha)
        cr.set_source(g)
        cr.fill_preserve()
        cr.set_line_width(r * 0.06)
        setc(cr, INK, alpha)
        cr.stroke()
        cr.move_to(x - r * 0.6, hy - r * 0.5)
        cr.line_to(x - r * 0.35, hy - r * 0.25)
        cr.set_line_width(r * 0.06)
        cr.set_source_rgba(1, 1, 1, 0.35 * alpha)
        cr.stroke()
        cr.restore()
    if face and not helmet:
        face(cr, x, hy, r)
    elif face and helmet:
        mouth(cr, x, hy + r * 0.12, r * 0.9, 'flat', alpha=alpha, color=INK)
    if hat:
        ellipse(cr, x, hy - r * 0.78, r * 1.25, r * 0.2)
        fill_stroke(cr, BLACK, r * 0.06, alpha=alpha)
        rrect(cr, x - r * 0.75, hy - r * 1.45, r * 1.5, r * 0.72, r * 0.18)
        fill_stroke(cr, BLACK, r * 0.06, alpha=alpha)
    return {'head': (x, hy, r), 'hand_r': hr, 'hand_l': hl}


def deco_M(cr, x, y, r, alpha=1.0):
    cr.set_line_width(r * 0.11)
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    setc(cr, INK, alpha)
    w, h = r * 0.24, r * 0.2
    y += r * 0.08
    cr.move_to(x - w, y + h)
    cr.line_to(x - w, y - h)
    cr.line_to(x, y + h * 0.2)
    cr.line_to(x + w, y - h)
    cr.line_to(x + w, y + h)
    cr.stroke()


def deco_flowers(cr, x, y, r, alpha=1.0):
    import random
    rnd = random.Random(3)
    for _ in range(9):
        fx = x + rnd.uniform(-0.5, 0.5) * r
        fy = y + rnd.uniform(-0.4, 0.45) * r
        for k in range(5):
            a = k * 2 * math.pi / 5
            circle(cr, fx + math.cos(a) * r * 0.07, fy + math.sin(a) * r * 0.07, r * 0.055)
            setc(cr, MOUTH, alpha)
            cr.fill()
        circle(cr, fx, fy, r * 0.04)
        setc(cr, GOLD, alpha)
        cr.fill()


def deco_tie(cr, x, y, r, alpha=1.0):
    poly(cr, [(x - r * 0.18, y - r * 0.5), (x + r * 0.18, y - r * 0.5), (x, y - r * 0.2)])
    setc(cr, WHITE, alpha)
    cr.fill()
    poly(cr, [(x - r * 0.07, y - r * 0.35), (x + r * 0.07, y - r * 0.35), (x + r * 0.1, y + r * 0.3), (x, y + r * 0.42), (x - r * 0.1, y + r * 0.3)])
    fill_stroke(cr, hexc('3a3a46'), r * 0.04, alpha=alpha)


def deco_badge(cr, x, y, r, alpha=1.0):
    poly(cr, [(x + r * 0.3, y - r * 0.3), (x + r * 0.42, y - r * 0.18), (x + r * 0.3, y - r * 0.02), (x + r * 0.18, y - r * 0.18)])
    fill_stroke(cr, GOLD, r * 0.03, alpha=alpha)


# caras humanas
def face_matheo_h(mood='normal', mth='smile', anger=0.0, look=(0, 0), open_amt=1.0, blink=0.0):
    def f(cr, x, y, r):
        anger_overlay(cr, x, y, r, anger)
        eyes(cr, x, y + r * 0.05, r, mood, look, blink)
        mouth(cr, x, y, r, mth, look, open_amt=open_amt)
    return f


def face_abuela_h(mth='open', look=(0, 0), open_amt=1.0):
    def f(cr, x, y, r):
        eyes_abuela(cr, x, y + r * 0.05, r, look)
        cr.set_line_width(r * 0.05)
        setc(cr, SKIN_SH)
        cr.move_to(x + look[0] * r * 0.14, y + r * 0.02)
        cr.line_to(x + look[0] * r * 0.14, y + r * 0.16)
        cr.stroke()
        mouth(cr, x, y, r, mth, look, open_amt=open_amt)
    return f


def face_tomi(eye='normal', mth='smile', look=(0, 0), open_amt=1.0):
    def f(cr, x, y, r):
        eyes(cr, x, y + r * 0.05, r, eye, look)
        blush(cr, x, y, r, 0.6, look)
        mouth(cr, x, y, r, mth, look, open_amt=open_amt)
    return f


def face_plain(eye='normal', mth='flat', look=(0, 0)):
    def f(cr, x, y, r):
        eyes(cr, x, y + r * 0.05, r, eye, look)
        mouth(cr, x, y, r, mth, look)
    return f


def face_ramiro(eye='normal', mth='smile', look=(0, 0), open_amt=1.0):
    def f(cr, x, y, r):
        eyes(cr, x, y + r * 0.02, r, eye, look)
        # bigote
        mx = x + look[0] * r * 0.14
        my = y + r * 0.26
        for side in (-1, 1):
            ellipse(cr, mx + side * r * 0.15, my, r * 0.17, r * 0.08)
            setc(cr, hexc('6b5a4e'))
            cr.fill()
        mouth(cr, x, y + r * 0.1, r, mth, look, open_amt=open_amt)
    return f


def ramiro_human(cr, x, feet, h, face=None, **kw):
    """Ramiro, el vecino: adulto, pelado, bigote, campera negra."""
    return human(cr, x, feet, h, skin=hexc('e9b98f'), shirt=BLACK, pants=hexc('4a4d58'), hair_style='bald',
                 face=face or face_ramiro(), shirt_deco=deco_zip, **kw)


def deco_zip(cr, x, y, r, alpha=1.0):
    cr.set_line_width(r * 0.05)
    cr.set_source_rgba(0.55, 0.55, 0.6, alpha)
    cr.move_to(x, y - r * 0.5)
    cr.line_to(x, y + r * 0.45)
    cr.stroke()


def matheo_human(cr, x, feet, h, face=None, **kw):
    return human(cr, x, feet, h, skin=SKIN, shirt=BLUE, pants=hexc('254a9c'), face=face or face_matheo_h(),
                 shirt_deco=deco_M, **kw)


def tomi_human(cr, x, feet, h, face=None, **kw):
    """Tomi, el primo: buzo negro con capucha y gorra; ojos «!» cuando se asusta."""
    return human(cr, x, feet, h, skin=hexc('eebd93'), shirt=BLACK, pants=hexc('34333d'), hair_style='cap',
                 face=face or face_tomi(), **kw)


def abuela_human(cr, x, feet, h, face=None, **kw):
    return human(cr, x, feet, h, skin=SKIN, shirt=WHITE, pants=BLACK, hair_style='bun',
                 face=face or face_abuela_h(), shirt_deco=deco_flowers, shirt_sh=WHITE_SH, **kw)


def agente(cr, x, feet, h, helmet=True, **kw):
    return human(cr, x, feet, h, skin=hexc('e3b48c'), shirt=BLACK, pants=BLACK_SH, shoes=hexc('0a0a0e'),
                 hair_style='short', helmet=helmet, face=face_plain('normal', 'flat'), shirt_deco=deco_badge, **kw)


# ---------------------------------------------------------------- objetos
def gem(cr, x, y, s, color='green', t=0.0, alpha=1.0, broken=False):
    base, sh = (GEM_G, GEM_G_SH) if color == 'green' else (GEM_R, GEM_R_SH)
    pulse = 0.5 + 0.5 * math.sin(t * 6)
    g = cairo.RadialGradient(x, y, 0, x, y, s * 2.4)
    g.add_color_stop_rgba(0, base[0], base[1], base[2], 0.45 * alpha * (0.6 + 0.4 * pulse))
    g.add_color_stop_rgba(1, base[0], base[1], base[2], 0)
    cr.set_source(g)
    circle(cr, x, y, s * 2.4)
    cr.fill()
    if color == 'green':
        pts = [(x, y - s), (x + s * 0.75, y - s * 0.35), (x + s * 0.6, y + s * 0.6), (x, y + s), (x - s * 0.6, y + s * 0.6), (x - s * 0.75, y - s * 0.35)]
    else:
        pts = [(x, y - s * 1.05), (x + s * 0.7, y - s * 0.2), (x, y + s * 1.05), (x - s * 0.7, y - s * 0.2)]
    poly(cr, pts)
    lg = cairo.LinearGradient(x - s, y - s, x + s, y + s)
    hi = lighten(base, 0.4)
    lg.add_color_stop_rgba(0, hi[0], hi[1], hi[2], alpha)
    lg.add_color_stop_rgba(0.5, base[0], base[1], base[2], alpha)
    lg.add_color_stop_rgba(1, sh[0], sh[1], sh[2], alpha)
    cr.set_source(lg)
    cr.fill_preserve()
    cr.set_line_width(s * 0.12)
    setc(cr, INK, alpha)
    cr.stroke()
    # facetas
    cr.set_line_width(s * 0.05)
    cr.set_source_rgba(1, 1, 1, 0.5 * alpha)
    for p in pts:
        cr.move_to(x, y - s * 0.1)
        cr.line_to(*p)
    cr.stroke()
    # destello
    sp = s * (0.25 + 0.15 * pulse)
    sx0, sy0 = x - s * 0.3, y - s * 0.45
    cr.set_source_rgba(1, 1, 1, 0.9 * alpha)
    poly(cr, [(sx0, sy0 - sp), (sx0 + sp * 0.25, sy0), (sx0, sy0 + sp), (sx0 - sp * 0.25, sy0)])
    cr.fill()
    poly(cr, [(sx0 - sp, sy0), (sx0, sy0 - sp * 0.25), (sx0 + sp, sy0), (sx0, sy0 + sp * 0.25)])
    cr.fill()


def star(cr, x, y, s, rot=0.0, alpha=1.0, color=GEM_R):
    pts = []
    for i in range(10):
        a = rot - math.pi / 2 + i * math.pi / 5
        rr = s if i % 2 == 0 else s * 0.45
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    poly(cr, pts)
    fill_stroke(cr, color, s * 0.08, alpha=alpha)


def door(cr, x, y, w, h, color=BROWN, label=None, open_amt=0.0, alpha=1.0, font_size=None, dark=None):
    """Puerta con arco. (x,y) = esquina inferior izquierda."""
    top = y - h
    def shape():
        cr.new_path()
        cr.move_to(x, y)
        cr.line_to(x, top + w / 2)
        cr.arc(x + w / 2, top + w / 2, w / 2, math.pi, 2 * math.pi)
        cr.line_to(x + w, y)
        cr.close_path()
    shape()
    setc(cr, dark or hexc('0d0b14'), alpha)
    cr.fill()
    if open_amt < 1:
        cr.save()
        shape()
        cr.clip()
        ww = w * (1 - open_amt)
        cr.rectangle(x, top, ww, h)
        g = cairo.LinearGradient(x, 0, x + w, 0)
        g.add_color_stop_rgba(0, *lighten(color, 0.15)[:3], alpha)
        g.add_color_stop_rgba(1, *darken(color, 0.25)[:3], alpha)
        cr.set_source(g)
        cr.fill()
        # vetas
        cr.set_line_width(max(1, w * 0.015))
        setc(cr, darken(color, 0.35), alpha * 0.6)
        for i in range(1, 4):
            cr.move_to(x + ww * i / 4, top + w * 0.3)
            cr.line_to(x + ww * i / 4, y - h * 0.05)
        cr.stroke()
        # picaporte
        circle(cr, x + ww * 0.85, y - h * 0.42, w * 0.045)
        fill_stroke(cr, GOLD, w * 0.015, alpha=alpha)
        if label and open_amt < 0.3:
            fs = font_size or w * 0.2
            cr.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            cr.set_font_size(fs)
            lines = label.split('\n')
            for i, ln in enumerate(lines):
                ext = cr.text_extents(ln)
                tx = x + ww / 2 - ext.width / 2 - ext.x_bearing
                ty = top + h * 0.38 + i * fs * 1.15
                cr.move_to(tx, ty)
                setc(cr, hexc('1a120b'), alpha)
                cr.show_text(ln)
        cr.restore()
    shape()
    cr.set_line_width(max(2, w * 0.05))
    setc(cr, INK, alpha)
    cr.stroke()


def text(cr, s, x, y, size, color=WHITE, align='center', weight='bold', outline=None, alpha=1.0,
         font='DejaVu Sans'):
    cr.select_font_face(font, cairo.FONT_SLANT_NORMAL,
                        cairo.FONT_WEIGHT_BOLD if weight == 'bold' else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)
    ext = cr.text_extents(s)
    if align == 'center':
        tx = x - ext.width / 2 - ext.x_bearing
    elif align == 'right':
        tx = x - ext.width - ext.x_bearing
    else:
        tx = x
    if outline:
        cr.move_to(tx, y)
        cr.text_path(s)
        cr.set_line_width(size * 0.16)
        cr.set_line_join(cairo.LINE_JOIN_ROUND)
        setc(cr, outline, alpha)
        cr.stroke()
    cr.move_to(tx, y)
    setc(cr, color, alpha)
    cr.show_text(s)
    return ext
