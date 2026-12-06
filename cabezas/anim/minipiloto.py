"""CABEZAS - Minipiloto (sin voces). Renderiza vídeo 1920x1080 30fps + audio sintetizado.

Uso: python3 minipiloto.py [salida.mp4] [--preview SEG]  (preview = renderiza un solo frame en SEG)
"""
import math, os, sys, random, subprocess, wave
import numpy as np
import cairo
sys.path.insert(0, os.path.dirname(__file__))
from cab import *

W, H, FPS = 1920, 1080, 30
DUR = 45.0
HERE = os.path.dirname(os.path.abspath(__file__))


# ------------------------------------------------------------------ utilidades de tiempo
def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def seg(t, a, b):
    return clamp((t - a) / (b - a)) if b > a else float(t >= a)


def ease(x):
    return x * x * (3 - 2 * x)


def ease_out(x):
    return 1 - (1 - x) ** 3


def ease_out_back(x, s=1.7):
    x -= 1
    return x * x * ((s + 1) * x + s) + 1


def lerp(a, b, x):
    return a + (b - a) * x


def keyframes(t, keys, fn=ease):
    """keys: [(tiempo, valor_o_tupla), ...] -> interpolación suavizada."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            x = fn(seg(t, t0, t1))
            if isinstance(v0, tuple):
                return tuple(lerp(a, b, x) for a, b in zip(v0, v1))
            return lerp(v0, v1, x)
    return keys[-1][1]


def pulse(t, at, width=0.14):
    """Pulso triangular (para parpadeos)."""
    d = abs(t - at)
    return clamp(1 - d / (width / 2))


def shake(t, amt, freq=31.0, seed=0):
    return (math.sin(t * freq + seed) * amt + math.sin(t * freq * 1.7 + seed * 3) * amt * 0.5,
            math.cos(t * freq * 1.3 + seed) * amt + math.sin(t * freq * 2.1 + seed) * amt * 0.4)


# ------------------------------------------------------------------ mundo
MATHEO = (0.0, -125.0, 125.0)       # x, y, r (mundo); suelo en y=0
OR_POS = (1450.0, -118.0, 118.0)

rnd = random.Random(7)
DUST = [(rnd.uniform(-3000, 4000), rnd.uniform(-1800, 200), rnd.uniform(1, 3.2), rnd.uniform(0, 6.28)) for _ in range(170)]
GIANTS = [  # (x, y, r, color, fase) - capa lejana (parallax 0.25)
    (-760, -330, 380, hexc('3a3454'), 0.0),
    (260, -520, 250, hexc('3f3859'), 1.3),
    (1150, -300, 430, hexc('363150'), 2.1),
    (2050, -480, 300, hexc('3d3657'), 0.7),
    (-1700, -430, 300, hexc('3b3555'), 2.9),
]
HILLS = [(x, rnd.uniform(160, 320)) for x in range(-3200, 4400, 380)]
PEBBLES = [(rnd.uniform(-2600, 3800), rnd.uniform(15, 260), rnd.uniform(8, 26)) for _ in range(70)]


def camera_at(t):
    """(cx, cy, zoom) en el tiempo t."""
    if t < 14.0:
        c = (0.0, -125.0, 1.85)
        c = keyframes(t, [(6.0, (0.0, -110.0, 2.05)), (14.0, (0.0, -125.0, 1.85))])
    elif t < 22.0:
        c = keyframes(t, [(14.0, (0.0, -125.0, 1.85)), (15.6, (0.0, -260.0, 0.95)), (22.0, (0.0, -240.0, 1.05))])
    elif t < 26.0:
        c = keyframes(t, [(22.0, (0.0, -240.0, 1.05)), (22.25, (0.0, -125.0, 1.75)), (26.0, (0.0, -125.0, 1.9))], fn=ease_out)
    elif t < 33.0:
        c = keyframes(t, [(26.0, (0.0, -125.0, 1.6)), (28.8, (0.0, -125.0, 1.6)),
                          (31.0, (OR_POS[0], -230.0, 1.35)), (33.0, (OR_POS[0], -220.0, 1.42))])
    elif t < 35.0:
        c = keyframes(t, [(33.0, (0.0, -125.0, 1.95)), (35.0, (0.0, -125.0, 2.1))])
    elif t < 37.0:
        c = keyframes(t, [(35.0, (OR_POS[0] / 2, -230.0, 0.78)), (37.0, (OR_POS[0] / 2, -230.0, 0.82))])
    else:
        c = keyframes(t, [(37.0, (OR_POS[0], -230.0, 1.2)), (38.6, (OR_POS[0] + 60, -250.0, 1.38))])
    cx, cy, z = c
    # sacudidas
    s = 0.0
    if 6.0 <= t < 10.5:
        s = 3.0
    if 22.0 <= t < 25.5:
        s = 14.0 * (1 - 0.6 * seg(t, 22.0, 25.5))
    if 31.5 <= t < 32.0:
        s = 8.0 * (1 - seg(t, 31.5, 32.0))
    if s:
        dx, dy = shake(t, s / z)
        cx += dx
        cy += dy
    return cx, cy, z


def apply_cam(cr, cam, p=1.0):
    cx, cy, z = cam
    zp = 1 + (z - 1) * p
    cr.translate(W / 2, H * 0.58)
    cr.scale(zp, zp)
    cr.translate(-cx * p, -cy * p)


def draw_background(cr, t, cam, green=0.0, flash_red=0.0):
    # cielo
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.07, 0.06, 0.11)
    g.add_color_stop_rgb(0.6, 0.13, 0.11, 0.19)
    g.add_color_stop_rgb(1, 0.17, 0.14, 0.24)
    cr.set_source(g)
    cr.paint()
    # polvo flotante
    cr.save()
    apply_cam(cr, cam, 0.12)
    for (x, y, r, ph) in DUST:
        yy = y - (t * 12 + ph * 50) % 2000 + 1000
        a = 0.25 + 0.25 * math.sin(t * 1.3 + ph)
        circle(cr, x + math.sin(t * 0.4 + ph) * 20, yy, r)
        cr.set_source_rgba(0.75, 0.72, 0.95, a)
        cr.fill()
    cr.restore()
    # esferas gigantes con caras dormidas
    cr.save()
    apply_cam(cr, cam, 0.25)
    for (x, y, r, col, ph) in GIANTS:
        by = y + math.sin(t * 0.35 + ph) * 25
        shaded_ball(cr, x, by, r, col, darken(col, 0.35), lw=r * 0.02, ink=hexc('1a1726'))
        cr.set_line_width(r * 0.035)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.set_source_rgba(0.1, 0.09, 0.16, 0.9)
        open_eye = pulse((t + ph * 7) % 17, 8.5, 1.2)  # muy de vez en cuando abren un ojo
        for side in (-1, 1):
            ex, ey = x + side * r * 0.35, by - r * 0.1
            if side == 1 and open_eye > 0.05:
                ellipse(cr, ex, ey, r * 0.08, r * 0.08 * open_eye)
                cr.set_source_rgba(0.9, 0.85, 0.5, 0.6 * open_eye)
                cr.fill()
                cr.set_source_rgba(0.1, 0.09, 0.16, 0.9)
            else:
                cr.arc(ex, ey, r * 0.12, 0.15 * math.pi, 0.85 * math.pi)
                cr.stroke()
        cr.move_to(x - r * 0.15, by + r * 0.38)
        cr.line_to(x + r * 0.15, by + r * 0.38)
        cr.stroke()
    cr.restore()
    # colinas redondeadas
    cr.save()
    apply_cam(cr, cam, 0.55)
    for (x, hgt) in HILLS:
        circle(cr, x, 40 + hgt * 0.6, hgt)
        cr.set_source_rgb(0.12, 0.1, 0.17)
        cr.fill()
    cr.restore()
    # suelo
    cr.save()
    apply_cam(cr, cam, 1.0)
    g = cairo.LinearGradient(0, 0, 0, 900)
    g.add_color_stop_rgb(0, 0.2, 0.19, 0.25)
    g.add_color_stop_rgb(1, 0.08, 0.08, 0.11)
    cr.rectangle(-6000, 0, 14000, 3000)
    cr.set_source(g)
    cr.fill()
    cr.set_line_width(4)
    cr.set_source_rgba(0.35, 0.33, 0.45, 0.8)
    cr.move_to(-6000, 0)
    cr.line_to(8000, 0)
    cr.stroke()
    for (x, y, r) in PEBBLES:
        shaded_ball(cr, x, y, r, hexc('3b3849'), hexc('24222e'), lw=2.5, ink=hexc('15141c'))
    cr.restore()
    # niebla
    g = cairo.LinearGradient(0, H * 0.35, 0, H * 0.75)
    g.add_color_stop_rgba(0, 0.5, 0.45, 0.7, 0)
    g.add_color_stop_rgba(0.6, 0.5, 0.45, 0.7, 0.08)
    g.add_color_stop_rgba(1, 0.5, 0.45, 0.7, 0)
    cr.rectangle(0, 0, W, H)
    cr.set_source(g)
    cr.fill()


def world_to_screen(cam, x, y):
    cx, cy, z = cam
    return W / 2 + (x - cx) * z, H * 0.58 + (y - cy) * z


# ------------------------------------------------------------------ estados de personajes
def matheo_state(t):
    s = dict(eye='normal', mth='sad', look=(0, 0), anger=0.0, blink=0.0, sx=1.0, sy=1.0,
             open_amt=1.0, sweating=False)
    dx = dy = 0.0
    if t < 9.0:
        s.update(eye='squeeze', mth='scream', anger=1.0, open_amt=0.45 + 0.12 * math.sin(t * 9))
        dx, dy = shake(t, 3.0, 40)
    elif t < 10.6:
        s.update(eye='angry', mth='scream', anger=1.0, open_amt=0.7 + 0.1 * math.sin(t * 11), look=(0, 0))
        s['blink'] = 1 - seg(t, 9.0, 9.15)
        dx, dy = shake(t, 3.5, 40)
    elif t < 13.0:
        s.update(eye='surprised', mth='o', anger=1 - ease(seg(t, 10.8, 12.8)))
        s['sy'] = 1 + 0.06 * math.exp(-(t - 10.6) * 6) * math.sin((t - 10.6) * 30)
    elif t < 14.0:
        s.update(eye='normal', mth='flat')
        s['blink'] = max(pulse(t, 13.2), pulse(t, 13.55))
    elif t < 22.0:
        s.update(eye='normal', mth='sad')
        s['look'] = keyframes(t, [(14.0, (0.0, 0.0)), (14.4, (0.0, 1.0)), (15.6, (0.0, 1.0)), (15.9, (-1.0, 0.2)),
                                   (16.6, (-1.0, 0.2)), (16.9, (1.0, 0.2)), (17.6, (1.0, 0.2)), (17.9, (0.0, 1.0)),
                                   (18.0, (0.0, 0.3)), (20.5, (0.0, 0.0))])
        if t >= 15.6:
            s['eye'] = 'worried'
        if 18.0 <= t < 19.6:  # intenta moverse: saltitos
            ph = (t - 18.0) / 0.4
            k = ph % 1.0
            dy = -abs(math.sin(math.pi * k)) * 55
            sq = math.exp(-k * 9) * 0.18 if k < 0.5 else 0
            s['sx'], s['sy'] = 1 + sq, 1 - sq
            s['mth'] = 'wavy'
        if t >= 19.6:
            s['sweating'] = True
            s['mth'] = 'wavy'
        if t >= 20.6:
            s['eye'] = 'scared'
            dx, dy = shake(t, 2.5 * seg(t, 20.6, 22.0), 50)
            s['blink'] = pulse(t, 21.0)
    elif t < 26.0:
        s.update(eye='scared', mth='scream', sweating=True)
        s['open_amt'] = 0.5 + 0.55 * ease_out(seg(t, 22.0, 22.25)) + 0.06 * math.sin(t * 25)
        s['sx'], s['sy'] = 0.94, 1.1
        if t > 25.2:
            s['open_amt'] = lerp(1.05, 0.35, seg(t, 25.2, 26.0))
            s['eye'] = 'closed'
            s['sx'], s['sy'] = lerp(0.94, 1.0, seg(t, 25.2, 26)), lerp(1.1, 1.0, seg(t, 25.2, 26))
        dx, dy = shake(t, 6.0 * (1 - seg(t, 24.5, 25.5)), 45)
    elif t < 33.0:
        if t < 27.6:
            s.update(eye='closed', mth='open', open_amt=0.4)
            p = math.sin(t * 7)
            s['sx'], s['sy'] = 1 - 0.025 * p, 1 + 0.025 * p
        else:
            s.update(eye='surprised', mth='o', look=keyframes(t, [(27.6, (0.0, 0.0)), (28.0, (1.0, -0.1))]))
            s['blink'] = 1 - seg(t, 27.6, 27.75)
    elif t < 37.0:
        s.update(eye='surprised', mth='scream', look=(1.0, -0.1))
        s['open_amt'] = 0.15 + 0.45 * ease_out_back(seg(t, 33.2, 33.7))
        s['blink'] = max(pulse(t, 34.2), pulse(t, 34.45), pulse(t, 35.8))
        s['sy'] = 1 + 0.08 * math.exp(-max(0, t - 33.2) * 5) * math.sin(max(0, t - 33.2) * 25)
    else:
        s.update(eye='scared', mth='scream', look=(1.0, -0.3), open_amt=0.5, sweating=True)
    return s, dx, dy


def or_state(t):
    x, y, r = OR_POS
    bob = math.sin(t * 2.2) * 4
    s = dict(mth='smirk', look=(0.6, -0.7), glow=0.6, open_amt=1.0)
    hand = (x + 175, y - 190 + bob)
    if t >= 31.4:
        s['look'] = keyframes(t, [(31.4, (0.6, -0.7)), (31.7, (-1.0, 0.0))])
        s['mth'] = 'grin'
        s['glow'] = 1.0
    if t >= 37.0:
        s['look'] = keyframes(t, [(37.0, (-1.0, 0.0)), (37.4, (0.4, -1.0))])
        hand = keyframes(t, [(37.0, hand), (37.8, (x + 140, y - 330 + bob))], fn=ease_out_back)
        s['mth'] = 'grin'
    return s, (x, y + bob, r), hand


# ------------------------------------------------------------------ efectos
def steam(cr, t, x, y, r, amount):
    if amount <= 0:
        return
    for i in range(10):
        ph = (t * 0.9 + i / 10.0) % 1.0
        px = x + math.sin(i * 2.7 + t) * r * 0.5 + (i % 2 * 2 - 1) * r * 0.3 * ph
        py = y - r * 0.9 - ph * r * 1.4
        circle(cr, px, py, r * (0.08 + 0.18 * ph))
        cr.set_source_rgba(0.95, 0.9, 0.95, 0.5 * (1 - ph) * amount)
        cr.fill()


def speed_lines(cr, t, sx, sy, amt):
    if amt <= 0:
        return
    rr = random.Random(int(t * 12))
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(46):
        a = rr.uniform(0, 2 * math.pi)
        r0 = rr.uniform(330, 520)
        r1 = r0 + rr.uniform(250, 700)
        cr.move_to(sx + math.cos(a) * r0, sy + math.sin(a) * r0)
        cr.line_to(sx + math.cos(a) * r1, sy + math.sin(a) * r1)
        cr.set_line_width(rr.uniform(3, 9))
        cr.set_source_rgba(1, 1, 1, 0.35 * amt)
        cr.stroke()


def gem_light(cr, gx, gy, intensity, radius):
    if intensity <= 0:
        return
    cr.save()
    cr.set_operator(cairo.OPERATOR_ADD)
    g = cairo.RadialGradient(gx, gy, 0, gx, gy, radius)
    g.add_color_stop_rgba(0, 0.25, 1.0, 0.45, 0.42 * intensity)
    g.add_color_stop_rgba(0.35, 0.1, 0.7, 0.3, 0.16 * intensity)
    g.add_color_stop_rgba(1, 0.0, 0.3, 0.1, 0.0)
    cr.set_source(g)
    cr.paint()
    cr.restore()


def gem_rays(cr, t, gx, gy, s, intensity):
    if intensity <= 0:
        return
    cr.save()
    cr.set_operator(cairo.OPERATOR_ADD)
    for i in range(12):
        a = t * 0.4 + i * math.pi / 6
        L = s * (5 + 2 * math.sin(t * 3 + i))
        cr.move_to(gx, gy)
        cr.line_to(gx + math.cos(a - 0.06) * L, gy + math.sin(a - 0.06) * L)
        cr.line_to(gx + math.cos(a + 0.06) * L, gy + math.sin(a + 0.06) * L)
        cr.close_path()
        cr.set_source_rgba(0.4, 1, 0.55, 0.12 * intensity)
        cr.fill()
    cr.restore()


def vignette(cr, amt=0.55):
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.95)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0, amt)
    cr.set_source(g)
    cr.paint()


def bubble(cr, x, y, s, char, alpha):
    if alpha <= 0:
        return
    circle(cr, x, y, s)
    fill_stroke(cr, WHITE, s * 0.08, alpha=alpha)
    poly(cr, [(x - s * 0.5, y + s * 0.7), (x - s * 0.95, y + s * 1.35), (x - s * 0.05, y + s * 0.92)])
    setc(cr, WHITE, alpha)
    cr.fill()
    text(cr, char, x, y + s * 0.42, s * 1.2, INK, alpha=alpha)


# ------------------------------------------------------------------ escenas
def title_card(cr, t, a=0.0, b=6.0, sub='Minipiloto'):
    cr.set_source_rgb(0.04, 0.035, 0.06)
    cr.paint()
    lt = t - a
    word = 'CABEZAS'
    size = 190
    cr.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(size)
    total = cr.text_extents(word).x_advance
    x = W / 2 - total / 2
    fade = 1 - seg(t, b - 0.7, b)
    beat = 1 + 0.035 * (pulse(lt, 0.6, 0.25) + pulse(lt, 1.05, 0.25) + pulse(lt, 3.6, 0.25) + pulse(lt, 4.05, 0.25))
    for i, ch in enumerate(word):
        adv = cr.text_extents(ch).x_advance
        appear = seg(lt, 1.0 + i * 0.22, 1.0 + i * 0.22 + 0.35)
        if appear > 0:
            k = ease_out_back(appear) * beat
            cx = x + adv / 2
            cy = H / 2 + 40
            cr.save()
            cr.translate(cx, cy - size * 0.35)
            cr.scale(k, k)
            cr.translate(-cx, -(cy - size * 0.35))
            text(cr, ch, cx, cy, size, WHITE if ch != 'Z' else hexc('ff3b47'), outline=hexc('ff3b47') if ch != 'Z' else WHITE,
                 alpha=fade * min(1, appear * 2))
            cr.restore()
        x += adv
    sa = seg(lt, 3.1, 3.8) * fade
    text(cr, sub, W / 2, H / 2 + 150, 46, hexc('c9c7d9'), weight='normal', alpha=sa)
    # cabecita que asoma
    pk = ease_out_back(seg(lt, 3.6, 4.2)) * fade
    if pk > 0:
        matheo_head(cr, W / 2 + total / 2 + 70, H / 2 - 30 + (1 - pk) * 60, 55, 'normal', 'sad',
                    look=(-1, 0), alpha=pk, blink=pulse(lt, 4.8))


def end_card(cr, t, a):
    lt = t - a
    cr.set_source_rgb(0.04, 0.035, 0.06)
    cr.paint()
    al = seg(lt, 0.6, 1.4)
    text(cr, 'CONTINUARÁ…', W / 2, H / 2 - 20, 92, WHITE, alpha=al)
    al2 = seg(lt, 2.0, 2.8)
    text(cr, 'CABEZAS', W / 2, H / 2 + 90, 44, hexc('ff3b47'), alpha=al2)
    text(cr, 'Parte 1: «La Gema Roja» · próximamente', W / 2, H / 2 + 150, 32, hexc('c9c7d9'), weight='normal', alpha=al2)
    # gema que late
    gem(cr, W / 2, H / 2 + 270, 34 * al2 + 0.01, 'red', t=t, alpha=al2)


def render_frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(surf)
    if t < 6.0:
        title_card(cr, t)
        return surf
    if t >= 38.9:
        end_card(cr, t, 38.9)
        flash = 1 - seg(t, 38.9, 39.5)
        if flash > 0:
            cr.set_source_rgba(0.85, 1, 0.9, flash)
            cr.paint()
        return surf

    cam = camera_at(t)
    draw_background(cr, t, cam)
    mx, my, mr = MATHEO
    ms, mdx, mdy = matheo_state(t)
    ors, (ox, oy, orr), hand = or_state(t)

    # brillo de la gema (intensidad global)
    g_int = 0.0
    if t >= 26.0:
        g_int = 0.35 + 0.25 * math.sin(t * 2.5) * 0 + 0.4 * seg(t, 26.0, 28.0) + 0.4 * seg(t, 30.0, 31.5)
    if t >= 37.0:
        g_int += 2.5 * seg(t, 37.4, 38.9) ** 2

    cr.save()
    apply_cam(cr, cam, 1.0)
    # sombras
    hop = -mdy if mdy < 0 else 0
    ground_shadow(cr, mx, 2, mr * (1 - hop / 400), alpha=0.45)
    ground_shadow(cr, ox, 2, orr, alpha=0.45)
    # OR + gema
    gx, gy = hand[0] + 18, hand[1] - 60
    if g_int > 0:
        gem_rays(cr, t, gx, gy, 40, min(1.5, g_int))
    or_head(cr, ox, oy, orr, ors['mth'], ors['look'], glow=ors['glow'], arm=hand)
    gem(cr, gx, gy, 48, 'green', t=t)
    # Matheo
    steam(cr, t, mx + mdx, my + mdy, mr, ms['anger'] * (1 - seg(t, 10.6, 11.5)) if t < 11.5 else 0)
    matheo_head(cr, mx + mdx, my + mdy, mr, ms['eye'], ms['mth'], ms['look'], ms['anger'], ms['blink'],
                sx=ms['sx'], sy=ms['sy'], open_amt=ms['open_amt'], sweating=ms['sweating'])
    cr.restore()

    # «?» al darse cuenta
    qa = seg(t, 10.7, 10.9) * (1 - seg(t, 12.6, 13.0))
    if qa > 0:
        sx_, sy_ = world_to_screen(cam, mx + mr * 0.95, my - mr * 1.05)
        bubble(cr, sx_, sy_ - ease_out_back(seg(t, 10.7, 11.0)) * 20, 52, '?', qa)
    # «!» al ver a OR
    ea = seg(t, 33.1, 33.3) * (1 - seg(t, 34.8, 35.0))
    if ea > 0:
        sx_, sy_ = world_to_screen(cam, mx + mr * 0.95, my - mr * 1.05)
        bubble(cr, sx_, sy_, 58, '!', ea)

    # luz verde sobre la escena
    if g_int > 0:
        sgx, sgy = world_to_screen(cam, gx, gy)
        gem_light(cr, sgx, sgy, min(1.6, g_int), 900 * cam[2] + 400)
    # líneas del grito
    if 22.0 <= t < 25.6:
        sx_, sy_ = world_to_screen(cam, mx, my)
        speed_lines(cr, t, sx_, sy_, 1 - seg(t, 24.8, 25.6))
    # destello del grito
    fl = pulse(t, 22.08, 0.2)
    if fl > 0:
        cr.set_source_rgba(1, 1, 1, 0.5 * fl)
        cr.paint()
    vignette(cr, 0.6)
    # fundido de entrada
    fi = 1 - seg(t, 6.0, 7.2)
    if fi > 0:
        cr.set_source_rgba(0.04, 0.035, 0.06, fi)
        cr.paint()
    # cortes duros: blanco final
    if t >= 38.3:
        cr.set_source_rgba(0.85, 1, 0.9, seg(t, 38.3, 38.9))
        cr.paint()
    return surf


# ------------------------------------------------------------------ audio
SR = 44100


def build_audio():
    """Devuelve (L, R) en float, sin normalizar."""
    n = int(DUR * SR)
    L = np.zeros(n)
    R = np.zeros(n)
    tt = np.arange(n) / SR
    rng = np.random.default_rng(1)

    def add(sig, at, pan=0.0, gain=1.0):
        i = int(at * SR)
        sig = sig[: max(0, n - i)]
        L[i:i + len(sig)] += sig * gain * (1 - max(0, pan))
        R[i:i + len(sig)] += sig * gain * (1 + min(0, pan))

    def env(length, a=0.01, d=0.3):
        m = int(length * SR)
        x = np.arange(m) / SR
        e = np.minimum(1, x / max(a, 1e-4)) * np.exp(-x / d)
        return x, e

    def thump(at, g=1.0):
        x, e = env(0.5, 0.004, 0.09)
        f = 55 + 60 * np.exp(-x * 30)
        add(np.sin(2 * np.pi * np.cumsum(f) / SR) * e, at, gain=0.9 * g)

    def blip(at, f=660, g=0.25):
        x, e = env(0.25, 0.002, 0.06)
        add(np.sin(2 * np.pi * f * x) * e * (1 + 0.5 * np.sin(2 * np.pi * f * 2 * x)), at, gain=g)

    def bell(at, f=880, g=0.3, d=1.2):
        x, e = env(d * 3, 0.002, d)
        s = sum(np.sin(2 * np.pi * f * k * x) / k ** 1.5 for k in (1, 2.01, 3.03, 4.2))
        add(s * e, at, gain=g)

    def noise_sweep(at, length, f0, f1, g=0.3):
        m = int(length * SR)
        x = np.arange(m) / SR
        w = rng.standard_normal(m)
        out = np.zeros(m)
        y = 0.0
        fc = f0 * (f1 / f0) ** (x / length)
        a = 1 - np.exp(-2 * np.pi * fc / SR)
        for i in range(m):
            y += a[i] * (w[i] - y)
            out[i] = y
        e = np.sin(np.pi * x / length) ** 1.5
        add(out * e * 3, at, gain=g)

    def boing(at, g=0.25):
        x, e = env(0.3, 0.003, 0.12)
        f = 180 + 420 * (1 - np.exp(-x * 25))
        add(np.sin(2 * np.pi * np.cumsum(f) / SR) * e, at, gain=g)

    def plip(at, g=0.3):
        x, e = env(0.2, 0.001, 0.05)
        f = 1500 - 900 * x / 0.2
        add(np.sin(2 * np.pi * np.cumsum(f) / SR) * e, at, gain=g)

    # --- título
    for b in (0.6, 1.05, 3.6, 4.05):
        thump(b)
    for i in range(7):
        blip(1.0 + i * 0.22, 520 + i * 70, 0.18)
    bell(3.7, 1046, 0.12, 0.9)

    # --- drone de ambiente (6-38.9)
    a0, a1 = int(6.0 * SR), int(38.9 * SR)
    x = tt[a0:a1]
    fade = np.minimum(1, (x - 6.0) / 2.0) * np.minimum(1, (38.9 - x) / 0.3)
    drone = (np.sin(2 * np.pi * 55 * x) * 0.5 + np.sin(2 * np.pi * 82.4 * x + np.sin(x * 0.7)) * 0.3
             + np.sin(2 * np.pi * 110.3 * x) * 0.12) * (0.75 + 0.25 * np.sin(x * 0.5))
    L[a0:a1] += drone * fade * 0.16
    R[a0:a1] += np.roll(drone, 300) * fade * 0.16
    # viento
    wn = rng.standard_normal(a1 - a0)
    k = np.ones(400) / 400
    wn = np.convolve(wn, k, mode='same') * 6
    L[a0:a1] += wn * fade * 0.05 * (0.6 + 0.4 * np.sin(x * 0.31))
    R[a0:a1] += np.roll(wn, 5000) * fade * 0.05 * (0.6 + 0.4 * np.cos(x * 0.27))

    # --- furia (6-10.6): gruñido grave con trémolo
    b0, b1 = int(6.3 * SR), int(10.6 * SR)
    x = tt[b0:b1] - 6.3
    saw = 2 * ((70 * x) % 1) - 1
    saw2 = 2 * ((70.7 * x) % 1) - 1
    growl = np.convolve((saw + saw2) * 0.5, np.ones(30) / 30, mode='same')
    e = np.minimum(1, x / 1.0) * (0.7 + 0.3 * np.sin(2 * np.pi * 7 * x))
    e *= np.minimum(1, (4.3 - x) / 0.15)
    L[b0:b1] += growl * e * 0.2
    R[b0:b1] += growl * e * 0.2
    thump(9.0, 0.7)
    # --- se da cuenta
    bell(10.65, 1318, 0.22, 0.7)
    noise_sweep(10.8, 2.0, 4000, 300, 0.15)
    for b in (13.2, 13.55):
        blip(b, 1800, 0.06)
    # --- se mira / zoom
    noise_sweep(14.0, 1.6, 300, 2500, 0.12)
    for i in range(4):
        boing(18.0 + i * 0.4, 0.22)
    plip(19.6, 0.3)
    # tensión ascendente
    c0, c1 = int(20.4 * SR), int(22.0 * SR)
    x = tt[c0:c1] - 20.4
    f = 200 * 2 ** (x * 1.6)
    ten = np.sin(2 * np.pi * np.cumsum(f) / SR) * (x / 1.6) ** 2
    L[c0:c1] += ten * 0.18
    R[c0:c1] += ten * 0.18
    # --- golpe del grito (espacio para el grito de Loquendo)
    x, e = env(4.0, 0.005, 1.3)
    hit = np.zeros(len(x))
    for f0 in (55, 58.3, 82.4, 110, 116.5, 164.8):
        hit += 2 * ((f0 * x) % 1) - 1
    hit = np.convolve(hit / 6, np.ones(12) / 12, mode='same')
    add(hit * e, 22.0, gain=0.42)
    noise_sweep(22.0, 0.6, 6000, 800, 0.35)
    thump(22.0, 1.2)
    # jadeo / calma
    for b in (26.1, 26.55, 27.0):
        noise_sweep(b, 0.35, 900, 600, 0.07)
    # --- brillo verde: destellos + coro
    rr = random.Random(4)
    for i in range(26):
        at = 26.2 + i * 0.45 + rr.uniform(-0.1, 0.1)
        blip(at, rr.choice([1568, 1760, 2093, 2349, 2637]), 0.05)
    d0, d1 = int(27.5 * SR), int(38.9 * SR)
    x = tt[d0:d1] - 27.5
    choir = np.zeros(len(x))
    for fr in (261.6, 329.6, 392.0, 493.9):
        choir += np.sin(2 * np.pi * fr * x + 0.3 * np.sin(2 * np.pi * 5 * x))
    sw = np.minimum(1, x / 3.5) * (1 + 0.8 * np.clip((x - 2.5) / 1.5, 0, 1)) * np.minimum(1, (11.4 - x) / 0.2)
    L[d0:d1] += choir * sw * 0.035
    R[d0:d1] += choir * sw * 0.035
    # revelación de OR: acorde malvado
    x, e = env(3.0, 0.01, 1.0)
    evil = sum(np.sin(2 * np.pi * f0 * x) for f0 in (73.4, 87.3, 103.8, 146.8))
    add(evil * e, 31.5, gain=0.18)
    thump(31.5, 1.0)
    # «!» de Matheo
    blip(33.15, 1200, 0.25)
    boing(33.2, 0.25)
    # subida final y golpe
    e0, e1 = int(37.0 * SR), int(38.9 * SR)
    x = tt[e0:e1] - 37.0
    rs = rng.standard_normal(len(x)) * (x / 1.9) ** 3
    L[e0:e1] += rs * 0.25
    R[e0:e1] += rs * 0.25
    f = 220 * 2 ** (x * 1.5)
    up = np.sin(2 * np.pi * np.cumsum(f) / SR) * (x / 1.9) ** 2
    L[e0:e1] += up * 0.15
    R[e0:e1] += up * 0.15
    thump(38.9, 1.3)
    bell(38.9, 523, 0.25, 2.0)
    # final: latido suave
    for b in (40.5, 40.95, 42.5, 42.95):
        thump(b, 0.6)
    bell(41.0, 784, 0.1, 1.5)

    return L, R


def make_audio(path):
    L, R = build_audio()
    n = len(L)
    tt = np.arange(n) / SR
    # mezcla final
    st = np.stack([L, R], 1)
    st /= max(1.0, np.abs(st).max() / 0.9)
    fo = np.minimum(1, (DUR - tt) / 1.0)[:, None]
    st *= fo
    pcm = (st * 32767).astype(np.int16)
    with wave.open(path, 'wb') as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


# ------------------------------------------------------------------ main
def main():
    args = sys.argv[1:]
    if '--preview' in args:
        i = args.index('--preview')
        times = [float(v) for v in args[i + 1].split(',')]
        out = args[i + 2] if len(args) > i + 2 else '/tmp/preview'
        for tv in times:
            render_frame(tv).write_to_png(f'{out}_{tv:05.1f}.png')
        return
    out = args[0] if args else os.path.join(HERE, '..', 'video', 'CABEZAS_minipiloto.mp4')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    wav = out.replace('.mp4', '.wav')
    make_audio(wav)
    nframes = int(DUR * FPS)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out],
                          stdin=subprocess.PIPE)
    for f in range(nframes):
        surf = render_frame(f / FPS)
        ff.stdin.write(bytes(surf.get_data()))
        if f % 150 == 0:
            print(f'frame {f}/{nframes}', flush=True)
    ff.stdin.close()
    ff.wait()
    print('listo:', out)


if __name__ == '__main__':
    main()
