"""CABEZAS - Parte 1 «La Gema Roja», segundo tramo (escenas 8-10).

Empieza en la pantalla roja con la que termina el primer tramo (avance 2) y el rojo se va
desvaneciendo, para poder unir los dos vídeos sin corte.

Uso:
  python3 parte1b.py                       -> lista de escenas y tiempos
  python3 parte1b.py render [salida.mp4]
  python3 parte1b.py preview T1,T2,... prefijo
"""
import math, os, sys, random
import numpy as np
import cairo
sys.path.insert(0, os.path.dirname(__file__))
from cab import *
from engine import *
from minipiloto import clamp, seg, ease, ease_out, ease_out_back, lerp, keyframes, pulse, shake, vignette, bubble, steam
from parte1 import hop, red_wave, red_light, OR_R

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = []
RED0 = (0.82, 0.05, 0.1)   # rojo con el que termina el avance 2
M_R = 105.0                # Matheo en el Laberinto (un poco más chico, para que quepa en las puertas)


def red_screen(cr, amt):
    if amt > 0:
        cr.set_source_rgba(*RED0, amt)
        cr.paint()


def red_motes(cr, t, amt, seed=3):
    """Chispas rojas que flotan mientras el rojo se disuelve."""
    if amt <= 0:
        return
    rr = random.Random(seed)
    for i in range(60):
        x = rr.uniform(0, W)
        sp = rr.uniform(60, 180)
        y = (rr.uniform(0, H) - t * sp) % (H + 80) - 40
        r_ = rr.uniform(4, 14)
        circle(cr, x + math.sin(t * 2 + i) * 20, y, r_)
        cr.set_source_rgba(1, 0.3, 0.35, 0.7 * amt)
        cr.fill()


def door_glow(cr, x, y, w, h, amt):
    """Luz cálida dentro de una puerta abierta."""
    if amt <= 0:
        return
    top = y - h
    cr.save()
    cr.move_to(x, y)
    cr.line_to(x, top + w / 2)
    cr.arc(x + w / 2, top + w / 2, w / 2, math.pi, 2 * math.pi)
    cr.line_to(x + w, y)
    cr.close_path()
    g = cairo.RadialGradient(x + w / 2, y - h * 0.45, 0, x + w / 2, y - h * 0.45, h * 0.7)
    g.add_color_stop_rgba(0, 1, 0.98, 0.85, amt)
    g.add_color_stop_rgba(1, 1, 0.8, 0.45, amt)
    cr.set_source(g)
    cr.fill()
    cr.restore()


# ====================================================================== 8. EL LABERINTO + TAXI
L_LINES = [
    (5.0, 7.4, 'MATHEO', '¿Dónde… estoy?', [['._.'], ['door', 'door', '?']]),
    (9.6, 12.0, 'RAMIRO', '¡Por la izquierda, señor! Calle 62…', [['arrow_l', '!'], ['house', ':)']]),
    (12.8, 13.8, 'RAMIRO', '¿Eh?… ¡¿Qué es eso?!', ['0o0', '!!']),
]
L_CUT = 8.2
TAXI_STOP = 13.0


def taxi_x(t):
    if t < TAXI_STOP:
        return -1500 + (t - L_CUT) * 430
    k = seg(t, TAXI_STOP, TAXI_STOP + 0.6)
    return -1500 + (TAXI_STOP - L_CUT) * 430 + 430 * 0.3 * (2 * k - k * k)


def draw_taxi(cr, x, t, rface, moving=True):
    y = -38  # base de la carrocería (las ruedas tocan el suelo)
    # cabina
    poly(cr, [(x - 175, y - 120), (x - 120, y - 225), (x + 110, y - 225), (x + 185, y - 120)])
    fill_stroke(cr, GOLD, 7)
    # ventanillas (trasera = izquierda)
    win_back = [(x - 150, y - 125), (x - 108, y - 205), (x - 12, y - 205), (x - 12, y - 125)]
    win_front = [(x + 8, y - 125), (x + 8, y - 205), (x + 100, y - 205), (x + 160, y - 125)]
    for wpts in (win_back, win_front):
        poly(cr, wpts)
        fill_stroke(cr, hexc('bfe9ff'), 5)
    # conductor (silueta)
    cr.save()
    poly(cr, win_front)
    cr.clip()
    circle(cr, x + 75, y - 150, 38)
    setc(cr, hexc('39404f'))
    cr.fill()
    cr.restore()
    # Ramiro en el asiento de atrás
    cr.save()
    poly(cr, win_back)
    cr.clip()
    hx, hy, hr = x - 75, y - 150, 50
    shaded_ball(cr, hx, hy, hr, hexc('e9b98f'), darken(hexc('e9b98f'), 0.18), lw=5)
    rface(cr, hx, hy, hr)
    cr.restore()
    poly(cr, win_back)
    cr.set_line_width(5)
    setc(cr, INK)
    cr.stroke()
    # cartel TAXI
    rrect(cr, x - 40, y - 262, 80, 36, 8)
    fill_stroke(cr, hexc('fff4c2'), 5)
    text(cr, 'TAXI', x, y - 235, 24, INK)
    # carrocería
    rrect(cr, x - 260, y - 125, 520, 110, 34)
    fill_stroke(cr, GOLD, 7)
    # damero
    for i in range(16):
        for j in range(2):
            if (i + j) % 2 == 0:
                cr.rectangle(x - 200 + i * 25, y - 85 + j * 14, 25, 14)
                setc(cr, INK)
                cr.fill()
    # faros
    ellipse(cr, x + 250, y - 85, 12, 16)
    fill_stroke(cr, hexc('fff7b0'), 4)
    ellipse(cr, x - 252, y - 85, 10, 14)
    fill_stroke(cr, hexc('ff5a5a'), 4)
    # ruedas
    for wx in (x - 160, x + 160):
        circle(cr, wx, y - 10, 46)
        fill_stroke(cr, hexc('2b2b33'), 6)
        circle(cr, wx, y - 10, 20)
        fill_stroke(cr, hexc('c9c9d2'), 4)
        a0 = -(x / 46.0)
        cr.set_line_width(5)
        setc(cr, INK)
        for k in range(3):
            a = a0 + k * 2.094
            cr.move_to(wx, y - 10)
            cr.line_to(wx + math.cos(a) * 20, y - 10 + math.sin(a) * 20)
        cr.stroke()
    if moving:
        cr.set_line_width(6)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(4):
            yy = y - 140 + i * 35
            ph = (t * 3 + i * 0.3) % 1
            cr.move_to(x - 300 - ph * 80, yy)
            cr.line_to(x - 380 - ph * 80, yy)
            cr.set_source_rgba(1, 1, 1, 0.6 * (1 - ph))
            cr.stroke()


def l_draw(cr, t):
    if t < L_CUT:
        # --- Laberinto: Matheo despierta
        cam = cam_kf(t, [(0, (0.0, -230.0, 0.9)), (3.6, (0.0, -190.0, 1.2)), (L_CUT, (0.0, -170.0, 1.35))])
        laberinto_bg(cr, t, cam)
        cr.save()
        cam.apply(cr)
        wake = seg(t, 2.6, 3.4)
        sq = 0.28 * (1 - ease_out_back(wake))
        eye = 'closed' if t < 2.9 else ('squeeze' if t < 3.4 else 'worried')
        look = (0.0, 0.0)
        if 3.6 <= t < 5.0:
            look = keyframes(t, [(3.6, (-1.0, 0.0)), (4.2, (-1.0, 0.0)), (4.4, (1.0, 0.0)), (4.9, (1.0, 0.0)), (5.0, (0.0, -0.3))])
        if 5.0 <= t:
            look = (0.0, -0.4) if t < 6.2 else (-0.6, 0.1)
            eye = 'surprised' if t < 5.6 else 'worried'
        op = talk(t, L_LINES, 'MATHEO')
        mth = 'talk' if op is not None else ('flat' if t < 3.4 else 'o')
        ground_shadow(cr, 0, 2, M_R, 0.45)
        matheo_head(cr, 0, -M_R * (1 - sq), M_R, eye, mth, look, sx=1 + sq, sy=1 - sq,
                    open_amt=op if op is not None else 0.7, blink=pulse(t, 6.6))
        cr.restore()
        if 3.5 <= t < 4.9:  # miradas: «?» chiquitos
            sx, sy = cam.to_screen(M_R * 0.9, -M_R * 2.2)
            bubble(cr, sx, sy, 42, '?', seg(t, 3.5, 3.7) * (1 - seg(t, 4.6, 4.9)))
        say(cr, cam, t, L_LINES, 'MATHEO', 0, -M_R * 2 - 10)
        vignette(cr, 0.5)
        k = 1 - ease(seg(t, 0.3, 3.8))
        red_screen(cr, k)
        red_motes(cr, t, k * 1.4 if k > 0.05 else 0)
        fade(cr, seg(t, L_CUT - 0.35, L_CUT))
        return
    # --- mundo humano, un rato antes: el taxi
    tx = taxi_x(t)
    cam = cam_kf(t, [(L_CUT, (tx + 120, -260.0, 1.1)), (TAXI_STOP, (tx + 120, -250.0, 1.2))],
                 fn=lambda v: v, shake_amt=(10 if t > 13.6 else 0))
    cam.cx = tx + 120 + (40 if t > TAXI_STOP else 0) * seg(t, TAXI_STOP, TAXI_STOP + 0.6)
    street_bg(cr, t, cam, night=0.15)
    cr.save()
    cam.apply(cr)
    op = talk(t, L_LINES, 'RAMIRO')
    reye, rmth, rlook = 'happy', 'smile', (-0.6, 0.0)
    if t >= 12.2:
        reye, rmth, rlook = 'surprised', 'o', (1.0, 0.0)
    if t >= 12.8:
        reye = 'bang'
    if op is not None:
        rmth = 'talk'
    if t >= 13.8:
        rmth = 'scream'
    ground_shadow(cr, tx, 4, 230, 0.3)
    cr.save()
    bounce = math.sin(t * 20) * 2.5 if t < TAXI_STOP else 0
    tilt = -0.04 * pulse(t, TAXI_STOP + 0.3, 0.6)
    cr.translate(tx, bounce)
    cr.rotate(tilt)
    cr.translate(-tx, 0)
    draw_taxi(cr, tx, t, face_ramiro(reye, rmth, rlook, op if op is not None else 1.0), moving=t < TAXI_STOP)
    cr.restore()
    cr.restore()
    say(cr, cam, t, L_LINES, 'RAMIRO', tx - 75, -300)
    # resplandor rojo que se acerca desde la derecha
    rl = seg(t, 11.8, 13.8)
    if rl > 0:
        cr.save()
        cr.set_operator(cairo.OPERATOR_ADD)
        g = cairo.LinearGradient(W, 0, W * 0.2, 0)
        g.add_color_stop_rgba(0, 1, 0.1, 0.15, 0.7 * rl)
        g.add_color_stop_rgba(1, 1, 0.1, 0.15, 0)
        cr.set_source(g)
        cr.paint()
        cr.restore()
    if 12.4 <= t < 13.6:
        sx, sy = cam.to_screen(tx + 220, -330)
        bubble(cr, sx, sy, 46, '!', seg(t, 12.4, 12.55) * (1 - seg(t, 12.6, 12.8)))
    if t >= 13.8:  # la ola entra desde la derecha
        fx = lerp(-300, W + 700, ease(seg(t, 13.8, 14.8)))
        cr.save()
        cr.translate(W, 0)
        cr.scale(-1, 1)
        red_wave(cr, fx, t)
        cr.restore()
    if L_CUT + 0.2 <= t < 10.6:
        letterbox_text(cr, 'Un rato antes…', seg(t, L_CUT + 0.2, L_CUT + 0.6) * (1 - seg(t, 10.2, 10.6)))
    vignette(cr, 0.35)
    fade(cr, 1 - seg(t, L_CUT, L_CUT + 0.4))
    red_screen(cr, seg(t, 14.7, 15.0))


def l_sound(au, t0):
    # Laberinto: aire raro, campanitas lejanas
    au.drone(t0 + 0.0, 8.4, 0.12, root=49)
    au.note(t0 + 0.0, 61, 8.0, 'pad', 0.06)
    for i, n in enumerate((80, 75, 83, 78, 85, 73)):
        au.note(t0 + 1.0 + i * 1.1, n, 1.5, 'musicbox', 0.04, pan=(-0.6 if i % 2 else 0.6))
    au.whoosh(t0 + 0.3, 3.0, 2000, 300, 0.12)
    au.boing(t0 + 3.0, 0.15, 220, 420)
    au.blip(t0 + 3.55, 1100, 0.12)
    au.blip(t0 + 4.4, 1200, 0.12)
    # taxi: motor + radio alegre
    a = t0 + L_CUT
    au.rumble(a, TAXI_STOP - L_CUT + 0.4, 0.12, 0.2)
    mel = [(0, 72, 0.5), (0.5, 76, 0.5), (1, 79, 0.5), (1.5, 76, 0.5), (2, 74, 0.5), (2.5, 77, 0.5), (3, 81, 1)]
    for rep in range(3):
        au.seq(a + 0.3 + rep * 1.8, 132, mel, 'pluck', 0.06, until=t0 + 12.4, pan=-0.3)
    au.drums(a + 0.3, 132, 3, 'x.h.o.h.', 0.05, until=t0 + 12.4)
    # resplandor y ola
    au.tension(t0 + 11.8, 2.0, 120, 0.16)
    au.blip(t0 + 12.4, 1300, 0.18)
    au.creak(t0 + TAXI_STOP, 0.8, 0.25)
    au.roar(t0 + 13.3, 1.8, 0.45)
    au.whoosh(t0 + 13.8, 1.0, 300, 3000, 0.45)
    au.hit(t0 + 14.7, 0.4, 41)


SCENES.append(Scene('laberinto', 15.0, l_draw, l_sound, L_LINES))

# ====================================================================== 9. NACE EXE
EX = 2600.0   # otro rincón del Laberinto
E_LAND = 2.4
E_FLASH = 5.6
E_LINES = [
    (1.1, 2.4, 'OR', '¡AAAY!', ['>0<', '!!']),
    (7.2, 9.6, 'EXE', 'Ya no soy un pedazo de nadie…', [['or', 'arrow', 'exe'], ['exe', ':)']]),
    (10.0, 12.2, 'EXE', '¡ES MOMENTO… DEL EXE!', [['...'], ['>:)', '!!']]),
]


def e_draw(cr, t):
    cam = cam_kf(t, [(0, (EX, -520.0, 0.85)), (E_LAND, (EX, -230.0, 1.05)), (4.0, (EX, -190.0, 1.3)),
                     (E_FLASH, (EX, -180.0, 1.45)), (9.6, (EX, -170.0, 1.55)), (10.6, (EX, -200.0, 1.25)),
                     (14.0, (EX, -190.0, 1.4))],
                 shake_amt=(14 if E_LAND <= t < E_LAND + 0.4 else (6 if 4.0 <= t < E_FLASH else (8 if 10.6 <= t < 11.2 else 0))))
    laberinto_bg(cr, t, cam)
    # aura roja de fondo cuando grita su nombre
    burst = seg(t, 10.6, 11.0) * (1 - seg(t, 12.6, 13.4))
    if burst > 0:
        sx, sy = cam.to_screen(EX, -OR_R)
        cr.save()
        cr.translate(sx, sy)
        for i in range(18):
            a = i * 2 * math.pi / 18 + t * 0.4
            cr.move_to(0, 0)
            cr.arc(0, 0, 1600, a, a + 0.12)
            cr.close_path()
        cr.set_source_rgba(1, 0.15, 0.2, 0.25 * burst)
        cr.fill()
        cr.restore()
        text(cr, 'EXE', sx, sy + 150 * cam.z, 520 * (0.8 + 0.2 * ease_out_back(seg(t, 10.6, 11.0))),
             hexc('ff2b3a'), outline=INK, alpha=burst * 0.55)
    cr.save()
    cam.apply(cr)
    r = OR_R
    if t < E_LAND:
        k = seg(t, 0.4, E_LAND)
        y = lerp(-1500, -r, k * k)
        cr.save()
        cr.translate(EX, y)
        cr.rotate(t * 10)
        or_head(cr, 0, 0, r, 'scream', (0.0, -1.0), open_amt=0.9, glow=0)
        cr.restore()
        # estela
        cr.set_line_width(8)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in (-1, 0, 1):
            cr.move_to(EX + i * 50, y - r - 40)
            cr.line_to(EX + i * 50, y - r - 260)
            cr.set_source_rgba(1, 1, 1, 0.5 * (k > 0.1))
            cr.stroke()
    else:
        sq = 0.3 * math.exp(-(t - E_LAND) * 7) * math.cos((t - E_LAND) * 22)
        aura = seg(t, 4.0, E_FLASH) if t < E_FLASH else max(0.35, 1 - seg(t, E_FLASH, 7.0) * 0.65)
        if t >= 10.6:
            aura = 1.0 * (1 - seg(t, 12.4, 13.0))
        invis = seg(t, 12.4, 13.6)
        ground_shadow(cr, EX, 2, r * (1 - 0.6 * invis), 0.45)
        op = talk(t, E_LINES, 'EXE')
        if t < E_FLASH:
            look = (0.0, 0.0) if t < 3.4 else ((0.0, 1.0) if t < 4.0 else (0.0, -0.3))
            mth = 'wavy' if t < 3.4 else ('o' if t < 4.6 else 'scream')
            tr = seg(t, 4.0, E_FLASH)
            shk = shake(t, 8 * tr, 50)[0]
            for k_ in range(3):
                circle(cr, EX, -r, r * (1.15 + 0.2 * k_) * (1 + 0.1 * math.sin(t * 12 + k_)))
                cr.set_source_rgba(1, 0.1, 0.15, 0.14 * tr / (k_ + 1))
                cr.fill()
            or_head(cr, EX + shk, -r * (1 - sq), r, mth, look, glow=0, sx=1 + sq, sy=1 - sq, open_amt=0.8)
            # rojo que lo va llenando (de abajo hacia arriba)
            if tr > 0:
                cr.save()
                circle(cr, EX + shk, -r, r)
                cr.clip()
                cr.rectangle(EX - r * 1.2, -r + r - 2 * r * tr, r * 2.4, 2 * r * tr + 4)
                cr.set_source_rgba(0.95, 0.1, 0.18, 0.55 * tr)
                cr.fill()
                cr.restore()
            if 3.0 <= t < 4.0:
                dizzy_stars(cr, EX, -r * 1.4, r, t, 1 - seg(t, 3.6, 4.0))
        else:
            look = (0.0, 1.0) if t < 6.6 else ((0.4, -0.1) if t < 10.0 else (0.0, -0.2))
            mth = 'o' if t < 6.6 else 'grin'
            if op is not None:
                mth = 'talk' if t < 10.6 else 'scream'
            if t >= 12.2:
                mth = 'grin'
            exe_head(cr, EX, -r, r, mth, look, open_amt=op if op is not None else 1.0,
                     aura=aura, invisible=invis, alpha=1 - 0.35 * invis)
    cr.restore()
    say(cr, cam, t, E_LINES, 'OR', EX, -lerp(1500, r, seg(t, 0.4, E_LAND) ** 2) - r - 20 if t < E_LAND else -2 * r - 20)
    say(cr, cam, t, E_LINES, 'EXE', EX, -2 * r - 20)
    # polvo del aterrizaje
    if E_LAND <= t < E_LAND + 1.0:
        k = seg(t, E_LAND, E_LAND + 1.0)
        for i in range(9):
            sx, sy = cam.to_screen(EX + (i - 4) * 70 * (0.5 + k), -10 - k * 50 * (1 + i % 2))
            circle(cr, sx, sy, (26 * (1 - k) + 6) * cam.z)
            cr.set_source_rgba(0.75, 0.6, 0.9, 0.55 * (1 - k))
            cr.fill()
    red_light(cr, cam, EX, -r, seg(t, 4.0, E_FLASH) * 0.8 + (0.6 if t >= 10.6 else 0) * (1 - seg(t, 12.4, 13.0)), 700)
    fl = pulse(t, E_FLASH, 0.5)
    if fl:
        cr.set_source_rgba(1, 0.95, 0.95, fl)
        cr.paint()
    if 12.9 <= t < 14.0:  # «shh»: guiño de que se volvió invisible
        sx, sy = cam.to_screen(EX + r * 0.9, -r * 2.1)
        speech(cr, sx, sy, ['>:)', 'eye', 'no'], 1 - seg(t, 13.7, 14.0), seg(t, 12.9, 13.1))
    vignette(cr, 0.55)
    red_screen(cr, 1 - ease(seg(t, 0.0, 0.6)))
    fade(cr, seg(t, 13.6, 14.0))


def e_sound(au, t0):
    au.whoosh(t0 + 0.3, 2.2, 3000, 300, 0.4)
    au.thud(t0 + E_LAND, 0.9)
    au.hit(t0 + E_LAND, 0.3, 49)
    au.boing(t0 + 3.0, 0.12, 300, 200)
    au.tension(t0 + 4.0, E_FLASH - 4.0, 110, 0.22)
    au.rumble(t0 + 4.0, E_FLASH - 4.0 + 0.3, 0.3, 0.4)
    au.zap(t0 + E_FLASH, 0.5)
    au.hit(t0 + E_FLASH, 0.5, 41)
    au.sparkle(t0 + E_FLASH, 1.5, 0.06, 7)
    # tema de Exe: órgano malvado
    for i, n in enumerate((45, 48, 44, 47)):
        au.note(t0 + 6.6 + i * 0.95, n, 1.0, 'organ', 0.12)
        au.note(t0 + 6.6 + i * 0.95, n + 12, 1.0, 'organ', 0.06)
    au.drums(t0 + 6.6, 126, 2, 'x...x...', 0.12, until=t0 + 10.4)
    au.hit(t0 + 10.6, 0.55, 37)
    au.roar(t0 + 10.6, 1.6, 0.25)
    for i, n in enumerate((57, 60, 64, 63)):
        au.note(t0 + 10.6 + i * 0.25, n, 0.8 if i < 3 else 1.6, 'saw', 0.1)
    au.whoosh(t0 + 12.4, 1.2, 1500, 300, 0.15)
    au.blip(t0 + 12.95, 700, 0.15)


SCENES.append(Scene('exe', 14.0, e_draw, e_sound, E_LINES))

# ====================================================================== 10. ¿CUÁL ES LA TUYA?
RX = 0.0          # Ramiro
RH = 340.0        # altura de Ramiro
PX = 470.0        # dónde se queda Matheo
DX, DW, DH = 800.0, 220.0, 400.0   # la puerta 62 P20 (esquina inferior izquierda)
DCX = DX + DW / 2
P_LINES = [
    (3.0, 5.4, 'RAMIRO', '¿Matheo? ¿Sos vos? ¿Qué es esto?', [['head', '?'], ['door', '0-0', '?']]),
    (5.8, 9.4, 'MATHEO', '¡¿Ramiro?! No sé… Hay puertas por todos lados. Y detrás mío, más.',
     [['!?'], ['door', 'door', 'door'], ['arrow', 'door', '-_-']]),
    (9.8, 12.6, 'RAMIRO', 'Yo volvía a casa en el taxi y… ¡pum! Aparecí acá.', [['taxi', 'house'], ['boom', '!'], ['door', ':(']]),
    (13.0, 15.8, 'MATHEO', 'Bueno, lo único que importa: ¿por cuál entraste vos? ¿Cuál es la tuya?', [['...'], ['door', '?']]),
    (16.2, 17.0, 'RAMIRO', 'Esta.', ['arrow', 'door']),
    (18.8, 20.4, 'MATHEO', '¡62 P20! ¡Es nuestro edificio!', [['!!'], ['house', ':D']]),
    (20.8, 22.4, 'MATHEO', '¡Abu, aguantá! ¡Voy a buscar ayuda!', [['abuela', '!'], ['run', 'house']]),
    (23.8, 24.5, 'EXE', '¡Por fin!', ['>:)', '!']),
    (25.6, 27.8, 'RAMIRO', '¡Eh! ¡ESPÉRENME!', [['!'], ['>0<', 'door']]),
]
D_OPEN, M_JUMP, M_IN, EXE_IN, SLAM = 21.4, 22.6, 23.6, 24.3, 24.6


def p_matheo(t):
    """(x, dy, sx, sy, scale, alpha)"""
    if t < 2.6:
        x, dy, sx, sy = hop(t, 0.0, 2.6, 1700, PX, 0.42, 45)
        return x, dy, sx, sy, 1.0, 1.0
    if t < M_JUMP:
        dy = -abs(math.sin(seg(t, 18.8, 19.6) * math.pi * 2)) * 60 if 18.8 <= t < 19.6 else 0
        return PX, dy, 1, 1, 1.0, 1.0
    k = seg(t, M_JUMP, M_IN)
    x = lerp(PX, DCX, ease(k))
    dy = -math.sin(k * math.pi) * 160 - DH * 0.3 * ease(k)
    sc = 1 - 0.55 * ease(seg(t, M_JUMP + 0.5, M_IN))
    return x, dy, 1, 1, sc, 1 - seg(t, M_IN - 0.2, M_IN)


def p_exe(t):
    """Exe invisible: cruza la pantalla de izquierda a derecha y se cuela por la puerta."""
    k = seg(t, 23.2, EXE_IN)
    x = lerp(-1300, DCX, ease(k))
    y = -OR_R * 0.8 - math.sin(k * math.pi) * 120 - DH * 0.25 * k
    return x, y, (1 - 0.5 * seg(t, EXE_IN - 0.25, EXE_IN))


def p_draw(cr, t):
    if t < 2.6:
        cam = cam_kf(t, [(0, (900.0, -230.0, 1.0)), (2.6, (260.0, -220.0, 1.05))])
    elif t < 16.4:
        cam = cam_kf(t, [(2.6, (260.0, -220.0, 1.05)), (5.8, (230.0, -210.0, 1.15)), (13.0, (250.0, -210.0, 1.15)),
                         (16.4, (380.0, -220.0, 1.05))])
    elif t < 18.6:
        cam = cam_kf(t, [(16.4, (380.0, -220.0, 1.05)), (17.6, (DCX, -DH * 0.62, 2.1)), (18.6, (DCX, -DH * 0.62, 2.2))])
    elif t < SLAM:
        cam = cam_kf(t, [(18.6, (480.0, -220.0, 1.15)), (22.6, (520.0, -230.0, 1.1)), (SLAM, (450.0, -230.0, 1.0))])
    elif t < 28.4:
        cam = cam_kf(t, [(SLAM, (450.0, -230.0, 1.0)), (26.0, (600.0, -220.0, 1.15)), (28.4, (650.0, -220.0, 1.2))],
                     shake_amt=(12 if SLAM <= t < SLAM + 0.35 else 0))
    else:
        cam = cam_kf(t, [(28.4, (650.0, -220.0, 1.2)), (32.0, (600.0, -400.0, 0.5))])
    laberinto_bg(cr, t, cam, special={'62': DX})
    cr.save()
    cam.apply(cr)
    # puerta 62 P20
    oa = ease(seg(t, D_OPEN, D_OPEN + 0.6))
    if t >= SLAM:
        oa = 1 - ease_out(seg(t, SLAM, SLAM + 0.15))
    door_glow(cr, DX, 0, DW, DH, oa)
    door(cr, DX, 0, DW, DH, hexc('7a4a2a'), '62\nP20', open_amt=oa, font_size=44,
         dark=hexc('fff3c4') if oa > 0 else None)
    # Ramiro
    op = talk(t, P_LINES, 'RAMIRO')
    rx = RX
    facing = -1 if t < 2.4 else 1
    reye, rmth, rlook = 'normal', 'sad', (-1.0, 0.0)
    arm_l, arm_r = (0.35,), (0.35,)
    walk = 0.0
    if t >= 2.4:
        reye, rlook = 'bang', (1.0, 0.0)
    if 9.8 <= t < 12.6:
        arm_l, arm_r = (1.2 + 0.5 * math.sin(t * 6),), (1.2 + 0.5 * math.sin(t * 6 + 1),)
        if t > 11.2:
            reye = 'surprised'
    if 16.2 <= t < 19.0:
        arm_r = (lerp(0.35, 1.75, ease(seg(t, 16.0, 16.3))),)
    if 23.0 <= t < SLAM:  # el viento de Exe lo hace girar
        rlook = keyframes(t, [(23.0, (1.0, 0.0)), (23.5, (-1.0, 0.0)), (24.0, (1.0, 0.0))])
        reye = 'surprised'
        arm_l, arm_r = (0.9,), (0.9,)
    if t >= SLAM:
        reye = 'bang'
        if t < 25.6:
            rx = RX
        else:
            k = seg(t, 25.6, 26.6)
            rx = lerp(RX, DX - 120, ease(k))
            walk = (t * 2.2) % 1 if k < 1 else 0
        if t >= 26.6:
            arm_r = (2.0 + 0.5 * abs(math.sin(t * 12)),)  # golpea la puerta
        if t >= 28.4:
            reye, rmth = 'sad', 'sad'
            arm_r = (0.35,)
    if op is not None:
        rmth = 'talk' if t < 25.6 else 'scream'
    ground_shadow(cr, rx, 4, 80)
    dx_wind = shake(t, 6, 40)[0] if 23.2 <= t < 24.2 else 0
    ramiro_human(cr, rx + dx_wind, 0, RH, face=face_ramiro(reye, rmth, rlook, op if op is not None else 1.0),
                 arm_l=arm_l, arm_r=arm_r, facing=facing, walk=walk)
    # Matheo
    mx, mdy, msx, msy, msc, mal = p_matheo(t)
    if mal > 0:
        opm = talk(t, P_LINES, 'MATHEO')
        meye, mmth, mlook = 'worried', 'flat', (-1.0, 0.0)
        if t >= 2.6:
            meye, mmth = 'surprised', 'o'
        if 5.8 <= t < 18.6:
            meye, mmth = 'worried', 'sad'
            if 7.6 <= t < 9.4:
                mlook = (1.0, 0.0)  # mira las puertas detrás suyo
        if 16.4 <= t < 18.6:
            meye, mlook = 'surprised', (1.0, -0.4)
        if 18.6 <= t:
            meye, mmth, mlook = 'happy', 'smile', (-1.0, 0.0)
        if 20.8 <= t:
            meye, mlook = 'angry', (1.0, 0.0)
        if opm is not None:
            mmth = 'talk'
        r = M_R * msc
        ground_shadow(cr, mx, 2, r, 0.45 * mal)
        matheo_head(cr, mx, -r + mdy, r, meye, mmth, mlook, sx=msx, sy=msy, alpha=mal,
                    open_amt=opm if opm is not None else 1.0, blink=pulse(t, 11.0))
    # Exe invisible
    if 23.2 <= t < EXE_IN:
        ex, ey, esc = p_exe(t)
        for i in range(4):  # estela
            cr.set_line_width(8)
            cr.move_to(ex - OR_R * esc * 1.1 - i * 40, ey + (i - 1.5) * 30)
            cr.line_to(ex - OR_R * esc * 1.1 - i * 40 - 200, ey + (i - 1.5) * 30)
            cr.set_source_rgba(1, 0.75, 0.75, 0.35)
            cr.stroke()
        exe_head(cr, ex, ey, OR_R * 0.9 * esc, 'grin', (1.0, 0.0), invisible=1.0, alpha=0.8)
    cr.restore()
    # globos
    if 2.4 <= t < 3.0:
        sx, sy = cam.to_screen(RX + 70, -RH - 40)
        bubble(cr, sx, sy, 46, '!', seg(t, 2.4, 2.55))
    say(cr, cam, t, P_LINES, 'RAMIRO', rx, -RH - 15)
    say(cr, cam, t, P_LINES, 'MATHEO', mx, -2 * M_R * msc + mdy - 15)
    if 23.2 <= t < EXE_IN + 0.5:
        ex, ey, esc = p_exe(min(t, EXE_IN - 0.01))
        say(cr, cam, t, P_LINES, 'EXE', ex, ey - OR_R * esc - 10)
    if 28.8 <= t:  # solo entre las puertas
        sx, sy = cam.to_screen(rx, -RH - 15)
        speech(cr, sx, sy, ['._.'], 1 - seg(t, 31.0, 31.6), seg(t, 28.8, 29.0), 64)
    vignette(cr, 0.5)
    fade(cr, 1 - seg(t, 0, 0.4))
    fade(cr, seg(t, 30.8, 32.0))


def p_sound(au, t0):
    # tema del Laberinto (misterio suave)
    mel = [(0, 69, 1), (1, 72, 1), (2, 76, 1), (3, 74, 1), (4, 69, 1), (5, 71, 1), (6, 72, 2)]
    for rep in range(3):
        au.seq(t0 + 0.5 + rep * 7.0, 60 * 8 / 7.0, mel, 'musicbox', 0.05)
    au.note(t0, 45, 16.0, 'pad', 0.07)
    au.note(t0 + 16.0, 41, 5.0, 'pad', 0.07)
    for i in range(6):
        au.boing(t0 + i * 0.42, 0.1, 300, 600)
    au.blip(t0 + 2.4, 1300, 0.18)
    au.bell(t0 + 17.6, 880, 0.15, 1.5)
    au.bell(t0 + 18.8, 1175, 0.15, 1.2)
    # alegría: ¡es nuestro edificio!
    au.seq(t0 + 18.8, 140, [(0, 72, 0.5), (0.5, 76, 0.5), (1, 79, 0.5), (1.5, 84, 1)], 'pluck', 0.12)
    au.creak(t0 + D_OPEN, 0.6, 0.25)
    au.sparkle(t0 + D_OPEN + 0.3, 1.5, 0.05, 4)
    au.boing(t0 + M_JUMP, 0.2, 200, 700)
    au.whoosh(t0 + M_IN - 0.3, 0.5, 600, 2500, 0.2)
    au.whoosh(t0 + 23.2, 1.0, 200, 2400, 0.35)
    au.door_slam(t0 + SLAM, 0.7)
    au.hit(t0 + SLAM, 0.2, 55)
    for b in np.arange(26.7, 28.4, 0.32):
        au.thump(t0 + b, 0.5)
    # soledad
    au.seq(t0 + 28.6, 70, [(0, 76, 1), (1, 74, 1), (2, 72, 1), (3, 71, 2)], 'musicbox', 0.07)
    au.note(t0 + 28.6, 40, 3.4, 'pad', 0.08)


SCENES.append(Scene('puertas', 32.0, p_draw, p_sound, P_LINES))


# ====================================================================== main
def main():
    args = sys.argv[1:]
    if args and args[0] == 'preview':
        times = [float(v) for v in args[1].split(',')]
        for p in preview(SCENES, times, args[2]):
            print(p)
        return
    if args and args[0] == 'render':
        out = args[1] if len(args) > 1 else os.path.join(HERE, '..', 'video', 'CABEZAS_parte1_avance3.mp4')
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
