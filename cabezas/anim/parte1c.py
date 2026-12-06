"""CABEZAS - Parte 1 «La Gema Roja», tercer tramo (escenas 11-15).

Va pegado a continuación del avance 3, que termina en negro: este tramo arranca desde negro.

Uso:
  python3 parte1c.py                       -> lista de escenas y tiempos
  python3 parte1c.py render [salida.mp4]
  python3 parte1c.py preview T1,T2,... prefijo
"""
import math, os, sys, random
import numpy as np
import cairo
sys.path.insert(0, os.path.dirname(__file__))
from cab import *
from engine import *
from minipiloto import clamp, seg, ease, ease_out, ease_out_back, lerp, keyframes, pulse, shake, vignette, bubble, gem_light
from parte1 import hop, OR_R

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = []
M_R = 105.0
AG_H = 470.0
GREEN_L = hexc('6dff8e')
WARN = hexc('ffcc1a')


def warn_sign(cr, x, y, s, alpha=1.0):
    poly(cr, [(x, y - s * 0.55), (x + s * 0.6, y + s * 0.45), (x - s * 0.6, y + s * 0.45)])
    fill_stroke(cr, WARN, s * 0.08, alpha=alpha)
    text(cr, '!', x, y + s * 0.36, s * 0.7, INK, alpha=alpha)


def puffs(cr, x, y, t, t0, n=3, alpha=1.0):
    """Nubecitas de tos."""
    for i in range(n):
        k = (t - t0 - i * 0.12)
        if 0 <= k < 0.8:
            circle(cr, x + k * 120 + i * 10, y - k * 40 + (i - 1) * 18, 14 + k * 30)
            cr.set_source_rgba(0.85, 1, 0.88, 0.7 * (1 - k / 0.8) * alpha)
            cr.fill()


# ====================================================================== FONDOS
def room_bg(cr, t, cam, win_break=-1.0):
    """Cuarto de Matheo, de noche. win_break = momento en que se rompe la ventana (o -1)."""
    cr.set_source_rgb(0.08, 0.07, 0.12)
    cr.paint()
    cr.save()
    cam.apply(cr)
    # pared
    g = cairo.LinearGradient(0, -1100, 0, 0)
    g.add_color_stop_rgb(0, 0.33, 0.42, 0.62)
    g.add_color_stop_rgb(1, 0.45, 0.55, 0.74)
    cr.rectangle(-2200, -1500, 4400, 1500)
    cr.set_source(g)
    cr.fill()
    # guarda
    cr.rectangle(-2200, -60, 4400, 60)
    fill_stroke(cr, hexc('e8e2d4'), 4)
    # piso de madera
    cr.rectangle(-2200, 0, 4400, 1200)
    setc(cr, hexc('9a6a43'))
    cr.fill()
    cr.set_line_width(3)
    setc(cr, hexc('7a4f2f'))
    for i in range(-22, 23):
        cr.move_to(i * 100, 0)
        cr.line_to(i * 160, 1200)
    cr.stroke()
    # póster
    rrect(cr, -380, -720, 220, 300, 10)
    fill_stroke(cr, hexc('ffd23a'), 6)
    deco_M(cr, -270, -580, 120)
    # ventana
    wx, wy, ww, wh = -40, -880, 380, 420
    cr.rectangle(wx, wy, ww, wh)
    g = cairo.LinearGradient(0, wy, 0, wy + wh)
    g.add_color_stop_rgb(0, 0.06, 0.07, 0.2)
    g.add_color_stop_rgb(1, 0.18, 0.15, 0.35)
    cr.set_source(g)
    cr.fill()
    circle(cr, wx + 290, wy + 100, 46)
    setc(cr, hexc('fff4c8'))
    cr.fill()
    rr = random.Random(5)
    for _ in range(14):
        circle(cr, wx + rr.uniform(10, ww - 10), wy + rr.uniform(10, wh * 0.7), rr.uniform(1.5, 3.5))
        cr.set_source_rgba(1, 1, 1, 0.8)
        cr.fill()
    broken = win_break >= 0 and t >= win_break
    if not broken:
        cr.rectangle(wx, wy, ww, wh)
        cr.set_source_rgba(0.7, 0.85, 1, 0.12)
        cr.fill()
        cr.set_line_width(10)
        setc(cr, hexc('e8e2d4'))
        cr.move_to(wx + ww / 2, wy)
        cr.line_to(wx + ww / 2, wy + wh)
        cr.move_to(wx, wy + wh / 2)
        cr.line_to(wx + ww, wy + wh / 2)
        cr.stroke()
    else:
        for (ax, ay) in ((0, 0), (ww, 0), (0, wh), (ww, wh)):
            poly(cr, [(wx + ax, wy + ay), (wx + abs(ax - 90), wy + ay), (wx + ax, wy + abs(ay - 110))])
            cr.set_source_rgba(0.75, 0.9, 1, 0.5)
            cr.fill()
    cr.rectangle(wx, wy, ww, wh)
    cr.set_line_width(16)
    setc(cr, hexc('e8e2d4'))
    cr.stroke_preserve()
    cr.set_line_width(4)
    setc(cr, INK)
    cr.stroke()
    # cama
    rrect(cr, 380, -260, 560, 140, 20)
    fill_stroke(cr, hexc('3a6fd8'), 6)
    rrect(cr, 380, -120, 560, 120, 8)
    fill_stroke(cr, hexc('6b3e1f'), 6)
    rrect(cr, 400, -310, 150, 70, 30)
    fill_stroke(cr, WHITE, 5)
    rrect(cr, 900, -430, 50, 430, 10)
    fill_stroke(cr, hexc('6b3e1f'), 6)
    cr.restore()


def placard(cr, x, open_amt, glow=0.0):
    """Placard de dos puertas. (x = borde izquierdo)."""
    w, h = 420, 760
    rrect(cr, x - 14, -h - 14, w + 28, h + 14, 10)
    fill_stroke(cr, hexc('5a341a'), 6)
    cr.rectangle(x, -h, w, h)
    setc(cr, hexc('120d18') if glow <= 0 else mix(hexc('120d18'), hexc('fff3c4'), glow))
    cr.fill()
    for side in (0, 1):
        dw = w / 2 * (1 - open_amt * 0.85)
        dx = x if side == 0 else x + w - dw
        cr.rectangle(dx, -h, dw, h)
        fill_stroke(cr, hexc('a8743f'), 6)
        circle(cr, (dx + dw - 22) if side == 0 else (dx + 22), -h / 2, 10)
        fill_stroke(cr, GOLD, 3)


def mirror(cr, x, draw_reflection=None):
    """Espejo de pie. (x = centro)."""
    cr.save()
    ellipse(cr, x, -440, 170, 290)
    fill_stroke(cr, hexc('cfe6f2'), 16, ink=hexc('6b3e1f'))
    ellipse(cr, x, -440, 162, 282)
    cr.clip()
    if draw_reflection:
        draw_reflection(cr)
    cr.move_to(x - 120, -600)
    cr.line_to(x - 40, -680)
    cr.line_to(x - 10, -680)
    cr.line_to(x - 90, -600)
    cr.close_path()
    cr.set_source_rgba(1, 1, 1, 0.35)
    cr.fill()
    cr.restore()
    poly(cr, [(x - 12, -150), (x - 90, 0), (x - 70, 0), (x, -140), (x + 70, 0), (x + 90, 0), (x + 12, -150)])
    fill_stroke(cr, hexc('6b3e1f'), 5)


def desert_bg(cr, t, cam):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.03, 0.03, 0.1)
    g.add_color_stop_rgb(0.7, 0.13, 0.08, 0.2)
    cr.set_source(g)
    cr.paint()
    rr = random.Random(9)
    for _ in range(120):
        x, y = rr.uniform(0, W), rr.uniform(0, H * 0.6)
        circle(cr, x, y, rr.uniform(1, 2.6))
        cr.set_source_rgba(1, 1, 1, 0.4 + 0.4 * math.sin(t * 2 + x))
        cr.fill()
    circle(cr, W * 0.82, H * 0.16, 60)
    setc(cr, hexc('fff4c8'))
    cr.fill()
    cr.save()
    cam.apply(cr, 0.4)
    cr.move_to(-3000, -150)
    for i in range(30):
        cr.line_to(-3000 + i * 220, -150 - (180 if i % 2 else 60) - (i * 37 % 90))
    cr.line_to(4000, -150)
    cr.line_to(4000, 600)
    cr.line_to(-3000, 600)
    cr.close_path()
    setc(cr, hexc('2a1a30'))
    cr.fill()
    cr.restore()
    cr.save()
    cam.apply(cr)
    cr.rectangle(-4000, 0, 8000, 2000)
    setc(cr, hexc('6b4a3a'))
    cr.fill()
    cr.restore()


def base51(cr, t):
    """Base del Área 51 (en coordenadas de mundo)."""
    # reflectores
    for (bx, ph) in ((-700, 0.0), (900, 1.7)):
        a = -math.pi / 2 + 0.55 * math.sin(t * 0.9 + ph)
        cr.move_to(bx, -560)
        cr.line_to(bx + math.cos(a - 0.12) * 2200, -560 + math.sin(a - 0.12) * 2200)
        cr.line_to(bx + math.cos(a + 0.12) * 2200, -560 + math.sin(a + 0.12) * 2200)
        cr.close_path()
        cr.set_source_rgba(1, 1, 0.8, 0.13)
        cr.fill()
    # edificio
    rrect(cr, -900, -560, 1800, 560, 8)
    fill_stroke(cr, hexc('59606e'), 7)
    for i in range(7):
        cr.rectangle(-860 + i * 250, -520, 170, 30)
        setc(cr, hexc('ffe28a') if (i * 3) % 4 else hexc('3a3f4a'))
        cr.fill()
    for (bx,) in ((-700,), (900,)):
        rrect(cr, bx - 40, -640, 80, 90, 10)
        fill_stroke(cr, hexc('3a3f4a'), 5)
    # puerta con ⚠
    cr.rectangle(-110, -330, 220, 330)
    fill_stroke(cr, hexc('3a3f4a'), 6)
    cr.move_to(0, -330)
    cr.line_to(0, 0)
    cr.set_line_width(4)
    setc(cr, INK)
    cr.stroke()
    warn_sign(cr, 0, -400, 90)
    # cartel
    rrect(cr, 300, -470, 470, 150, 12)
    fill_stroke(cr, hexc('1c1f26'), 7)
    text(cr, 'ÁREA 51', 535, -370, 80, WHITE)
    # alambrado
    cr.set_line_width(3)
    cr.set_source_rgba(0.75, 0.75, 0.8, 0.8)
    for i in range(-30, 31):
        cr.move_to(i * 60, 0)
        cr.line_to(i * 60 + 60, -160)
        cr.move_to(i * 60 + 60, 0)
        cr.line_to(i * 60, -160)
    cr.stroke()
    cr.set_line_width(8)
    setc(cr, hexc('8b919c'))
    for i in range(-6, 7):
        cr.move_to(i * 300, 0)
        cr.line_to(i * 300, -175)
    cr.stroke()


def lab_bg(cr, t, cam, door_d=0.0, door_d_draw=0.0):
    """Sala de la cápsula. door_d_draw 0..1 dibuja la puerta «D» en la pared."""
    cr.set_source_rgb(0.06, 0.07, 0.09)
    cr.paint()
    cr.save()
    cam.apply(cr)
    g = cairo.LinearGradient(0, -1100, 0, 0)
    g.add_color_stop_rgb(0, 0.16, 0.19, 0.24)
    g.add_color_stop_rgb(1, 0.27, 0.31, 0.37)
    cr.rectangle(-2400, -1500, 4800, 1500)
    cr.set_source(g)
    cr.fill()
    cr.set_line_width(4)
    cr.set_source_rgba(0, 0, 0, 0.3)
    for i in range(-12, 13):
        cr.move_to(i * 200, -1500)
        cr.line_to(i * 200, 0)
    cr.stroke()
    # franja de advertencia
    for i in range(-40, 40):
        poly(cr, [(i * 60, -80), (i * 60 + 30, -80), (i * 60 + 60, -40), (i * 60 + 30, -40)])
        setc(cr, WARN if i % 2 else INK)
        cr.fill()
    cr.rectangle(-2400, 0, 4800, 1200)
    setc(cr, hexc('2c3038'))
    cr.fill()
    cr.set_line_width(3)
    cr.set_source_rgba(1, 1, 1, 0.06)
    for i in range(-24, 25):
        cr.move_to(i * 120, 0)
        cr.line_to(i * 200, 1200)
    cr.stroke()
    # paneles con lucecitas
    for px in (-1100, -820):
        rrect(cr, px, -420, 220, 340, 10)
        fill_stroke(cr, hexc('3b4250'), 6)
        for j in range(4):
            for k in range(3):
                on = math.sin(t * 3 + j * 1.7 + k * 2.3 + px) > 0
                circle(cr, px + 50 + k * 60, -370 + j * 60, 12)
                setc(cr, (GREEN_L if (j + k) % 2 else hexc('ff5a5a')) if on else hexc('20242c'))
                cr.fill()
    # puerta de salida (derecha)
    cr.rectangle(1050, -520, 260, 520)
    fill_stroke(cr, hexc('4a5160'), 6)
    warn_sign(cr, 1180, -600, 70)
    # puerta «D»
    if door_d_draw > 0:
        dx, dw, dh = -560, 240, 430
        a = clamp(door_d_draw * 1.5)
        cr.save()
        circle(cr, dx + dw / 2, -dh / 2, 420)
        cr.set_source_rgba(1, 0.15, 0.2, 0.18 * door_d_draw)
        cr.fill()
        cr.restore()
        door(cr, dx, 0, dw, dh, hexc('8a1d2a'), 'D', open_amt=door_d, alpha=a, font_size=130,
             dark=hexc('1a0006'))
    cr.restore()


def capsule(cr, x, t, level=1.0, broken=0.0, inside=None):
    """Cápsula de líquido verde. broken 0..1 (rajaduras -> rota)."""
    w, h, y0 = 300, 560, -70
    # base y tapa
    rrect(cr, x - w / 2 - 30, y0, w + 60, 70, 12)
    fill_stroke(cr, hexc('59606e'), 6)
    rrect(cr, x - w / 2 - 30, y0 - h - 70, w + 60, 70, 12)
    fill_stroke(cr, hexc('59606e'), 6)
    cr.set_line_width(12)
    setc(cr, hexc('3a3f4a'))
    cr.move_to(x, y0 - h - 70)
    cr.line_to(x, -1500)
    cr.stroke()
    if broken < 1:
        # líquido
        lh = h * level
        cr.rectangle(x - w / 2, y0 - lh, w, lh)
        cr.set_source_rgba(0.3, 0.95, 0.5, 0.55)
        cr.fill()
        if inside:
            inside(cr)
        cr.rectangle(x - w / 2, y0 - lh, w, lh)
        cr.set_source_rgba(0.3, 0.95, 0.5, 0.25)
        cr.fill()
        rr = random.Random(2)
        for i in range(14):
            bx = x - w / 2 + 20 + rr.random() * (w - 40)
            by = y0 - ((t * rr.uniform(60, 140) + rr.random() * h) % lh) if lh > 10 else y0
            circle(cr, bx, by, rr.uniform(4, 10))
            cr.set_source_rgba(0.85, 1, 0.9, 0.6)
            cr.fill()
        # vidrio
        cr.rectangle(x - w / 2, y0 - h, w, h)
        cr.set_source_rgba(0.8, 1, 0.95, 0.12)
        cr.fill_preserve()
        cr.set_line_width(6)
        cr.set_source_rgba(0.85, 1, 0.95, 0.8)
        cr.stroke()
        cr.rectangle(x - w / 2 + 30, y0 - h + 30, 26, h - 60)
        cr.set_source_rgba(1, 1, 1, 0.25)
        cr.fill()
        if broken > 0:
            cr.set_line_width(4)
            cr.set_source_rgba(1, 1, 1, 0.9)
            rr = random.Random(7)
            for i in range(int(3 + broken * 8)):
                cx, cy = x + rr.uniform(-w / 3, w / 3), y0 - h * rr.uniform(0.3, 0.7)
                cr.move_to(cx, cy)
                for _ in range(3):
                    cx += rr.uniform(-50, 50)
                    cy += rr.uniform(-50, 50)
                    cr.line_to(cx, cy)
            cr.stroke()
    else:
        # restos de vidrio
        for (sx_, top) in ((-1, 140), (1, 90)):
            poly(cr, [(x + sx_ * w / 2, y0), (x + sx_ * w / 2, y0 - top), (x + sx_ * (w / 2 - 50), y0 - top * 0.4),
                      (x + sx_ * (w / 2 - 80), y0)])
            cr.set_source_rgba(0.8, 1, 0.95, 0.35)
            cr.fill_preserve()
            cr.set_line_width(4)
            cr.set_source_rgba(0.85, 1, 0.95, 0.8)
            cr.stroke()
        for (sx_, top) in ((-1, 110), (1, 150)):
            yb = y0 - h
            poly(cr, [(x + sx_ * w / 2, yb), (x + sx_ * w / 2, yb + top), (x + sx_ * (w / 2 - 60), yb + top * 0.3),
                      (x + sx_ * (w / 2 - 100), yb)])
            cr.set_source_rgba(0.8, 1, 0.95, 0.35)
            cr.fill_preserve()
            cr.set_line_width(4)
            cr.set_source_rgba(0.85, 1, 0.95, 0.8)
            cr.stroke()


def puddle(cr, x, y, rx, ry, alpha=1.0):
    if rx <= 1:
        return
    cr.save()
    cr.translate(x, y)
    cr.scale(1, ry / rx)
    cr.move_to(rx, 0)
    for i in range(1, 25):
        a = i * 2 * math.pi / 24
        rr_ = rx * (1 + 0.1 * math.sin(i * 2.7))
        cr.line_to(math.cos(a) * rr_, math.sin(a) * rr_)
    cr.close_path()
    cr.restore()
    cr.set_source_rgba(0.3, 0.95, 0.5, 0.8 * alpha)
    cr.fill_preserve()
    cr.set_line_width(3)
    cr.set_source_rgba(0.1, 0.5, 0.2, 0.8 * alpha)
    cr.stroke()


def corridor_bg(cr, t, cam):
    cr.set_source_rgb(0.06, 0.07, 0.09)
    cr.paint()
    cr.save()
    cam.apply(cr)
    cr.rectangle(-2400, -1500, 4800, 1500)
    setc(cr, hexc('3d4552'))
    cr.fill()
    cr.rectangle(-2400, -380, 4800, 40)
    setc(cr, hexc('2f8f55'))
    cr.fill()
    for i in range(-6, 7):
        rrect(cr, i * 400 - 60, -980, 120, 30, 10)
        cr.set_source_rgba(1, 1, 0.85, 0.8)
        cr.fill()
    cr.rectangle(-2400, 0, 4800, 1200)
    setc(cr, hexc('22262d'))
    cr.fill()
    cr.move_to(-2400, 0)
    cr.line_to(2400, 0)
    cr.set_line_width(5)
    setc(cr, INK)
    cr.stroke()
    # puerta de la sala (con ⚠)
    cr.rectangle(80, -520, 260, 520)
    fill_stroke(cr, hexc('4a5160'), 6)
    circle(cr, 110, -260, 12)
    fill_stroke(cr, GOLD, 3)
    warn_sign(cr, 210, -400, 90)
    text(cr, 'SALA 7', 210, -560, 40, WHITE)
    cr.restore()


# ====================================================================== 11. EN CASA
PL_X = -1000.0   # placard
MIR_X = 1200.0   # espejo
WIN_BREAK = 15.0
H_LINES = [
    (3.0, 4.6, 'MATHEO', '¡Por fin en casa!', ['house', ':D']),
    (7.4, 10.0, 'MATHEO', '¡MAMÁ! ¡SIGO SIENDO UNA CABEZA!', [['head', '!!'], ['matheo_h', 'no', '>0<']]),
    (12.4, 14.6, 'MATHEO', 'Bueno… al menos no me vio nadie.', [['-_-'], ['eye', 'no', ':)']]),
    (16.2, 17.8, 'AGENTE', '¡Ven aquí, criatura!', [['!'], ['>:(', 'head']]),
]


def h_matheo(t):
    """(x, dy, sx, sy)"""
    if t < 1.2:
        return PL_X + 210, 0, 1, 1
    if t < 2.8:
        return hop(t, 1.2, 2.8, PL_X + 210, 0.0, 0.4, 60)
    if t < 5.0:
        x, dy, sx, sy = 0.0, 0.0, 1, 1
        if 3.0 <= t < 4.6:
            dy = -abs(math.sin((t - 3.0) * math.pi * 2.5)) * 50
        return x, dy, sx, sy
    if t < 6.4:
        return hop(t, 5.0, 6.4, 0.0, MIR_X - 330, 0.45, 45)
    if t < 15.6:
        return MIR_X - 330, 0, 1, 1
    if t < 18.4:
        return MIR_X - 330 + 30 * seg(t, 15.6, 16.0), 0, 1, 1
    return MIR_X - 330, 0, 1, 1


def h_agent(t):
    """(x, feet_y, visible)"""
    if t < WIN_BREAK:
        return 150.0, -1200.0, False
    k = seg(t, WIN_BREAK, 15.8)
    x = lerp(150, MIR_X - 700, ease(k))
    y = lerp(-700, 0, k * k) - math.sin(k * math.pi) * 260
    if t >= 17.8:
        x = lerp(MIR_X - 700, MIR_X - 460, ease(seg(t, 17.8, 18.4)))
    return x, y, True


def h_draw(cr, t):
    cam = cam_kf(t, [(0, (PL_X + 250, -380.0, 0.9)), (2.8, (-150.0, -360.0, 0.85)), (5.0, (0.0, -330.0, 0.95)),
                     (6.4, (MIR_X - 330, -330.0, 1.05)), (7.4, (MIR_X - 200, -330.0, 1.15)), (10.0, (MIR_X - 250, -320.0, 1.1)),
                     (14.6, (MIR_X - 300, -340.0, 1.0)), (15.2, (MIR_X - 500, -420.0, 0.78)), (18.6, (MIR_X - 450, -380.0, 0.85))],
                 shake_amt=(10 if 7.4 <= t < 8.2 or 15.7 <= t < 16.1 else 0))
    room_bg(cr, t, cam, WIN_BREAK)
    cr.save()
    cam.apply(cr)
    op_ = ease_out_back(seg(t, 0.8, 1.3))
    placard(cr, PL_X, op_, glow=seg(t, 0.8, 1.3) * (1 - seg(t, 3.0, 4.0)))
    mx, mdy, msx, msy = h_matheo(t)
    opm = talk(t, H_LINES, 'MATHEO')
    eye, mth, look = 'normal', 'smile', (1.0, 0.0)
    if t < 2.8:
        eye, mth = 'happy', 'smile'
    elif t < 5.0:
        eye, mth, look = 'happy', 'smile', (0.0, 0.0)
    elif t < 6.6:
        eye, mth, look = 'normal', 'smile', (1.0, 0.0)
    elif t < 7.4:
        eye, mth, look = 'surprised', 'o', (1.0, 0.0)
    elif t < 10.0:
        eye, mth, look = 'scared', 'scream', (1.0, 0.0)
    elif t < 12.4:
        eye, mth = 'worried', 'flat'
        look = keyframes(t, [(10.4, (-1.0, 0.0)), (11.0, (-1.0, 0.0)), (11.3, (1.0, 0.0)), (11.8, (1.0, 0.0)), (12.2, (0.0, 0.2))])
    elif t < 15.0:
        eye, mth, look = 'happy', 'smile', (0.0, 0.2)
    else:
        eye, mth, look = 'scared', 'o', (-1.0, -0.3)
        if t >= 15.6:
            eye = 'scared'
    if opm is not None:
        mth = 'talk' if t < 7.4 or t > 12 else 'scream'
    # espejo con reflejo
    near = clamp((mx - (MIR_X - 700)) / 300)
    def refl(c):
        if near > 0:
            matheo_head(c, MIR_X + (MIR_X - mx) * 0.25 - 80, -M_R * 1.1 + mdy - 330, M_R * 0.95, eye, mth, (-look[0], look[1]),
                        alpha=near, open_amt=opm if opm is not None else 1.0)
    mirror(cr, MIR_X, refl)
    # Exe invisible sale del placard detrás de Matheo y se esfuma
    if 3.0 <= t < 5.2:
        k = seg(t, 3.0, 5.2)
        exe_head(cr, PL_X + 210 + 500 * ease(k), -OR_R - 40 * math.sin(k * math.pi), OR_R * 0.9, 'grin', (1.0, 0.0),
                 invisible=1.0, alpha=0.75 * (1 - seg(t, 4.4, 5.2)))
    ground_shadow(cr, mx, 2, M_R, 0.45)
    matheo_head(cr, mx, -M_R + mdy, M_R, eye, mth, look, sx=msx, sy=msy,
                open_amt=opm if opm is not None else 1.0, sweating=10.0 <= t < 12.4 or t >= 15.6)
    # Agente
    ax, ay, vis = h_agent(t)
    if vis:
        opa = talk(t, H_LINES, 'AGENTE')
        arms = (0.6,) if t < 17.8 else (1.6,)
        if 15.8 <= t < 17.8:
            arms = (2.4,)
        ground_shadow(cr, ax, 4, 100, 0.35 * seg(t, 15.4, 15.8))
        agente(cr, ax, ay, AG_H, arm_l=arms, arm_r=arms, facing=1)
        if 15.0 <= t < 16.2:  # vidrios
            k = seg(t, 15.0, 16.2)
            rr = random.Random(4)
            for i in range(12):
                gx = 150 + rr.uniform(-150, 150) + rr.uniform(-1, 1) * 500 * k
                gy = -700 + rr.uniform(-150, 150) + 900 * k * k - 300 * k
                poly(cr, [(gx, gy), (gx + 22, gy + 8), (gx + 6, gy + 26)])
                cr.set_source_rgba(0.8, 0.95, 1, 0.8 * (1 - k))
                cr.fill()
    cr.restore()
    if 6.6 <= t < 7.4:
        sx, sy = cam.to_screen(mx + M_R * 0.8, -M_R * 2.2)
        bubble(cr, sx, sy, 46, '!', seg(t, 6.6, 6.75))
    say(cr, cam, t, H_LINES, 'MATHEO', mx, -2 * M_R + mdy - 15)
    if vis:
        say(cr, cam, t, H_LINES, 'AGENTE', ax, ay - AG_H - 15)
    if 15.2 <= t < 16.2:
        sx, sy = cam.to_screen(mx + M_R, -M_R * 2.3)
        bubble(cr, sx, sy, 50, '!', seg(t, 15.2, 15.35) * (1 - seg(t, 16.0, 16.2)))
    vignette(cr, 0.45)
    fade(cr, 1 - seg(t, 0, 0.8))
    # ¡PAF! y negro
    if t >= 18.4:
        sx, sy = cam.to_screen(mx, -M_R)
        k = seg(t, 18.4, 18.7)
        star(cr, sx, sy, 300 * ease_out_back(k), 0.3, 1, hexc('ffd23a'))
        text(cr, '¡PAF!', sx, sy + 30, 110 * ease_out_back(k), INK)
        if t >= 18.9:
            cr.set_source_rgb(0, 0, 0)
            cr.paint()


def h_sound(au, t0):
    au.creak(t0 + 0.8, 0.6, 0.3)
    au.sparkle(t0 + 0.9, 1.2, 0.05, 2)
    for i in range(4):
        au.boing(t0 + 1.2 + i * 0.4, 0.12, 250, 550)
    au.seq(t0 + 3.0, 150, [(0, 72, 0.5), (0.5, 76, 0.5), (1, 79, 0.5), (1.5, 84, 1.5)], 'pluck', 0.12)
    au.drums(t0 + 3.0, 150, 1, 'x.h.o.h.', 0.1)
    for i in range(3):
        au.boing(t0 + 5.0 + i * 0.45, 0.1, 250, 500)
    au.blip(t0 + 6.6, 1200, 0.2)
    au.hit(t0 + 7.4, 0.35, 55)
    au.tension(t0 + 7.4, 2.6, 180, 0.12)
    # silencio con grillos
    for i in range(8):
        au.note(t0 + 10.2 + i * 0.25, 100 + (i % 2), 0.08, 'pluck', 0.03)
    au.note(t0 + 12.4, 67, 0.4, 'musicbox', 0.08)
    au.note(t0 + 12.9, 72, 0.8, 'musicbox', 0.08)
    # ventana
    au.glass(t0 + WIN_BREAK, 0.6)
    au.whoosh(t0 + WIN_BREAK, 0.8, 300, 2000, 0.35)
    au.thud(t0 + 15.8, 0.7)
    au.hit(t0 + 15.8, 0.35, 49)
    au.tension(t0 + 16.0, 2.4, 140, 0.18)
    au.blip(t0 + 15.2, 1300, 0.2)
    au.hit(t0 + 18.4, 0.6, 41)
    au.thud(t0 + 18.4, 0.8)


SCENES.append(Scene('casa', 20.0, h_draw, h_sound, H_LINES))

# ====================================================================== 12. ÁREA 51
CAP_X = 200.0


def carried_matheo(cr, info, eye='closed', alpha=1.0):
    hx, hy = info['hand_r']
    matheo_head(cr, hx + 30, hy - M_R * 0.6, M_R * 0.9, eye, 'wavy', alpha=alpha)


def x_draw(cr, t):
    if t < 5.0:
        cam = cam_kf(t, [(0, (0.0, -400.0, 0.55)), (5.0, (0.0, -330.0, 0.7))])
        desert_bg(cr, t, cam)
        cr.save()
        cam.apply(cr)
        base51(cr, t)
        cr.restore()
        vignette(cr, 0.5)
        fade(cr, 1 - seg(t, 0.2, 1.4))
        fade(cr, seg(t, 4.5, 5.0))
        return
    # interior
    lt = t - 5.0
    cam = cam_kf(lt, [(0, (-300.0, -360.0, 0.75)), (4.6, (100.0, -340.0, 0.8)), (6.0, (CAP_X, -380.0, 1.05)),
                      (8.0, (CAP_X, -420.0, 1.6)), (11.0, (CAP_X, -430.0, 1.9)), (13.0, (500.0, -380.0, 0.8))])
    lab_bg(cr, t, cam)
    cr.save()
    cam.apply(cr)
    # Agente que trae a Matheo
    level = seg(lt, 4.0, 5.2)
    m_in = lt >= 3.6
    def inside(c):
        if m_in:
            fy = -70 - 280 + math.sin(t * 1.5) * 12
            if lt < 4.0:
                fy = lerp(-560, -350, ease(seg(lt, 3.6, 4.0)))
            if 7.0 <= lt < 8.6:
                matheo_head(c, CAP_X, fy, M_R, 'closed', 'wavy', which='left')
                ey = 'irritated' if lt < 8.0 else 'squeeze'
                if lt >= 8.0:
                    matheo_head(c, CAP_X, fy, M_R, 'squeeze', 'wavy')
                else:
                    eyes(c, CAP_X, fy, M_R, ey, (0.3, 0.0), which='right')
            else:
                matheo_head(c, CAP_X, fy, M_R, 'closed', 'wavy')
    capsule(cr, CAP_X, t, level=level, inside=inside)
    if lt < 3.6:
        ax = lerp(-1300, CAP_X - 260, ease(seg(lt, 0, 2.8)))
        walk = (t * 1.8) % 1 if lt < 2.8 else 0
        arm_r = (1.2 + 0.8 * seg(lt, 2.8, 3.5),)
        info = agente(cr, ax, 0, AG_H, walk=walk, arm_r=arm_r, arm_l=(0.3,), facing=1)
        carried_matheo(cr, info)
    else:
        ax = lerp(CAP_X - 260, 1180, ease(seg(lt, 5.4, 7.6)))
        walk = (t * 1.8) % 1 if 5.4 <= lt < 7.6 else 0
        if lt < 12.0:
            agente(cr, ax, 0, AG_H, walk=walk, arm_r=(0.3,), arm_l=(0.3,), facing=1 if lt < 7.6 else -1,
                   alpha=1 - seg(lt, 7.6, 8.0))
    cr.restore()
    gem_light(cr, *cam.to_screen(CAP_X, -350), 0.35, 600 * cam.z)
    vignette(cr, 0.5)
    fade(cr, 1 - seg(lt, 0, 0.5))
    fade(cr, seg(lt, 12.4, 13.0))


def x_sound(au, t0):
    # desierto: viento + bajo misterioso
    au.whoosh(t0, 5.0, 400, 200, 0.12)
    au.note(t0 + 0.3, 38, 4.6, 'pad', 0.1)
    au.note(t0 + 0.3, 45, 4.6, 'pad', 0.06)
    for i in range(4):
        au.note(t0 + 0.6 + i * 1.1, 57 + (0, 3, 7, 6)[i], 0.9, 'bass', 0.12)
    # laboratorio: zumbido de máquinas
    au.drone(t0 + 5.0, 13.0, 0.1, root=55)
    for i in range(8):
        au.blip(t0 + 5.3 + i * 1.5, 1500 + (i % 3) * 300, 0.05)
    for i in range(6):
        au.step(t0 + 5.0 + i * 0.47, 0.15)
    au.whoosh(t0 + 9.0, 1.4, 200, 700, 0.15)   # se llena
    au.sparkle(t0 + 9.2, 2.0, 0.03, 8)
    for i in range(5):
        au.step(t0 + 10.4 + i * 0.47, 0.13)
    au.door_slam(t0 + 12.9, 0.35)
    au.tension(t0 + 12.0, 1.6, 300, 0.1)
    au.hit(t0 + 13.0, 0.15, 82)


SCENES.append(Scene('area51', 18.0, x_draw, x_sound))

# ====================================================================== 13. LA PUERTA «D»
BREAK = 6.0
DD_X = -560.0
G_LINES = [
    (8.8, 11.4, 'MATHEO', 'Gra… ¿Gracias? ¿Quién está ahí?', [['...', ':)'], ['eye', '?']]),
    (13.2, 16.2, 'EXE', 'No me agradezcas. Te necesito entero… por ahora.', [['no', 'heart'], ['head', '>:)']]),
    (16.6, 19.6, 'EXE', '(quejido largo de esfuerzo)', [['>∆<'], ['>∆<', '!!']]),
]


def d_draw(cr, t):
    if t < 3.6:
        # pasillo: Exe invisible pasa delante del Agente
        cam = cam_kf(t, [(0, (-100.0, -330.0, 0.9)), (3.6, (60.0, -330.0, 0.95))])
        corridor_bg(cr, t, cam)
        cr.save()
        cam.apply(cr)
        look_x = 1.0 if 1.6 <= t < 2.4 else -1.0
        agente(cr, -250, 0, AG_H, arm_l=(0.35,), arm_r=(0.35,), facing=int(look_x))
        k = seg(t, 0.4, 3.2)
        ex = lerp(-1300, 210, ease(k))
        if 1.6 <= t < 2.4:
            ex = lerp(-1300, 210, ease(seg(1.6, 0.4, 3.2)))
        exe_head(cr, ex, -300 - 30 * math.sin(t * 4), OR_R * 0.9, 'grin', (1.0, 0.0), invisible=1.0,
                 alpha=0.75 * (1 - seg(t, 3.0, 3.3)))
        cr.restore()
        if 1.6 <= t < 2.5:
            sx, sy = cam.to_screen(-250, -AG_H - 20)
            speech(cr, sx, sy, ['•-•', '?'], 1 - seg(t, 2.3, 2.5), seg(t, 1.6, 1.8), 64)
        vignette(cr, 0.5)
        fade(cr, 1 - seg(t, 0, 0.5))
        fade(cr, seg(t, 3.3, 3.6))
        return
    cam = cam_kf(t, [(3.6, (CAP_X - 200, -380.0, 0.85)), (BREAK, (CAP_X - 100, -360.0, 0.95)), (9.0, (CAP_X - 150, -300.0, 1.2)),
                     (16.4, (CAP_X - 250, -300.0, 1.1)), (17.0, (-250.0, -330.0, 0.85)), (24.0, (-300.0, -330.0, 0.85))],
                 shake_amt=(14 if BREAK <= t < BREAK + 0.4 else (6 if 16.6 <= t < 19.6 else 0)))
    dd = seg(t, 17.2, 19.6)
    d_open = seg(t, 20.0, 20.4) * (1 - seg(t, 23.2, 23.6))
    lab_bg(cr, t, cam, door_d=d_open, door_d_draw=dd)
    cr.save()
    cam.apply(cr)
    # charco verde que crece
    if t >= BREAK:
        pr = 420 * ease_out(seg(t, BREAK, BREAK + 1.5))
        puddle(cr, CAP_X, 10, pr + 300 * seg(t, 21.0, 26.0), 60 + 0.08 * pr)
    # cápsula
    def inside(c):
        matheo_head(c, CAP_X, -350 + math.sin(t * 1.5) * 12, M_R, 'closed', 'wavy')
    capsule(cr, CAP_X, t, 1.0, broken=(seg(t, 5.0, BREAK) * 0.99 if t < BREAK else 1.0), inside=inside if t < BREAK else None)
    # Matheo cae y tose
    if t >= BREAK:
        k = seg(t, BREAK, BREAK + 0.5)
        mx = CAP_X + 120 * ease(k)
        my = lerp(-350, -M_R, k * k)
        if t >= 20.0:
            kk = seg(t, 20.0, 21.4)
            mx = lerp(CAP_X + 120, DD_X + 120, ease(kk))
            my = -M_R - math.sin(kk * math.pi) * 120
        opm = talk(t, G_LINES, 'MATHEO')
        eye, mth, look = 'squeeze', 'o', (0.0, 0.0)
        if t >= 8.6:
            eye, mth, look = 'worried', 'flat', (1.0, -0.2)
            look = keyframes(t, [(8.6, (-1.0, 0.0)), (9.6, (1.0, 0.0)), (10.6, (0.0, -0.3))])
        if t >= 12.0:
            eye, mth, look = 'surprised', 'scream', (-1.0, 0.0)
        if t >= 13.4:
            eye, mth = 'surprised', 'o'
        if t >= 16.6:
            look = (-1.0, -0.2)
        if t >= 20.0:
            eye, mth = 'scared', 'scream'
        if opm is not None:
            mth = 'talk'
        sq = 0.25 * pulse(t, BREAK + 0.5, 0.3)
        alpha = 1 - seg(t, 21.2, 21.5)
        if alpha > 0:
            ground_shadow(cr, mx, 2, M_R, 0.45 * alpha)
            matheo_head(cr, mx, my, M_R, eye, mth, look, sx=1 + sq, sy=1 - sq, alpha=alpha,
                        open_amt=opm if opm is not None else 1.0)
        for c0 in (6.8, 7.4, 8.0):
            puffs(cr, mx - 60, my + 20, t, c0)
    # Exe
    if 3.6 <= t < 23.2:
        if t < BREAK:
            ex = lerp(-900, CAP_X - 230, ease(seg(t, 3.6, 5.2)))
            ey = -330
            if 5.2 <= t < BREAK:  # embiste la cápsula
                ex = CAP_X - 230 + 60 * pulse(t, 5.5, 0.4) + 60 * pulse(t, 5.9, 0.3)
        else:
            ex, ey = CAP_X - 260, -OR_R
            if t >= 20.4:
                kk = seg(t, 20.4, 22.4)
                ex = lerp(CAP_X - 260, DD_X + 120, ease(kk))
                ey = -OR_R - math.sin(kk * math.pi) * 100
        inv = 1.0 if t < 12.0 else 1 - ease_out(seg(t, 12.0, 12.3))
        ope = talk(t, G_LINES, 'EXE')
        mth = 'grin'
        if ope is not None:
            mth = 'talk' if t < 16.6 else 'scream'
        aura = seg(t, 16.6, 17.2) * (1 - seg(t, 19.6, 20.2))
        shk = shake(t, 5, 50)[0] if 16.6 <= t < 19.6 else 0
        alpha = (0.75 if inv > 0.5 else 1.0) * (1 - seg(t, 22.4, 22.8))
        if alpha > 0:
            ground_shadow(cr, ex, 2, OR_R * 0.9, 0.4 * (1 - inv) * alpha)
            exe_head(cr, ex + shk, ey, OR_R * 0.9, mth, (1.0, 0.0) if t < 20 else (-1.0, 0.0), invisible=inv, alpha=alpha,
                     aura=aura, open_amt=ope if ope is not None else 1.0)
    cr.restore()
    if 12.3 <= t < 13.2:
        sx, sy = cam.to_screen(CAP_X + 120 + M_R, -M_R * 2.3)
        bubble(cr, sx, sy, 50, '!', seg(t, 12.3, 12.45) * (1 - seg(t, 13.0, 13.2)))
    if t >= BREAK:
        say(cr, cam, t, G_LINES, 'MATHEO', CAP_X + 120, -2 * M_R - 15)
    say(cr, cam, t, G_LINES, 'EXE', CAP_X - 260, -2 * OR_R * 0.9 - 15)
    if BREAK <= t < BREAK + 1.0:  # vidrios que vuelan
        k = seg(t, BREAK, BREAK + 1.0)
        rr = random.Random(11)
        for i in range(18):
            a = rr.uniform(0, 2 * math.pi)
            sx, sy = cam.to_screen(CAP_X + math.cos(a) * 600 * k, -350 + math.sin(a) * 400 * k + 600 * k * k)
            poly(cr, [(sx, sy), (sx + 24, sy + 8), (sx + 6, sy + 30)])
            cr.set_source_rgba(0.8, 1, 0.95, 0.9 * (1 - k))
            cr.fill()
    fl = pulse(t, BREAK, 0.3)
    if fl:
        cr.set_source_rgba(0.75, 1, 0.8, 0.6 * fl)
        cr.paint()
    gem_light(cr, *cam.to_screen(CAP_X, -350), 0.3 * (1 if t < BREAK else 0.4), 600 * cam.z)
    vignette(cr, 0.5)
    fade(cr, 1 - seg(t, 3.6, 4.0))
    fade(cr, seg(t, 25.2, 26.0))


def d_sound(au, t0):
    au.drone(t0, 3.6, 0.08, root=55)
    au.whoosh(t0 + 0.5, 2.6, 300, 900, 0.1)
    au.blip(t0 + 1.6, 900, 0.15)
    au.drone(t0 + 3.6, 22.4, 0.1, root=55)
    au.tension(t0 + 4.4, 1.6, 200, 0.12)
    au.thud(t0 + 5.5, 0.4)
    au.glass(t0 + 5.5, 0.15)
    au.thud(t0 + 5.9, 0.5)
    au.glass(t0 + BREAK, 0.7)
    au.whoosh(t0 + BREAK, 1.2, 1500, 200, 0.3)   # sale el líquido
    au.thud(t0 + BREAK + 0.5, 0.5)
    for c in (6.8, 7.4, 8.0):
        au.pop(t0 + c, 0.2, 300)
    au.zap(t0 + 12.0, 0.3)
    au.blip(t0 + 12.3, 1200, 0.2)
    for i, n in enumerate((45, 48, 44)):
        au.note(t0 + 13.2 + i * 1.0, n, 1.0, 'organ', 0.08)
    au.rumble(t0 + 16.6, 3.2, 0.3, 0.8)
    au.tension(t0 + 16.6, 3.0, 120, 0.2)
    au.sparkle(t0 + 17.2, 2.4, 0.05, 3)
    au.hit(t0 + 19.6, 0.45, 41)
    au.creak(t0 + 20.0, 0.5, 0.25)
    au.whoosh(t0 + 20.0, 1.4, 300, 1800, 0.3)
    au.whoosh(t0 + 20.6, 1.6, 300, 1800, 0.25)
    au.door_slam(t0 + 23.2, 0.55)


SCENES.append(Scene('puerta_d', 26.0, d_draw, d_sound, G_LINES))

# ====================================================================== 14. EL AGENTE
A_X = -250.0
ROPE_X = -60.0
K_LINES = [
    (15.0, 16.4, 'AGENTE', '¿Y esto?…', ['door', '?']),
    (17.4, 19.2, 'AGENTE', 'Bueno. Voy a entrar.', [['-_-'], ['arrow', 'door']]),
]


def k_draw(cr, t):
    if t < 12.4:
        cam = cam_kf(t, [(0, (-50.0, -330.0, 0.95)), (3.2, (-20.0, -300.0, 1.05)), (5.0, (60.0, -220.0, 1.2)),
                         (11.0, (60.0, -260.0, 1.05)), (12.4, (150.0, -300.0, 1.0))])
        corridor_bg(cr, t, cam)
        cr.save()
        cam.apply(cr)
        # charco que sale por debajo de la puerta
        pk = seg(t, 3.0, 5.0) * (1 - seg(t, 8.4, 10.2))
        puddle(cr, 210, 12, 230 * pk, 34 * pk)
        # esponja
        sp_y = -1200
        if t >= 6.4:
            sp_y = lerp(-1200, -40, ease(seg(t, 6.4, 7.8)))
        if t >= 10.2:
            sp_y = lerp(-40, -1200, ease(seg(t, 10.2, 11.6)))
        cr.set_line_width(5)
        setc(cr, hexc('d9c9a0'))
        cr.move_to(210, -1500)
        cr.line_to(210, sp_y - 40)
        cr.stroke()
        soak = seg(t, 8.4, 10.2)
        sq = 0.15 * math.sin(t * 12) if 8.4 <= t < 10.2 else 0
        rrect(cr, 210 - 110 * (1 + sq), sp_y - 70, 220 * (1 + sq), 70 * (1 - sq), 16)
        fill_stroke(cr, mix(hexc('ffd84a'), GREEN_L, soak), 5)
        for i in range(6):
            circle(cr, 210 - 80 + i * 32, sp_y - 35 + (i % 2) * 12, 7)
            setc(cr, darken(mix(hexc('ffd84a'), GREEN_L, soak), 0.25))
            cr.fill()
        # cuerda para bajar la esponja
        pull = pulse(t, 6.2, 0.6)
        cr.move_to(ROPE_X, -1500)
        cr.line_to(ROPE_X, -560 + 80 * pull)
        cr.set_line_width(5)
        setc(cr, hexc('d9c9a0'))
        cr.stroke()
        circle(cr, ROPE_X, -560 + 80 * pull, 14)
        fill_stroke(cr, hexc('ff5a5a'), 4)
        # Agente con café
        arm_l = (0.35,)
        arm_r = (2.2,) if (pulse(t, 1.2, 1.0) > 0.2 or pulse(t, 11.0, 1.0) > 0.2) else (1.0,)
        if 5.8 <= t < 6.9:
            arm_l = (lerp(0.35, 0.9, seg(t, 5.8, 6.1)),)
        look = 1 if t >= 3.4 else -1
        ax = A_X if t < 11.8 else lerp(A_X, 150, ease(seg(t, 11.8, 12.4)))
        walk = (t * 2) % 1 if t >= 11.8 else 0
        agente(cr, ax, 0, AG_H, arm_l=arm_l, arm_r=arm_r, cup=True, facing=look, walk=walk)
        cr.restore()
        if 4.4 <= t < 5.8:
            sx, sy = cam.to_screen(A_X, -AG_H - 20)
            speech(cr, sx, sy, ['•-•', '...'], 1 - seg(t, 5.5, 5.8), seg(t, 4.4, 4.6), 64)
        vignette(cr, 0.5)
        fade(cr, 1 - seg(t, 0, 0.6))
        fade(cr, seg(t, 12.0, 12.4))
        return
    # dentro de la sala
    cam = cam_kf(t, [(12.4, (300.0, -330.0, 0.8)), (14.6, (-100.0, -330.0, 0.85)), (16.4, (-350.0, -300.0, 1.1)),
                     (20.0, (-400.0, -320.0, 1.0))])
    lab_bg(cr, t, cam, door_d=0.0, door_d_draw=1.0)
    cr.save()
    cam.apply(cr)
    capsule(cr, CAP_X, t, 1.0, broken=1.0)
    ax = lerp(1180, 60, ease(seg(t, 12.6, 14.6)))
    walk = (t * 1.8) % 1 if 12.6 <= t < 14.6 else 0
    if t >= 19.2:
        k = seg(t, 19.2, 20.6)
        ax = lerp(60, DD_X + 120, ease(k))
        walk = (t * 1.8) % 1
    op = talk(t, K_LINES, 'AGENTE')
    arm_r = (2.2,) if 16.5 <= t < 17.3 else (1.0,)
    alpha = 1 - seg(t, 20.4, 20.8)
    if alpha > 0:
        agente(cr, ax, 0, AG_H, arm_r=arm_r, arm_l=(0.35,), cup=True, facing=-1, walk=walk, alpha=alpha)
    cr.restore()
    say(cr, cam, t, K_LINES, 'AGENTE', ax, -AG_H - 15)
    vignette(cr, 0.5)
    fade(cr, 1 - seg(t, 12.4, 12.8))
    fade(cr, seg(t, 20.6, 21.0))


def k_sound(au, t0):
    au.drone(t0, 12.4, 0.07, root=55)
    au.pop(t0 + 1.4, 0.15, 400)   # sorbo
    au.plip(t0 + 3.0, 0.2)
    au.plip(t0 + 3.6, 0.15)
    au.blip(t0 + 4.4, 800, 0.12)
    au.creak(t0 + 6.2, 0.4, 0.2)
    au.whoosh(t0 + 6.4, 1.4, 1200, 300, 0.15)
    for i in range(6):
        au.plip(t0 + 8.4 + i * 0.3, 0.2)
    au.whoosh(t0 + 10.2, 1.4, 300, 1200, 0.15)
    au.pop(t0 + 11.2, 0.15, 400)  # sorbo
    au.creak(t0 + 12.0, 0.7, 0.25)
    au.drone(t0 + 12.4, 8.6, 0.09, root=55)
    for i in range(4):
        au.step(t0 + 12.6 + i * 0.5, 0.15)
    au.tension(t0 + 14.6, 1.8, 200, 0.12)
    au.pop(t0 + 16.6, 0.15, 400)  # sorbo
    for i in range(3):
        au.step(t0 + 19.2 + i * 0.5, 0.15)
    au.creak(t0 + 20.2, 0.5, 0.2)


SCENES.append(Scene('agente', 21.0, k_draw, k_sound, K_LINES))


# ====================================================================== 15. CIERRE
def z_draw(cr, t):
    cr.set_source_rgb(0.04, 0.035, 0.06)
    cr.paint()
    al = seg(t, 0.6, 1.4)
    text(cr, 'CONTINUARÁ…', W / 2, H / 2 - 20, 92, WHITE, alpha=al)
    al2 = seg(t, 2.0, 2.8)
    text(cr, 'CABEZAS', W / 2, H / 2 + 90, 44, hexc('ff3b47'), alpha=al2)
    text(cr, 'Fin de la Parte 1: «La Gema Roja»', W / 2, H / 2 + 150, 32, hexc('c9c7d9'), weight='normal', alpha=al2)
    # Exe y Matheo asomándose
    pk = ease_out_back(seg(t, 3.4, 4.2))
    if pk > 0:
        matheo_head(cr, W / 2 - 90, H + 60 - 150 * pk, 80, 'normal', 'smile', (0.4, -0.5))
        exe_head(cr, W / 2 + 90, H + 60 - 150 * pk, 80, 'grin', (-0.4, -0.5))
    fade(cr, seg(t, 7.2, 8.0))


def z_sound(au, t0):
    for i, n in enumerate((60, 64, 67, 72)):
        au.note(t0 + 0.6 + i * 0.3, n, 1.2, 'musicbox', 0.12)
    au.note(t0 + 2.0, 48, 3.0, 'pad', 0.1)
    au.boing(t0 + 3.5, 0.15, 200, 500)
    au.boing(t0 + 3.6, 0.15, 250, 600)


SCENES.append(Scene('cierre', 8.0, z_draw, z_sound))


# ====================================================================== main
def main():
    args = sys.argv[1:]
    if args and args[0] == 'preview':
        times = [float(v) for v in args[1].split(',')]
        for p in preview(SCENES, times, args[2]):
            print(p)
        return
    if args and args[0] == 'render':
        out = args[1] if len(args) > 1 else os.path.join(HERE, '..', 'video', 'CABEZAS_parte1_final.mp4')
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
