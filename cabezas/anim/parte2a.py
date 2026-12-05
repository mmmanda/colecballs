"""CABEZAS - Parte 2 «El otro Matheo», tramo A. Empieza y termina en negro (para unir en CapCut).

Uso: python3 parte2a.py | render [salida.mp4] | preview T1,T2,... prefijo
"""
import math, os, sys, random
import numpy as np
import cairo
sys.path.insert(0, os.path.dirname(__file__))
from cab import *
from engine import *
import minipiloto as mp
from minipiloto import clamp, seg, ease, ease_out, ease_out_back, lerp, keyframes, pulse, shake, vignette, bubble, steam
import parte1 as p1
import parte1b as p1b
import parte1c as p1c
from parte1 import hop, head_world, red_light, OR_R

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = []
M_R = 105.0
AZUL_C = hexc('2f6fe0')
VISOR = hexc('8fe3f0')


# ---------------------------------------------------------------- personajes nuevos
def visor(cr, x, y, r, color=VISOR, alpha=1.0, look=0.0):
    vx = x + look * r * 0.18
    rrect(cr, vx - r * 0.62, y - r * 0.45, r * 1.24, r * 0.6, r * 0.28)
    g = cairo.LinearGradient(0, y - r * 0.45, 0, y + r * 0.15)
    g.add_color_stop_rgba(0, *lighten(color, 0.25)[:3], alpha)
    g.add_color_stop_rgba(1, *darken(color, 0.2)[:3], alpha)
    cr.set_source(g)
    cr.fill_preserve()
    cr.set_line_width(r * 0.07)
    setc(cr, INK, alpha)
    cr.stroke()
    ellipse(cr, vx - r * 0.28, y - r * 0.28, r * 0.2, r * 0.07)
    cr.set_source_rgba(1, 1, 1, 0.7 * alpha)
    cr.fill()


def agent_ball(cr, x, y, r, look=0.0, alpha=1.0, sx=1.0, sy=1.0, open_amt=None):
    """El Agente convertido en cabeza: bola negra con visor gris."""
    shaded_ball(cr, x, y, r, hexc('2a2b33'), hexc('15151b'), alpha, sx=sx, sy=sy)
    visor(cr, x, y, r, hexc('8b919c'), alpha, look)
    if open_amt is not None:
        mouth(cr, x, y + r * 0.1, r * 0.8, 'talk', alpha=alpha, open_amt=open_amt, color=hexc('c9c9d2'))
    else:
        mouth(cr, x, y + r * 0.12, r * 0.8, 'flat', alpha=alpha, color=hexc('c9c9d2'))


def azul_ball(cr, x, y, r, look=0.0, alpha=1.0, sx=1.0, sy=1.0):
    """Azul (astronautita) en el mundo de las cabezas: bola azul con visor."""
    shaded_ball(cr, x, y, r, AZUL_C, darken(AZUL_C, 0.25), alpha, sx=sx, sy=sy)
    visor(cr, x, y, r, VISOR, alpha, look)
    # antenita
    cr.set_line_width(r * 0.06)
    setc(cr, INK, alpha)
    cr.move_to(x + r * 0.3, y - r * 0.92)
    cr.line_to(x + r * 0.45, y - r * 1.3)
    cr.stroke()
    circle(cr, x + r * 0.45, y - r * 1.3, r * 0.1)
    fill_stroke(cr, hexc('ffd23a'), r * 0.04, alpha=alpha)


def exe_drain(cr, x, y, r, k, t, mth='o', look=(0, 0)):
    """Exe perdiendo el rojo: k=0 rojo, k=1 forma OR."""
    or_head(cr, x, y, r, mth, look, glow=0)
    if k < 1:
        cr.save()
        cr.push_group()
        exe_head(cr, x, y, r, mth, look)
        cr.pop_group_to_source()
        # el rojo «baja»: se recorta desde arriba
        cr.rectangle(x - r * 1.5, y - r * 1.2 + 2.4 * r * ease(k), r * 3, r * 3)
        cr.clip()
        cr.paint()
        cr.restore()
    if 0 < k < 1.3:
        rr = random.Random(3)
        for i in range(7):
            ph = (t * 1.3 + rr.random()) % 1
            dx = rr.uniform(-0.7, 0.7) * r
            circle(cr, x + dx, y + r * 0.9 + ph * 120, r * 0.07 * (1 - ph))
            setc(cr, RED, 1 - ph)
            cr.fill()


def flash_title(cr, s, alpha):
    text(cr, s, W / 2, H - 70, 44, WHITE, outline=INK, alpha=alpha)


# ====================================================================== 0. TÍTULO
def s0_draw(cr, t):
    mp.title_card(cr, t, 0.0, 6.0, sub='Parte 2 · «El otro Matheo»')


SCENES.append(Scene('titulo', 6.0, s0_draw, p1.s0_sound))

# ====================================================================== 1. ANTERIORMENTE
RECAP = [  # (módulo, escena, tiempo local)
    (p1, 'despertar', 17.5), (p1, 'gema', 12.4), (p1, 'tsunami', 13.0),
    (p1b, 'exe', 11.0), (p1b, 'puertas', 23.9), (p1c, 'puerta_d', 19.0), (p1c, 'agente', 18.0),
]
R_CUT = 2.2


def _scene(mod, name):
    return next(s for s in mod.SCENES if s.name == name)


def r_draw(cr, t):
    i = min(int(t / R_CUT), len(RECAP) - 1)
    mod, name, lt = RECAP[i]
    cr.save()
    k = (t - i * R_CUT) / R_CUT
    z = 1.0 + 0.06 * k
    cr.translate(W / 2, H / 2)
    cr.scale(z, z)
    cr.translate(-W / 2, -H / 2)
    _scene(mod, name).draw(cr, lt + k * 0.6)
    cr.restore()
    # tinte de recuerdo
    cr.set_source_rgba(0.12, 0.08, 0.2, 0.35)
    cr.paint()
    a = 1 - abs(k - 0.5) * 2
    cr.set_source_rgba(1, 1, 1, 0.5 * pulse(t - i * R_CUT, 0.0, 0.25))
    cr.paint()
    letterbox_text(cr, 'Anteriormente en CABEZAS…', 1.0)
    fade(cr, 1 - seg(t, 0, 0.4))
    fade(cr, seg(t, len(RECAP) * R_CUT - 0.4, len(RECAP) * R_CUT))


def r_sound(au, t0):
    au.drone(t0, len(RECAP) * R_CUT, 0.08)
    for i in range(len(RECAP)):
        au.whoosh(t0 + i * R_CUT, 0.4, 300, 2500, 0.15)
        au.thump(t0 + i * R_CUT, 0.35)


SCENES.append(Scene('anteriormente', len(RECAP) * R_CUT, r_draw, r_sound))

# ====================================================================== 2. EL AGENTE CRUZA
G_LINES = [
    (8.0, 11.0, 'AGENTE', '¿Qué…? ¡¿Ahora YO también soy una criatura?!', [['?'], ['head', '!?', '0-0']]),
    (16.0, 18.0, 'AGENTE', 'Tengo que encontrarlas.', ['head', 'exe', '-_-']),
]
AGX = 0.0


def g_draw(cr, t):
    if t < 4.4:
        cam = cam_kf(t, [(0, (-200.0, -330.0, 0.85)), (4.4, (-450.0, -320.0, 1.1))])
        p1c.lab_bg(cr, t + 30, cam, door_d=seg(t, 0.4, 1.0), door_d_draw=1.0)
        cr.save()
        cam.apply(cr)
        p1c.capsule(cr, p1c.CAP_X, t, 1.0, broken=1.0)
        ax = lerp(60, p1c.DD_X + 120, ease(seg(t, 0.6, 3.6)))
        al = 1 - seg(t, 3.4, 3.9)
        p1c.agente(cr, ax, 0, p1c.AG_H, arm_r=(1.0,), arm_l=(0.35,), cup=True, facing=-1,
                   walk=(t * 1.8) % 1 if t < 3.6 else 0, alpha=al)
        cr.restore()
        vignette(cr, 0.5)
        fade(cr, 1 - seg(t, 0, 0.5))
        cr.set_source_rgba(1, 0.9, 0.9, seg(t, 3.7, 4.4))
        cr.paint()
        return
    cam = cam_kf(t, [(4.4, (AGX, -200.0, 1.1)), (8.0, (AGX, -180.0, 1.5)), (11.0, (AGX, -180.0, 1.6)),
                     (15.0, (AGX, -190.0, 1.4)), (22.0, (AGX + 200, -200.0, 1.2))],
                 shake_amt=(10 if 8.6 < t < 9.6 else 0))
    head_world(cr, t, cam)
    cr.save()
    cam.apply(cr)
    r = M_R
    k = seg(t, 4.6, 5.4)
    y = lerp(-1200, -r, k * k)
    sq = 0.25 * pulse(t, 5.45, 0.35)
    x = AGX
    if t >= 18.4:
        x, dy, sx_, sy_ = hop(t, 18.4, 21.0, AGX, AGX + 900, 0.45, 40)
        y = -r + dy
    op = talk(t, G_LINES, 'AGENTE')
    look = 0.0
    if 5.8 <= t < 8.0:
        look = keyframes(t, [(5.8, -1.0), (6.6, 1.0), (7.4, 0.0)])
    ground_shadow(cr, x, 2, r, 0.45 * k)
    agent_ball(cr, x, y, r, look, sx=1 + sq, sy=1 - sq, open_amt=op)
    # el café cae a su lado
    ck = seg(t, 5.0, 5.9)
    cyy = lerp(-1100, -24, ck * ck)
    cr.save()
    cr.translate(x - 170, cyy)
    cr.rotate(ck * 2.4 if ck < 1 else 1.57)
    rrect(cr, -16, -24, 32, 44, 5)
    fill_stroke(cr, WHITE, 4)
    cr.restore()
    if t >= 5.9:
        ellipse(cr, x - 220, -6, 70 * seg(t, 5.9, 6.8), 12 * seg(t, 5.9, 6.8))
        setc(cr, hexc('6b3e1f'))
        cr.fill()
    cr.restore()
    say(cr, cam, t, G_LINES, 'AGENTE', x, y - r - 15)
    # recuerdos: las dos criaturas
    for (t0, kind) in ((11.6, 'm'), (13.2, 'e')):
        a = seg(t, t0, t0 + 0.15) * (1 - seg(t, t0 + 1.2, t0 + 1.4))
        if a > 0:
            cr.push_group()
            setc(cr, hexc('f2f2f2') if kind == 'm' else hexc('4a0008'))
            cr.paint()
            z = 1 + 0.15 * seg(t, t0, t0 + 1.4)
            if kind == 'm':
                matheo_head(cr, W / 2, H / 2 + 40, 330 * z, 'surprised', 'scream', open_amt=0.8)
            else:
                exe_head(cr, W / 2, H / 2 + 40, 330 * z, 'grin', aura=0.6)
            cr.pop_group_to_source()
            cr.paint_with_alpha(a)
    vignette(cr, 0.55)
    cr.set_source_rgba(1, 0.9, 0.9, 1 - seg(t, 4.4, 5.0))
    cr.paint()
    fade(cr, seg(t, 21.2, 22.0))


def g_sound(au, t0):
    au.drone(t0, 4.4, 0.08)
    au.creak(t0 + 0.4, 0.5, 0.2)
    for i in range(6):
        au.step(t0 + 0.6 + i * 0.5, 0.14)
    au.whoosh(t0 + 3.6, 0.9, 300, 3000, 0.35)
    au.zap(t0 + 4.4, 0.35)
    au.whoosh(t0 + 4.6, 0.8, 3000, 300, 0.3)
    au.thud(t0 + 5.45, 0.7)
    au.glass(t0 + 5.9, 0.15)
    au.plip(t0 + 6.0, 0.2)
    au.blip(t0 + 6.6, 1000, 0.12)
    au.hit(t0 + 8.6, 0.3, 55)
    au.tension(t0 + 8.0, 3.0, 160, 0.12)
    au.hit(t0 + 11.6, 0.35, 49)
    au.hit(t0 + 13.2, 0.35, 44)
    au.roar(t0 + 13.2, 1.2, 0.15)
    for i, n in enumerate((50, 53, 57)):
        au.note(t0 + 15.8 + i * 0.4, n, 0.9, 'bass', 0.12)
    for i in range(6):
        au.boing(t0 + 18.4 + i * 0.45, 0.1, 200, 400)


SCENES.append(Scene('agente_cruza', 22.0, g_draw, g_sound, G_LINES))

# ====================================================================== 3. DEL OTRO LADO
O_LINES = [
    (2.4, 4.6, 'AZUL', '¿Ese es… Rojo?', ['exe', '?']),
    (8.8, 10.4, 'AZUL', '¡¿Cambió de color?!', [['!?'], ['or', '!!']]),
    (11.6, 13.0, 'MATHEO', '¿Qué te pasa?', ['?', ':(']),
    (13.6, 16.6, 'EXE', 'Abrir esa puerta… me dejó vacío.', [['door', 'arrow'], ['or', '...']]),
    (17.2, 20.6, 'MATHEO', '¿Quién sos? ¿Por qué sos igual a mí?', [['or', '?'], ['head', 'or', '?']]),
    (21.6, 24.4, 'EXE', 'Yo… soy…', ['...']),
]
OM, OE, OS = -260.0, 260.0, 1250.0   # Matheo, Exe, esfera donde se esconde Azul
DRAIN = (6.2, 8.4)


def o_draw(cr, t):
    cam = cam_kf(t, [(0, (300.0, -200.0, 0.95)), (5.0, (500.0, -220.0, 1.0)), (11.0, (100.0, -190.0, 1.3)),
                     (21.0, (60.0, -185.0, 1.35)), (24.4, (OE, -190.0, 1.9)), (30.0, (OE, -190.0, 2.6))])
    head_world(cr, t, cam)
    cr.save()
    cam.apply(cr)
    # Azul detrás de la esfera
    peek = seg(t, 1.6, 2.2) * (1 - seg(t, 4.8, 5.3)) + seg(t, 8.4, 8.8) * (1 - seg(t, 10.4, 10.8))
    if peek > 0:
        azul_ball(cr, OS - 120 - 170 * ease(peek), -170, 70, look=-1.0)
    shaded_ball(cr, OS, -230, 230, hexc('8a86a8'), hexc('5c5878'))
    eyes(cr, OS, -230, 230, 'closed')
    mouth(cr, OS, -230, 230, 'flat')
    # Matheo
    opm = talk(t, O_LINES, 'MATHEO')
    meye, mmth, mlook = 'worried', 'flat', (1.0, 0.0)
    if DRAIN[0] <= t < 11.6:
        meye, mmth = 'surprised', 'o'
    if t >= 21.6:
        meye = 'worried'
    if opm is not None:
        mmth = 'talk'
    ground_shadow(cr, OM, 2, M_R, 0.45)
    matheo_head(cr, OM, -M_R, M_R, meye, mmth, mlook, open_amt=opm if opm is not None else 1.0,
                blink=pulse(t, 15.0))
    # Exe
    ope = talk(t, O_LINES, 'EXE')
    pant = abs(math.sin(t * 5)) * 8 if t < DRAIN[0] else 0
    k = seg(t, *DRAIN)
    mth = 'o' if t < 11 else 'flat'
    if ope is not None:
        mth = 'talk'
    elook = (-1.0, 0.2) if t > 11 else (0.0, 0.3)
    if 24.4 <= t:
        elook = (0.0, 0.0)
    ground_shadow(cr, OE, 2, OR_R * 0.9, 0.45)
    exe_drain(cr, OE, -OR_R * 0.9 - pant, OR_R * 0.9, k, t, mth, elook)
    cr.restore()
    say(cr, cam, t, O_LINES, 'AZUL', OS - 180, -260)
    say(cr, cam, t, O_LINES, 'MATHEO', OM, -2 * M_R - 15)
    say(cr, cam, t, O_LINES, 'EXE', OE, -2 * OR_R * 0.9 - 15)
    vignette(cr, 0.55)
    fade(cr, 1 - seg(t, 0, 0.6))
    # se funde al recuerdo (dorado)
    cr.set_source_rgba(1, 0.85, 0.45, seg(t, 27.0, 30.0))
    cr.paint()


def o_sound(au, t0):
    au.drone(t0, 30.0, 0.1)
    for i in range(10):
        au.heart(t0 + 0.3 + i * 0.55, 0.12)
    au.blip(t0 + 2.2, 1300, 0.1)
    au.whoosh(t0 + DRAIN[0], DRAIN[1] - DRAIN[0], 900, 150, 0.18)
    for i in range(6):
        au.plip(t0 + DRAIN[0] + i * 0.35, 0.15)
    au.blip(t0 + 8.6, 1300, 0.12)
    au.pop(t0 + 10.5, 0.15, 500)
    au.note(t0 + 11.6, 57, 9.0, 'pad', 0.07)
    au.note(t0 + 11.6, 64, 9.0, 'pad', 0.05)
    au.tension(t0 + 21.0, 6.0, 180, 0.12)
    au.sparkle(t0 + 26.5, 3.4, 0.06, 9)
    au.bell(t0 + 27.0, 784, 0.15, 3.0)


SCENES.append(Scene('otro_lado', 30.0, o_draw, o_sound, O_LINES))

# ====================================================================== 4. EL OTRO MATHEO (flashback)
F_LINES = [
    (1.0, 5.0, 'EXE (off)', 'Matheo… yo fui vos. Pero de otro universo.', [['or', 'arrow', 'matheo_h'], ['star', '?']]),
    (10.6, 13.2, 'EXE (off)', 'Hasta que agarré esa gema.', ['gem_r', '!']),
    (22.4, 25.6, 'EXE (off)', 'Me quemó. Me dejó en un pedazo.', [['boom', 'eye'], ['or', ':(']]),
]
FX, PED = -500.0, 450.0
GRAB = 13.4


def f_bg(cr, t, cam):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.25, 0.32, 0.14)
    g.add_color_stop_rgb(1, 0.55, 0.5, 0.2)
    cr.set_source(g)
    cr.paint()
    cr.save()
    cam.apply(cr, 0.3)
    for i in range(7):
        x = -1600 + i * 600
        circle(cr, x, -700 + (i % 2) * 120, 160 + (i % 3) * 50)
        cr.set_source_rgba(1, 0.95, 0.6, 0.08)
        cr.fill()
    cr.restore()
    cr.save()
    cam.apply(cr)
    cr.rectangle(-5000, 0, 10000, 3000)
    setc(cr, hexc('4d5a1e'))
    cr.fill()
    cr.move_to(-5000, 0)
    cr.line_to(5000, 0)
    cr.set_line_width(5)
    setc(cr, INK)
    cr.stroke()
    cr.restore()


def f_draw(cr, t):
    cam = cam_kf(t, [(0, (0.0, -300.0, 0.95)), (8.0, (PED - 200, -320.0, 1.1)), (GRAB, (PED - 120, -380.0, 1.45)),
                     (20.0, (PED - 100, -400.0, 1.6)), (26.0, (PED - 120, -300.0, 1.4)), (34.0, (PED - 120, -260.0, 1.6))],
                 shake_amt=(7 if 14.5 < t < 20.5 else 0))
    f_bg(cr, t, cam)
    cr.save()
    cam.apply(cr)
    # pedestal y gema
    rrect(cr, PED - 70, -230, 140, 230, 12)
    fill_stroke(cr, hexc('b8a37a'), 6)
    rrect(cr, PED - 95, -250, 190, 30, 8)
    fill_stroke(cr, hexc('cbb88e'), 6)
    mx = lerp(FX, PED - 220, ease(seg(t, 2.0, 9.5)))
    walk = (t * 1.7) % 1 if 2.0 <= t < 9.5 else 0
    hold = t >= GRAB
    hand_target = (PED, -330)
    gem_pos = (PED, -330 + math.sin(t * 2.5) * 10) if not hold else None
    # Matheo del otro universo (humano)
    burn = seg(t, 14.6, 19.0)
    gone = seg(t, 19.0, 21.0)
    face = face_matheo_h('normal', 'smile', 0.0, (1.0, -0.2))
    if t >= 6.0:
        face = face_matheo_h('normal', 'o', 0.0, (1.0, -0.3))
    if t >= 8.0:
        face = face_matheo_h('happy', 'grin', 0.0, (1.0, -0.3))
    if hold:
        face = face_matheo_h('angry', 'scream', burn, (0.0, 0.0), 0.9)
    arm_r = (0.4,) if t < 11.4 else (lerp(0.4, 2.0, ease(seg(t, 11.4, GRAB))),)
    if hold:
        arm_r = (2.4 + 0.15 * math.sin(t * 20),)
    if gone < 1:
        def body(c):
            human(c, mx, 0, 440, skin=SKIN, shirt=BLUE, pants=hexc('254a9c'), face=face, shirt_deco=deco_M,
                  arm_r=arm_r, arm_l=(0.4 + 0.6 * burn,), walk=walk, facing=1)
        holes = make_holes(mx, -200, 260, 30, 6)
        eroded(cr, body, holes, gone, t)
    info_head = (mx, -440 + 440 * 0.24, 440 * 0.24)
    hx, hy, hr = info_head
    # ojos que arden
    if burn > 0 and gone < 1:
        for side in (-1, 1):
            ex, ey = hx + side * hr * 0.36, hy - hr * 0.12
            for k in range(3):
                circle(cr, ex, ey, hr * (0.25 + 0.1 * k) * (0.8 + 0.2 * math.sin(t * 25 + k)))
                cr.set_source_rgba(1, 0.25 + 0.2 * k, 0.05, 0.35 * burn / (k + 1))
                cr.fill()
        steam(cr, t, hx, hy, hr, burn)
    if gone > 0:
        # queda solo la cabeza: OR
        oy = hy if t < 21.0 else lerp(hy, -OR_R, ease(seg(t, 21.0, 22.0)))
        or_head(cr, hx, oy, OR_R if t >= 21 else hr * 1.0, 'o' if t < 26 else 'sad', (0.0, 0.3), alpha=gone, glow=0.6)
    # gema
    if not hold:
        gem(cr, gem_pos[0], gem_pos[1], 50, 'red', t=t)
    elif gone < 1:
        gem(cr, mx + 440 * 0.3 * 0.95 * math.sin(arm_r[0]) + 40, -330 - 60, 50 * (1 - gone), 'red', t=t)
    cr.restore()
    if not hold:
        p1.red_light(cr, cam, PED, -330, 0.6 + 0.2 * math.sin(t * 3), 600)
    else:
        p1.red_light(cr, cam, hx, hy, 0.9 * (1 - gone) + 0.3, 700)
    fl = pulse(t, 19.0, 0.5)
    if fl:
        cr.set_source_rgba(1, 0.3, 0.2, fl)
        cr.paint()
    # voz en off: globo arriba
    for ln in F_LINES:
        pass
    say(cr, None, t, F_LINES, 'EXE (off)', W * 0.5, 150)
    # look de recuerdo: viñeta dorada
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.8)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0.25, 0.15, 0.0, 0.6)
    cr.set_source(g)
    cr.paint()
    cr.set_source_rgba(1, 0.85, 0.45, 1 - seg(t, 0, 1.2))
    cr.paint()
    cr.set_source_rgba(1, 1, 1, seg(t, 32.0, 34.0))
    cr.paint()


def f_sound(au, t0):
    au.note(t0, 57, 10.0, 'pad', 0.08)
    for i, n in enumerate((69, 72, 76, 74, 69, 67, 69, 72)):
        au.note(t0 + 1.0 + i * 1.1, n, 1.2, 'musicbox', 0.07)
    for i in range(8):
        au.step(t0 + 2.0 + i * 0.6, 0.1)
    au.sparkle(t0 + 6.0, 3.0, 0.05, 5)
    au.bell(t0 + 8.0, 1046, 0.12, 2.0)
    au.tension(t0 + 11.4, 2.0, 220, 0.14)
    au.hit(t0 + GRAB, 0.5, 41)
    au.roar(t0 + 14.6, 4.6, 0.3)
    au.rumble(t0 + 14.6, 4.6, 0.3, 0.5)
    au.zap(t0 + 19.0, 0.5)
    au.hit(t0 + 19.0, 0.5, 37)
    au.whoosh(t0 + 19.0, 2.0, 1500, 200, 0.2)
    au.thud(t0 + 22.0, 0.5)
    au.note(t0 + 22.0, 45, 8.0, 'pad', 0.09)
    for i, n in enumerate((64, 62, 60, 59)):
        au.note(t0 + 26.0 + i * 1.0, n, 1.1, 'musicbox', 0.08)
    au.sparkle(t0 + 31.0, 3.0, 0.05, 2)


SCENES.append(Scene('otro_matheo', 34.0, f_draw, f_sound, F_LINES))

# ====================================================================== 5. ¡¿QUÉ?!
Q_LINES = [
    (1.0, 2.4, 'MATHEO', '¡¿QUÉ?!', ['!?', '!!']),
    (3.4, 4.6, 'EXE', 'Sí…', ['...']),
]


def q_draw(cr, t):
    cam = cam_kf(t, [(0, (0.0, -190.0, 1.35)), (1.0, (OM + 60, -190.0, 1.9)), (2.6, (0.0, -190.0, 1.4)),
                     (14.0, (0.0, -190.0, 1.3))], shake_amt=(14 if 1.0 < t < 1.8 else 0))
    head_world(cr, t, cam)
    cr.save()
    cam.apply(cr)
    opm = talk(t, Q_LINES, 'MATHEO')
    meye, mmth = ('surprised', 'scream') if t < 2.6 else ('worried', 'flat')
    mlook = (1.0, 0.0)
    if 5.0 <= t < 8.5:
        mlook = keyframes(t, [(5.0, (1.0, -1.0)), (6.4, (1.0, 1.0)), (7.6, (1.0, -0.6)), (8.5, (1.0, 0.0))])
        meye = 'normal'
    if opm is not None:
        mmth = 'scream'
    jump = -abs(math.sin(seg(t, 1.0, 1.6) * math.pi)) * 80
    ground_shadow(cr, OM, 2, M_R, 0.45)
    matheo_head(cr, OM, -M_R + jump, M_R, meye, mmth, mlook, open_amt=opm if opm is not None else 1.0)
    ope = talk(t, Q_LINES, 'EXE')
    elook = (-1.0, 0.1) if t < 7.0 else (1.0, 0.4)  # desvía la mirada
    ground_shadow(cr, OE, 2, OR_R * 0.9, 0.45)
    or_head(cr, OE, -OR_R * 0.9, OR_R * 0.9, 'talk' if ope is not None else 'sad', elook, glow=0,
            open_amt=ope if ope is not None else 1.0)
    cr.restore()
    say(cr, cam, t, Q_LINES, 'MATHEO', OM, -2 * M_R - 15 + jump)
    say(cr, cam, t, Q_LINES, 'EXE', OE, -2 * OR_R * 0.9 - 15)
    vignette(cr, 0.55)
    cr.set_source_rgba(1, 1, 1, 1 - seg(t, 0, 0.6))
    cr.paint()
    fade(cr, seg(t, 11.5, 13.5))


def q_sound(au, t0):
    au.hit(t0 + 1.0, 0.5, 49)
    au.boing(t0 + 1.1, 0.2, 200, 600)
    au.drone(t0 + 2.6, 11.0, 0.08)
    au.note(t0 + 5.0, 72, 0.3, 'pluck', 0.08)
    au.note(t0 + 6.4, 67, 0.3, 'pluck', 0.08)
    au.note(t0 + 7.6, 72, 0.3, 'pluck', 0.08)
    for i, n in enumerate((64, 62, 57)):
        au.note(t0 + 9.5 + i * 0.6, n, 1.2, 'musicbox', 0.08)


SCENES.append(Scene('que', 14.0, q_draw, q_sound, Q_LINES))


def main():
    args = sys.argv[1:]
    if args and args[0] == 'preview':
        for p in preview(SCENES, [float(v) for v in args[1].split(',')], args[2]):
            print(p)
        return
    if args and args[0] == 'render':
        out = args[1] if len(args) > 1 else os.path.join(HERE, '..', 'video', 'CABEZAS_parte2A.mp4')
        total, _ = render_episode(SCENES, out)
        print(f'listo: {out} ({total:.1f}s)')
        return
    acc = 0
    for sc in SCENES:
        print(f'{sc.name:14s} {acc:6.1f} -> {acc + sc.dur:6.1f}')
        acc += sc.dur


if __name__ == '__main__':
    main()
