"""CABEZAS - Parte 1: «La Gema Roja».

Uso:
  python3 parte1.py render N [salida.mp4]   -> renderiza desde el inicio hasta la escena N (incluida)
  python3 parte1.py preview T1,T2,... prefijo
"""
import math, os, sys, random
import numpy as np
import cairo
sys.path.insert(0, os.path.dirname(__file__))
from cab import *
from engine import *
import minipiloto as mp

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = []


def hop(t, t0, t1, x0, x1, period=0.45, height=50):
    """Saltitos de una cabeza de x0 a x1 entre t0 y t1. Devuelve (x, dy, sx, sy)."""
    if t <= t0:
        return x0, 0.0, 1.0, 1.0
    if t >= t1:
        return x1, 0.0, 1.0, 1.0
    k = (t - t0) / (t1 - t0)
    x = lerp(x0, x1, k)
    ph = ((t - t0) / period) % 1.0
    dy = -abs(math.sin(math.pi * ph)) * height
    sq = math.exp(-ph * 9) * 0.15
    return x, dy, 1 + sq, 1 - sq


def head_world(cr, t, cam):
    mp.draw_background(cr, t, (cam.cx, cam.cy, cam.z))


def red_light(cr, cam, x, y, intensity, radius=900):
    if intensity <= 0:
        return
    sx, sy = cam.to_screen(x, y)
    cr.save()
    cr.set_operator(cairo.OPERATOR_ADD)
    g = cairo.RadialGradient(sx, sy, 0, sx, sy, radius * cam.z + 300)
    g.add_color_stop_rgba(0, 1.0, 0.15, 0.2, 0.4 * intensity)
    g.add_color_stop_rgba(0.4, 0.7, 0.05, 0.1, 0.14 * intensity)
    g.add_color_stop_rgba(1, 0.3, 0, 0, 0)
    cr.set_source(g)
    cr.paint()
    cr.restore()


# ====================================================================== 0. TÍTULO
def s0_draw(cr, t):
    mp.title_card(cr, t, 0.0, 7.0, sub='Parte 1 · «La Gema Roja»')


def s0_sound(au, t0):
    for b in (0.6, 1.05, 3.6, 4.05):
        au.thump(t0 + b)
    for i in range(7):
        au.blip(t0 + 1.0 + i * 0.22, 520 + i * 70, 0.18)
    au.bell(t0 + 3.7, 1046, 0.12, 0.9)


SCENES.append(Scene('titulo', 7.0, s0_draw, s0_sound))

# ====================================================================== 1. PRÓLOGO (12/9)
P1_LINES = [
    (6.0, 8.4, 'TOMI', '¿Me prestás el celu?', ['phone', '?']),
    (8.8, 9.8, 'MATHEO', 'No.', ['no']),
    (10.2, 12.8, 'TOMI', 'Daaale… ¡Porfiii!', ['plead', 'phone', ':3']),
    (13.0, 16.4, 'MATHEO', 'No. No. ¡NO! ¡N…!', [['no'], ['no', 'no'], ['no', 'no', 'angry']]),
    (21.9, 24.4, 'TOMI', 'Bueno… por no querer prestármelo.', [['...'], ['phone', ':^']]),
]
ZAP = 16.4


def p1_draw(cr, t):
    cam = cam_kf(t, [(0, (260.0, -110.0, 1.45)), (3.0, (260.0, -110.0, 1.45)), (6.0, (170.0, -120.0, 1.6)),
                     (13.0, (150.0, -130.0, 1.7)), (16.3, (30.0, -230.0, 2.4)), (16.6, (150.0, -100.0, 1.6)),
                     (20.0, (170.0, -100.0, 1.6)), (24.5, (100.0, -110.0, 1.7)), (27.0, (-100.0, -110.0, 1.6))],
                 shake_amt=(9.0 if 15.0 < t < ZAP else 0.0))
    park_bg(cr, t, cam)
    cr.save()
    cam.apply(cr)
    # --- Matheo humano
    if t < ZAP:
        anger = 0.0
        if t >= 13.0:
            anger = min(1.0, 0.2 + 0.27 * int((t - 13.0) / 0.85) + 0.1 * seg(t, 13.0, 16.4))
        op = talk(t, P1_LINES, 'MATHEO')
        look = (0.25, 0.7) if t < 6.0 else (1.0, 0.0)
        if 8.8 <= t < 9.8:
            look = (math.sin((t - 8.8) * 16) * 0.9, 0.0)
        mood = 'normal' if t < 13.0 else 'angry'
        mth = 'smile' if t < 6.0 else ('talk' if op is not None else ('flat' if t < 13 else 'sad'))
        if t >= 13.0 and op is not None:
            mth = 'scream' if t > 15.0 else 'talk'
        dx = shake(t, 4.0 * anger, 45)[0] if anger else 0.0
        steam_amt = anger if anger > 0.5 else 0
        ground_shadow(cr, 0, 4, 90)
        info = matheo_human(cr, dx, 0, 420, face=face_matheo_h(mood, mth, anger, look, op if op is not None else 1.0),
                            arm_r=(0.95,), arm_l=(0.35,), phone=True, facing=1)
        hx, hy, hr = info['head']
        if steam_amt:
            steam(cr, t, hx, hy, hr, steam_amt)
        if t < 6.0:  # brillo del celu
            px, py = info['hand_r']
            circle(cr, px, py - 30, 45)
            cr.set_source_rgba(0.5, 0.85, 1, 0.18 + 0.06 * math.sin(t * 6))
            cr.fill()
    else:
        # ropa que cae + celu
        k = seg(t, ZAP, ZAP + 0.6)
        if k < 1:
            pile_y = lerp(-200, 0, ease_out(k) if k < 0.8 else 1)
        else:
            pile_y = 0
        if t < ZAP + 2.0 or True:
            clothes_pile(cr, 10, pile_y, 1.15, BLUE, hexc('254a9c'), deco_M)
        ph_t = seg(t, ZAP + 0.6, ZAP + 1.0)
        if t < 21.0:
            py = lerp(-300, -42, ease(ph_t)) - (math.sin(ph_t * math.pi) * 30 if ph_t < 1 else 0)
            rrect(cr, -5, py - 18, 26, 44, 5)
            fill_stroke(cr, hexc('3a3d4a'), 4)
            rrect(cr, -1, py - 13, 18, 32, 3)
            cr.set_source_rgba(0.5, 0.85, 1, 1)
            cr.fill()
    # --- Tomi
    tx = keyframes(t, [(3.0, 1150.0), (6.0, 330.0), (20.0, 330.0), (21.2, 90.0), (24.5, 90.0), (27.0, -900.0)], fn=lambda v: v)
    walking = (3.0 <= t < 6.0) or (20.0 <= t < 21.2) or (24.5 <= t < 27.0)
    walk = (t * 1.9) % 1.0 if walking else 0.0
    facing = -1 if t < 24.5 else -1
    op = talk(t, P1_LINES, 'TOMI')
    teye, tmth = 'normal', 'smile'
    arm_l, arm_r = (0.3,), (0.3,)
    look = (-1.0, 0.0)
    has_phone = t >= 21.2
    bob = 0.0
    if 10.2 <= t < 12.8:
        teye = 'happy'
        arm_l, arm_r = (2.7,), (2.7,)
        bob = -abs(math.sin(t * 9)) * 14
    if 13.0 <= t < ZAP:
        teye, tmth = 'scared', 'o'
    if ZAP <= t < 20.0:
        teye = 'surprised'
        tmth = 'o'
        look = keyframes(t, [(ZAP, (-1.0, 0.3)), (17.6, (-1.0, 0.3)), (17.9, (1.0, 0.0)), (18.6, (1.0, 0.0)),
                             (18.9, (-1.0, 0.0)), (19.6, (-1.0, 0.6))])
    if 20.8 <= t < 21.3:
        arm_l = (lerp(0.3, 0.1, seg(t, 20.8, 21.0)),)
    if t >= 21.3:
        tmth = 'smirk'
        arm_l = (0.9,)
    if t >= 24.5:
        look = (-1.0, 0.0)
        tmth = 'smile'
        teye = 'happy'
    if op is not None:
        tmth = 'talk'
    if t >= 3.0:
        ground_shadow(cr, tx, 4, 78)
        tomi_human(cr, tx, bob, 360, face=face_tomi(teye, tmth, look, op if op is not None else 1.0), walk=walk,
                   arm_l=arm_l, arm_r=arm_r, facing=facing, phone=False)
        if has_phone:
            # celu en la mano izquierda de Tomi
            r_ = 360 * 0.24
            hx = tx - r_ * 1.25 * 0.48 - math.sin(arm_l[0]) * 360 * 0.3 * 0.95
            hy = bob - 360 + r_ + r_ * 0.85 + r_ * 0.2 + math.cos(arm_l[0]) * 360 * 0.3 * 0.95
            rrect(cr, hx - 11, hy - 36, 22, 38, 5)
            fill_stroke(cr, hexc('3a3d4a'), 4)
    cr.restore()
    # globos
    if t < ZAP:
        say(cr, cam, t, P1_LINES, 'MATHEO', 20, -440)
    say(cr, cam, t, P1_LINES, 'TOMI', tx - 20, -380)
    if 17.4 <= t < 19.8:
        sx, sy = cam.to_screen(tx + 110, -330)
        bubble(cr, sx, sy, 50, '?', seg(t, 17.4, 17.6) * (1 - seg(t, 19.5, 19.8)))
    # ZAP
    fl = 1 - seg(t, ZAP, ZAP + 0.5)
    if t >= ZAP and fl > 0:
        cr.set_source_rgba(1, 0.3, 0.35, fl * 0.9)
        cr.paint()
    if 0.3 <= t < 3.4:
        letterbox_text(cr, '12 de septiembre', seg(t, 0.3, 0.7) * (1 - seg(t, 3.0, 3.4)))
    vignette(cr, 0.35)
    fade(cr, 1 - seg(t, 0, 0.6))
    fade(cr, seg(t, 26.0, 27.0))


def p1_sound(au, t0):
    # música alegre hasta el enojo
    mel = []
    prog = [(60, 64, 67), (57, 60, 64), (65, 69, 72), (67, 71, 74)]
    for bar in range(7):
        ch = prog[bar % 4]
        for i in range(8):
            mel.append((bar * 4 + i * 0.5, ch[(i * 2) % 3] + (12 if i % 4 == 3 else 0), 0.45))
        mel.append((bar * 4, ch[0] - 24, 1.8))
        mel.append((bar * 4 + 2, ch[0] - 24, 1.8))
    au.seq(t0 + 0.3, 112, [m for m in mel if m[2] < 1], 'pluck', 0.11, until=t0 + 13.0)
    au.seq(t0 + 0.3, 112, [m for m in mel if m[2] >= 1], 'bass', 0.13, until=t0 + 13.0)
    au.drums(t0 + 0.3, 112, 6, 'x.h.o.h.', 0.12, until=t0 + 13.0)
    for i in range(6):
        au.step(t0 + 3.0 + i * 0.5)
    au.blip(t0 + 6.0, 900, 0.15)
    au.boing(t0 + 10.3, 0.15)
    au.boing(t0 + 11.4, 0.15)
    # enojo
    au.tension(t0 + 13.0, 3.4, 150, 0.2)
    for i, b in enumerate((13.0, 13.85, 14.7, 15.55)):
        au.thump(t0 + b, 0.5 + 0.2 * i)
    au.zap(t0 + ZAP, 0.6)
    au.hit(t0 + ZAP, 0.25, 73)
    au.thud(t0 + ZAP + 0.6, 0.4)
    au.pop(t0 + ZAP + 1.0, 0.3, 900)
    au.blip(t0 + 17.45, 1200, 0.2)
    for i in range(2):
        au.step(t0 + 20.1 + i * 0.5)
    au.pop(t0 + 21.0, 0.2, 700)
    # silbido al irse
    au.seq(t0 + 24.4, 140, [(0, 79, 0.5), (0.5, 76, 0.5), (1, 79, 0.5), (1.5, 84, 1), (2.75, 83, 0.5), (3.25, 79, 1)],
           'musicbox', 0.09)
    for i in range(5):
        au.step(t0 + 24.5 + i * 0.5, 0.1)


SCENES.append(Scene('prologo', 27.0, p1_draw, p1_sound, P1_LINES))

# ====================================================================== 2. DESPERTAR (minipiloto)
D_OFF = 6.0
D_LINES = [
    (10.7 - D_OFF, 11.4 - D_OFF, '???', '¿Eh?'),
    (20.6 - D_OFF, 22.0 - D_OFF, '???', '¿Qué…? ¿QUÉ SOY?'),
    (22.0 - D_OFF, 25.2 - D_OFF, '???', '(grito largo)'),
    (31.5 - D_OFF, 33.0 - D_OFF, 'OR', '(risa malvada)'),
]
_MP_AUDIO = None


def d_draw(cr, t):
    surf = mp.render_frame(D_OFF + t)
    cr.set_source_surface(surf, 0, 0)
    cr.paint()


def d_sound(au, t0):
    global _MP_AUDIO
    if _MP_AUDIO is None:
        _MP_AUDIO = mp.build_audio()
    L, R = _MP_AUDIO
    a, b = int(D_OFF * SR), int(37.0 * SR)
    seg_L, seg_R = L[a:b].copy(), R[a:b].copy()
    fo = np.minimum(1, (np.arange(len(seg_L))[::-1]) / (0.4 * SR))
    au.mix_in(seg_L * fo, seg_R * fo, t0, 1.0)


SCENES.append(Scene('despertar', 31.0, d_draw, d_sound, D_LINES))

# ====================================================================== 3. LA GEMA VERDE FALLA
OX, OY, OR_R = mp.OR_POS
MX, MY, M_R = mp.MATHEO
RGX, RGY = OX + 330, -110.0      # dónde flota la Gema Roja
G_LINES = [
    (0.3, 3.4, 'OR', '¡Por fin! ¡La gema es mía! Jajaja…', [['gem_g', '!'], ['gem_g', 'laugh']]),
    (7.0, 9.0, 'OR', '¿Eh? Vamos… ¡FUNCIONÁ!', [['gem_g', '?'], ['gem_g', '!!', 'angry']]),
    (9.0, 10.2, 'OR', '¡No sirve para nada!', ['gem_g', 'no', 'angry']),
    (13.4, 16.6, '???', '¿Y eso rojo?… No puedo dejar que se la quede.', [['gem_r', '?'], ['gem_r', 'arrow_l', 'or', 'no']]),
]
SHARDS = [(-1, -1.3, 0.3), (1, -1.5, -0.4), (-1.4, -0.6, 0.7), (1.3, -0.7, -0.9)]


def red_gem_state(t):
    """Posición y visibilidad de la Gema Roja en la escena de la gema."""
    k = seg(t, 11.0, 12.6)
    return RGX, lerp(-15, RGY, ease_out(k)), k


def g_draw(cr, t):
    if t < 13.0:
        cam = cam_kf(t, [(0, (OX / 2, -230.0, 0.82)), (1.0, (OX + 80, -175.0, 1.35)), (10.2, (OX + 120, -165.0, 1.45)),
                         (11.0, (OX + 200, -180.0, 1.2)), (13.0, (OX + 200, -170.0, 1.25))],
                     shake_amt=(6.0 if 7.5 < t < 10.2 else 0.0))
    else:
        cam = cam_kf(t, [(13.0, (0.0, -125.0, 1.8)), (17.0, (0.0, -125.0, 1.95))])
    head_world(cr, t, cam)
    cr.save()
    cam.apply(cr)
    bob = math.sin(t * 2.2) * 4
    oy = OY + bob
    # mano de OR
    hand = (OX + 175, OY - 190 + bob)
    mth, look, anger = 'grin', (0.6, -0.7), 0.0
    op = talk(t, G_LINES, 'OR')
    if t < 3.4:
        oy -= abs(math.sin(t * 8)) * 10
    if 3.6 <= t < 6.0:
        hand = (OX + 175 + math.sin(t * 30) * 35, OY - 190 + math.cos(t * 30) * 15)
        mth = 'smirk'
    if 6.0 <= t < 7.0:
        mth = 'flat'
    if 7.0 <= t < 10.2:
        hand = (OX + 175 + math.sin(t * 42) * 55, OY - 190 + math.cos(t * 39) * 25)
        anger = 0.25 + 0.45 * seg(t, 7.0, 10.0)
    if 10.2 <= t:
        hand = keyframes(t, [(10.2, (OX + 175, OY - 220)), (10.5, (OX + 200, OY - 20))], fn=ease_out)
        anger = 0.7 * (1 - seg(t, 10.8, 12.0))
        mth = 'flat'
        look = keyframes(t, [(10.2, (0.6, -0.7)), (10.6, (1.0, 0.3))])
    if 11.2 <= t:
        mth = 'o'
        look = (1.0, 0.1)
    if op is not None:
        mth = 'talk'
    ground_shadow(cr, OX, 2, OR_R, 0.45)
    # gema verde
    if t < 10.5:
        gx, gy = hand[0] + 18, hand[1] - 60
        gem_rays(cr, t, gx, gy, 40, 1.0 if t < 6 else 0.6)
        or_head(cr, OX, oy, OR_R, mth, look, glow=1.0, arm=hand, open_amt=op if op is not None else 1.0, anger=anger)
        gem(cr, gx, gy, 48, 'green', t=t)
    else:
        or_head(cr, OX, oy, OR_R, mth, look, glow=1.0, arm=hand, open_amt=op if op is not None else 1.0, anger=anger)
        k = seg(t, 10.5, 10.9)
        if k < 1:
            gx = lerp(hand[0] + 18, OX + 330, k)
            gy = lerp(hand[1] - 60, -40, k * k)
            gem(cr, gx, gy, 48, 'green', t=t)
        else:
            # pedazos
            ks = seg(t, 10.9, 11.7)
            for i, (vx, vy, rot) in enumerate(SHARDS):
                px = OX + 330 + vx * 220 * ease_out(ks)
                py = -40 + vy * 260 * ks + 520 * ks * ks
                py = min(py, -12)
                cr.save()
                cr.translate(px, py)
                cr.rotate(rot * ks * 6)
                poly(cr, [(0, -28), (22, -6), (10, 20), (-18, 10)])
                fill_stroke(cr, mix(GEM_G, hexc('2a6b3c'), seg(t, 11.7, 13.0)), 5)
                cr.restore()
            # Gema Roja
            rx, ry, vis = red_gem_state(t)
            if vis > 0:
                gem(cr, rx, ry + math.sin(t * 3) * 6, 46 * (0.4 + 0.6 * ease_out_back(vis)), 'red', t=t)
    # Matheo (visible en el plano final)
    if t >= 13.0:
        op_m = talk(t, G_LINES, '???')
        eye = 'surprised' if t < 15.0 else 'angry'
        ang = 0.0 if t < 15.0 else 0.25 * seg(t, 15.0, 15.4)
        ground_shadow(cr, MX, 2, M_R, 0.45)
        matheo_head(cr, MX, MY, M_R, eye, 'talk' if op_m is not None else 'o', look=(1.0, -0.1), anger=ang,
                    open_amt=op_m if op_m is not None else 1.0, blink=pulse(t, 13.15))
    cr.restore()
    # luces
    if t < 10.9:
        sgx, sgy = cam.to_screen(hand[0] + 18, hand[1] - 60)
        gem_light(cr, sgx, sgy, 0.9 if t < 6 else 0.6, 900 * cam.z + 400)
    flash = pulse(t, 10.95, 0.3)
    if flash:
        cr.set_source_rgba(0.6, 1, 0.7, 0.6 * flash)
        cr.paint()
    if t >= 11.0:
        if t < 13.0:
            red_light(cr, cam, RGX, RGY, seg(t, 11.0, 12.6) * (0.8 + 0.2 * math.sin(t * 3)))
        else:
            red_light(cr, cam, MX + 1600, MY, 0.7 + 0.2 * math.sin(t * 3), 700)
    if 6.0 <= t < 7.0:
        sx, sy = cam.to_screen(OX + OR_R, OY - OR_R * 1.1)
        bubble(cr, sx, sy, 52, '?', seg(t, 6.0, 6.2))
    say(cr, cam, t, G_LINES, 'OR', OX - 30, OY - OR_R - 15)
    say(cr, cam, t, G_LINES, '???', MX, MY - M_R - 15)
    vignette(cr, 0.6)


def g_sound(au, t0):
    au.drone(t0, 17.0, 0.14)
    for i in range(6):
        au.boing(t0 + 0.4 + i * 0.45, 0.12, 300, 700)
    au.sparkle(t0 + 3.6, 2.4, 0.07, 5)
    au.blip(t0 + 6.0, 1100, 0.2)
    au.sparkle(t0 + 7.0, 3.2, 0.05, 9)
    au.rumble(t0 + 7.5, 2.7, 0.15)
    au.whoosh(t0 + 10.2, 0.5, 500, 1500, 0.25)
    au.glass(t0 + 10.9, 0.5)
    au.thud(t0 + 10.9, 0.4)
    # gema roja: latido grave
    for b in np.arange(11.2, 17.0, 0.9):
        au.thump(t0 + b, 0.45)
    au.note(t0 + 11.2, 45, 5.8, 'pad', 0.12)
    au.note(t0 + 11.2, 52, 5.8, 'pad', 0.08)
    au.bell(t0 + 11.6, 659, 0.12, 1.5)
    au.hit(t0 + 15.0, 0.15, 82)


SCENES.append(Scene('gema', 17.0, g_draw, g_sound, G_LINES))

# ====================================================================== 4. PERSECUCIÓN
C_LINES = [
    (6.0, 7.6, 'OR', '¡¿Vos?! …¡Chau!', [['!?'], ['run', 'sweat']]),
    (7.8, 9.4, '???', '¡Eh! ¡Vení para acá!', ['!', 'angry', 'arrow_l']),
]
TRIP = 10.6
PORTAL = (OX + 1050, -430.0)


def c_matheo(t):
    """(x, dy, sx, sy, rot)"""
    if t < 4.2:
        x, dy, sx, sy = hop(t, 0.0, 4.2, MX, OX - 235)
        return x, dy, sx, sy, 0.0
    if t < 4.9:
        bump = max(pulse(t, 4.45, 0.3), pulse(t, 4.75, 0.3))
        return OX - 235 + bump * 22, 0.0, 1.0, 1.0, 0.0
    if t < 9.4:
        sq = 0.12 * pulse(t, 5.7, 0.4)
        return OX - 235, -sq * 120, 1 - sq, 1 + sq, 0.0
    if t < TRIP:
        x, dy, sx, sy = hop(t, 9.4, TRIP, OX - 235, RGX - 120, 0.4, 45)
        return x, dy, sx, sy, 0.0
    if t < 10.9:
        k = seg(t, TRIP, 10.9)
        return lerp(RGX - 120, RGX + 150, k), -math.sin(k * math.pi) * 60, 1, 1, ease(k) * 1.6
    if t < 12.8:
        return RGX + 150, 30.0, 1.15, 0.75, 1.6
    if t < 13.8:
        k = ease(seg(t, 12.8, 13.4))
        return RGX + 150, lerp(30, 0, k), lerp(1.15, 1, k), lerp(0.75, 1, k), lerp(1.6, 0, k)
    if t < 15.0:
        return RGX + 150, 0.0, 1.0, 1.0, 0.0
    if t < 15.9:
        x, dy, sx, sy = hop(t, 15.0, 15.9, RGX + 150, RGX + 40, 0.45, 40)
        return x, dy, sx, sy, 0.0
    if t < 16.4:  # cabezazo
        k = seg(t, 15.9, 16.4)
        return RGX + 40 - math.sin(k * math.pi) * 30, -math.sin(k * math.pi) * 110, 1, 1, -math.sin(k * math.pi) * 0.35
    return RGX + 40, 0.0, 1.0, 1.0, 0.0


def c_gem(t):
    if t < 16.2:
        return RGX, RGY + math.sin(t * 3) * 6, 1.0
    k = seg(t, 16.2, 17.6)
    x = lerp(RGX, PORTAL[0], k)
    y = lerp(RGY, PORTAL[1], k) - math.sin(k * math.pi) * 250
    return x, y, 1 - seg(t, 17.5, 17.8)


def c_or(t):
    """(x, dy, look, mth)"""
    if t < 5.0:
        return OX, 0.0, (1.0, 0.2), 'smirk'
    if t < 5.6:
        return OX, 0.0, keyframes(t, [(5.0, (1.0, 0.2)), (5.4, (-1.0, 0.0))]), 'smirk'
    if t < 7.6:
        jump = 0.12 * pulse(t, 5.7, 0.4)
        return OX, -jump * 120, (-1.0, 0.0), 'scream'
    if t < 9.6:
        x, dy, _, _ = hop(t, 7.6, 9.6, OX, OX + 1300, 0.35, 45)
        if 8.0 < t < 8.6:  # salto sobre la gema
            dy = -math.sin(seg(t, 8.0, 8.6) * math.pi) * 230
        return x, dy, (1.0, 0.0), 'scream'
    return OX + 1300, 0.0, (1.0, 0.0), 'scream'


def c_draw(cr, t):
    mx, mdy, msx, msy, mrot = c_matheo(t)
    if t < 4.3:
        cam = cam_kf(t, [(0, (MX + 300, -200.0, 1.0)), (4.3, (OX - 120, -180.0, 1.25))])
    elif t < 7.6:
        cam = cam_kf(t, [(4.3, (OX - 120, -180.0, 1.25)), (5.6, (OX - 120, -160.0, 1.45)), (7.6, (OX - 100, -160.0, 1.5))],
                     shake_amt=(10 if 5.6 < t < 6.0 else 0))
    elif t < 13.8:
        cam = cam_kf(t, [(7.6, (OX + 100, -200.0, 1.1)), (10.6, (RGX, -200.0, 1.15)), (13.8, (RGX + 100, -170.0, 1.35))],
                     shake_amt=(8 if 10.85 < t < 11.2 else 0))
    else:
        cam = cam_kf(t, [(13.8, (RGX + 100, -170.0, 1.35)), (16.2, (RGX + 200, -230.0, 1.05)), (18.0, (PORTAL[0] - 300, -330.0, 0.95)),
                         (19.4, (PORTAL[0] - 200, -330.0, 1.0)), (21.0, (PORTAL[0], PORTAL[1], 7.5))],
                     fn=lambda v: ease(v) if t < 19.4 else v ** 3)
    head_world(cr, t, cam)
    cr.save()
    cam.apply(cr)
    # gema roja
    gx, gy, gvis = c_gem(t)
    # portal
    pr = 0.0
    if t >= 17.5:
        pr = 300 * ease_out_back(seg(t, 17.5, 18.4))
        portal(cr, PORTAL[0], PORTAL[1], pr, t)
    if gvis > 0:
        gem(cr, gx, gy, 46, 'red', t=t, alpha=gvis)
    # OR
    ox, ody, olook, omth = c_or(t)
    op = talk(t, C_LINES, 'OR')
    if op is not None:
        omth = 'scream'
    if ox < OX + 1250:
        ground_shadow(cr, ox, 2, OR_R * (1 + ody / 500), 0.45)
        or_head(cr, ox, OY + ody, OR_R, omth, olook, glow=0.6, open_amt=op if op is not None else 0.8,
                sx=1.0 + (0.1 if 5.6 < t < 6.0 else 0), sy=1.0 - (0.1 if 5.6 < t < 6.0 else 0))
    # Matheo
    opm = talk(t, C_LINES, '???')
    eye, mth, look, anger, bumped = 'normal', 'flat', (1.0, 0.0), 0.0, False
    if t < 4.2:
        eye, mth = 'angry', 'flat'
        anger = 0.15
    elif t < 5.6:
        eye, mth = 'normal', 'smirk'
    elif t < 7.8:
        eye, mth = 'surprised', 'scream'
    elif t < TRIP:
        eye, mth, anger = 'angry', 'flat', 0.35
    elif t < 12.8:
        eye, mth = 'squeeze', 'wavy'
        bumped = t > 11.0
    elif t < 15.0:
        eye, mth, bumped = 'angry', 'sad', True
        look = keyframes(t, [(13.6, (1.0, 0.0)), (14.0, (-1.0, 0.3))])
        anger = 0.5 * seg(t, 14.2, 14.8)
    else:
        eye, mth, bumped, anger = 'angry', 'flat', True, 0.5
        look = (-1.0, 0.2) if t < 16.2 else (1.0, -0.6)
        if t >= 17.6:
            eye, mth, anger = 'surprised', 'o', 0.0
    if opm is not None:
        mth = 'talk'
    ground_shadow(cr, mx, 2, M_R * (1 + mdy / 500), 0.45)
    cr.save()
    cr.translate(mx, MY + mdy + M_R)
    cr.rotate(mrot)
    cr.translate(-mx, -(MY + mdy + M_R))
    matheo_head(cr, mx, MY + mdy, M_R, eye, mth, look, anger, sx=msx, sy=msy, bumped=bumped,
                open_amt=opm if opm is not None else 1.0)
    cr.restore()
    if 10.9 <= t < 13.4:
        dizzy_stars(cr, mx + 60, MY + 60, M_R, t, 1 - seg(t, 13.0, 13.4))
    # polvo del tropiezo
    if 10.85 <= t < 11.8:
        k = seg(t, 10.85, 11.8)
        for i in range(7):
            circle(cr, mx + (i - 3) * 50 * (0.5 + k), -10 - k * 40 * (1 + i % 2), 22 * (1 - k) + 6)
            cr.set_source_rgba(0.7, 0.68, 0.8, 0.5 * (1 - k))
            cr.fill()
    cr.restore()
    # luces y globos
    red_light(cr, cam, gx, gy, 0.75 * gvis + (0.9 * seg(t, 17.5, 18.3) if t >= 17.5 else 0))
    if 5.6 <= t < 7.4:
        a = seg(t, 5.6, 5.75) * (1 - seg(t, 7.1, 7.4))
        for (x_, r_) in ((OX - 235, M_R), (OX, OR_R)):
            if x_ == OX and t >= 5.95:
                continue  # OR ya habla con su globo de iconos
            sx, sy = cam.to_screen(x_ + r_ * 0.8, -r_ * 2.1)
            bubble(cr, sx, sy, 48, '!', a)
    ox_, ody_, _, _ = c_or(t)
    say(cr, cam, t, C_LINES, 'OR', ox_, OY + ody_ - OR_R - 15)
    say(cr, cam, t, C_LINES, '???', mx, MY + mdy - M_R - 15)
    if t >= 17.6:
        sx, sy = cam.to_screen(PORTAL[0], PORTAL[1])
        suction_lines(cr, sx, sy, t, seg(t, 17.8, 18.6), 700)
    vignette(cr, 0.6)
    if t > 20.4:
        cr.set_source_rgba(0.2, 0.0, 0.03, seg(t, 20.4, 21.0))
        cr.paint()


def c_sound(au, t0):
    au.drone(t0, 21.0, 0.12)
    for i in range(int(4.2 / 0.45)):
        au.boing(t0 + i * 0.45, 0.1, 200, 500)
    au.pop(t0 + 4.45, 0.3, 300)
    au.pop(t0 + 4.75, 0.3, 300)
    au.hit(t0 + 5.6, 0.25, 98)
    au.blip(t0 + 5.62, 1300, 0.25)
    # música de persecución
    bass = [(i * 0.5, n, 0.4) for i, n in enumerate([45, 45, 57, 45, 48, 45, 55, 45] * 3)]
    au.seq(t0 + 7.6, 168, bass, 'bass', 0.18, until=t0 + TRIP)
    au.drums(t0 + 7.6, 168, 3, 'xhohxhoh', 0.15, until=t0 + TRIP)
    for i in range(6):
        au.boing(t0 + 7.6 + i * 0.35, 0.08, 300, 800)
    au.whoosh(t0 + 8.0, 0.6, 400, 2400, 0.2)
    au.thud(t0 + 10.85, 0.8)
    au.sparkle(t0 + 11.0, 2.0, 0.05, 3)
    au.wah(t0 + 11.2, 0.12)
    au.boing(t0 + 12.9, 0.15, 150, 400)
    au.rumble(t0 + 14.2, 0.8, 0.12)
    for b in (15.0, 15.45):
        au.boing(t0 + b, 0.1)
    au.pop(t0 + 16.15, 0.5, 220)
    au.whoosh(t0 + 16.2, 1.4, 600, 2000, 0.2)
    au.hit(t0 + 17.5, 0.3, 61)
    au.roar(t0 + 17.6, 3.4, 0.3)
    au.whoosh(t0 + 19.4, 1.6, 200, 5000, 0.35)


SCENES.append(Scene('persecucion', 21.0, c_draw, c_sound, C_LINES))

# ====================================================================== 5. LA ABUELA
A_LINES = [
    (0.8, 2.2, 'SEÑORA', '¡Matheo!', ['matheo_h', '?']),
    (3.2, 5.2, 'SEÑORA', '¡MATHEOOO!', ['matheo_h', '?', '!']),
    (12.6, 14.0, 'SEÑORA', '(grito)'),
    (15.5, 17.2, 'OR', '(grito mientras vuela)', ['!!']),
    (19.4, 20.6, 'MATHEO', '¿…Abu?', ['abuela', '?']),
    (21.0, 23.6, 'ABUELA', '¿M… Matheo? ¿Sos vos?', [['head', '?'], ['matheo_h', '?', ':3']]),
]
AB_X = PORTAL[0]          # donde cae la abuela
AB_R = 110.0
MAT_END = AB_X + 300


def a_draw(cr, t):
    if t < 9.0:
        # --- mundo humano
        cam = cam_kf(t, [(0, (0.0, -280.0, 1.25)), (5.0, (100.0, -290.0, 1.15)), (9.0, (200.0, -300.0, 1.2))],
                     shake_amt=(7 if 6.3 < t < 8.2 else 0))
        street_bg(cr, t, cam)
        cr.save()
        cam.apply(cr)
        po = (430.0, -260.0)
        prr = 0.0
        if t >= 5.0:
            prr = 230 * ease_out_back(seg(t, 5.0, 5.8)) * (1 - ease(seg(t, 8.5, 9.0)))
            portal(cr, po[0], po[1], prr, t)
        op = talk(t, A_LINES, 'SEÑORA')
        k_suck = seg(t, 6.4, 8.0)
        gone = t >= 8.0
        if not gone:
            look = (-1.0, 0.0) if t < 2.6 else ((1.0, 0.0) if t < 5.2 else (1.0, 0.0))
            mth = 'talk' if op is not None else ('scream' if t >= 6.0 else 'sad')
            arms = (2.6,) if op is not None else (0.4,)
            if t >= 6.0:
                arms = (2.0 + math.sin(t * 20) * 0.3,)
            lean = ease(k_suck) * 0.45
            ax = lerp(0, po[0] - 60, ease(seg(t, 7.4, 8.0)))
            ay = lerp(0, po[1] + 150, ease(seg(t, 7.4, 8.0)))
            sc = 1 - 0.8 * seg(t, 7.5, 8.0)
            cr.save()
            cr.translate(ax, ay)
            cr.rotate(lean)
            cr.scale(sc * (1 - 0.2 * k_suck), sc * (1 + 0.3 * k_suck))
            ground_shadow(cr, 0, 4, 90, 0.35 * (1 - k_suck))
            abuela_human(cr, 0, 0, 450, face=face_abuela_h(mth, look, op if op is not None else 0.9), arm_l=arms, arm_r=arms)
            cr.restore()
        if t >= 7.9:
            k = seg(t, 7.9, 8.4)
            clothes_pile(cr, 0, lerp(-200, 0, ease_out(k)), 1.2, WHITE, BLACK, deco_flowers)
        cr.restore()
        say(cr, cam, t, A_LINES, 'SEÑORA', 0, -490)
        if 6.0 <= t < 6.9:
            sx, sy = cam.to_screen(120, -560)
            bubble(cr, sx, sy, 54, '!', seg(t, 6.0, 6.15) * (1 - seg(t, 6.7, 6.9)))
        if t >= 5.0:
            sx, sy = cam.to_screen(*po)
            suction_lines(cr, sx, sy, t, seg(t, 6.2, 6.8) * (1 - seg(t, 8.2, 8.8)), 900)
            red_light(cr, cam, po[0], po[1], prr / 230 * 0.7)
        vignette(cr, 0.35)
        fade(cr, 1 - seg(t, 0, 0.5), (0.2, 0.0, 0.03))
        if t > 8.7:
            cr.set_source_rgba(1, 0.3, 0.35, seg(t, 8.7, 9.0))
            cr.paint()
        return
    # --- mundo de las cabezas
    if t < 15.4:
        cam = cam_kf(t, [(9.0, (AB_X, -300.0, 1.0)), (10.4, (AB_X, -170.0, 1.45)), (15.4, (AB_X, -170.0, 1.55))])
    elif t < 17.4:
        cam = cam_kf(t, [(15.4, (AB_X, -300.0, 0.95)), (17.4, (AB_X + 100, -260.0, 0.95))])
    else:
        cam = cam_kf(t, [(17.4, (AB_X + 150, -200.0, 1.1)), (21.0, (AB_X + 150, -180.0, 1.2)), (23.8, (AB_X + 150, -170.0, 1.3)),
                         (30.0, (AB_X + 150, -160.0, 1.45))])
    head_world(cr, t, cam)
    cr.save()
    cam.apply(cr)
    pr = 260 * (1 - ease(seg(t, 10.2, 11.0))) if t < 11.0 else 0
    if pr > 1:
        portal(cr, PORTAL[0], PORTAL[1], pr, t)
    # abuela
    if t < 10.3:
        k = seg(t, 9.3, 10.3)
        ay = lerp(PORTAL[1], -AB_R, k * k)
        if k >= 1:
            ay = -AB_R
        asq = 0.0
    else:
        ay = -AB_R - abs(math.sin(seg(t, 10.3, 10.8) * math.pi)) * 40 * (1 - seg(t, 10.3, 10.8))
        asq = 0.15 * pulse(t, 10.35, 0.25)
    ax = AB_X
    if t >= 23.8:
        ax = lerp(AB_X, AB_X + 48, ease(seg(t, 23.8, 25.0)))
        ay -= abs(math.sin(seg(t, 23.8, 25.0) * math.pi * 2)) * 35
    op = talk(t, A_LINES, 'ABUELA')
    clothes = None if t < 11.5 else ('raw' if t < 14.8 else 'color')
    look = (0.0, 0.0)
    mth = 'o'
    if 10.3 <= t < 11.5:
        look = keyframes(t, [(10.3, (-1.0, 0.0)), (10.8, (1.0, 0.0)), (11.3, (0.0, 0.0))])
    if 11.8 <= t < 14.3:
        look = (0.0, 1.0)
        mth = 'scream' if t >= 12.6 else 'o'
    if 15.5 <= t < 17.4:
        look = keyframes(t, [(15.5, (1.0, -1.0)), (17.2, (-1.0, -1.0))])
        mth = 'o'
    if t >= 17.4:
        look = (1.0, 0.0)
        mth = 'o' if t < 23.6 else 'smile'
    if op is not None:
        mth = 'talk'
    ground_shadow(cr, ax, 2, AB_R, 0.45)
    abuela_head(cr, ax, ay, AB_R, mth, look, clothes=clothes, open_amt=op if op is not None else 1.0,
                sx=1 + asq, sy=1 - asq, blink=max(pulse(t, 10.6), pulse(t, 18.2)))
    if 14.6 <= t < 15.4:  # brillo del cambio de ropa
        k = seg(t, 14.6, 15.4)
        for i in range(8):
            a = i * 0.785 + k * 2
            star(cr, ax + math.cos(a) * AB_R * (0.9 + k * 0.6), ay + AB_R * 0.5 + math.sin(a) * AB_R * 0.5, 14 * (1 - k), a, 1 - k, GOLD)
    # OR volando
    if 15.5 <= t < 17.4:
        k = seg(t, 15.5, 17.3)
        fx = lerp(AB_X + 1300, AB_X - 1300, k)
        fy = -700 + 300 * (2 * k - 1) ** 2 - 100
        cr.save()
        cr.translate(fx, fy)
        cr.rotate(-t * 9)
        or_head(cr, 0, 0, OR_R * 0.9, 'scream', (-1.0, 0.0), open_amt=0.9)
        cr.restore()
    # Matheo
    if t >= 17.4:
        mx_, mdy, msx, msy = hop(t, 17.4, 19.0, AB_X + 1100, MAT_END, 0.4, 50)
        if t >= 23.8:
            mx_ = lerp(MAT_END, MAT_END - 48, ease(seg(t, 23.8, 25.0)))
            mdy = -abs(math.sin(seg(t, 23.8, 25.0) * math.pi * 2)) * 35
        opm = talk(t, A_LINES, 'MATHEO')
        meye = 'surprised' if t < 23.6 else 'happy'
        mmth = 'o' if t < 23.6 else 'smile'
        if opm is not None:
            mmth = 'talk'
        ground_shadow(cr, mx_, 2, M_R, 0.45)
        matheo_head(cr, mx_, -M_R + mdy, M_R, meye, mmth, (-1.0, 0.0), bumped=True, sx=msx, sy=msy,
                    open_amt=opm if opm is not None else 1.0, blink=pulse(t, 20.9))
    cr.restore()
    if 12.0 <= t < 14.3:
        sx, sy = cam.to_screen(ax + AB_R * 0.8, -AB_R * 2.3)
        bubble(cr, sx, sy, 50, '!', seg(t, 12.0, 12.2) * (1 - seg(t, 14.0, 14.3)))
    if 15.5 <= t < 17.6:
        k = seg(t, 15.5, 17.3)
        say(cr, cam, t, A_LINES, 'OR', lerp(AB_X + 1300, AB_X - 1300, k), -700 + 300 * (2 * k - 1) ** 2 - 100 - OR_R)
    say(cr, cam, t, A_LINES, 'ABUELA', AB_X, -AB_R * 2 - 15)
    say(cr, cam, t, A_LINES, 'MATHEO', MAT_END, -M_R * 2 - 15)
    if t >= 24.6:
        sx, sy = cam.to_screen(AB_X + 150, -AB_R * 2)
        hearts(cr, sx, sy, t, 24.6)
    if t < 11.0:
        red_light(cr, cam, PORTAL[0], PORTAL[1], pr / 260 * 0.8)
    vignette(cr, 0.55)
    if t < 9.5:
        cr.set_source_rgba(1, 0.3, 0.35, 1 - seg(t, 9.0, 9.5))
        cr.paint()


def a_sound(au, t0):
    # calle: viento suave + pájaros
    for i in range(6):
        au.note(t0 + 0.4 + i * 1.3, 96 + (i % 3), 0.08, 'musicbox', 0.03)
    au.note(t0, 57, 5.0, 'pad', 0.06)
    au.hit(t0 + 5.0, 0.2, 65)
    au.roar(t0 + 5.2, 3.6, 0.28)
    au.blip(t0 + 6.0, 1300, 0.2)
    au.whoosh(t0 + 7.4, 0.7, 300, 4000, 0.4)
    au.thud(t0 + 8.2, 0.3)
    au.zap(t0 + 8.7, 0.3)
    # mundo de las cabezas
    au.drone(t0 + 9.0, 21.0, 0.1)
    au.whoosh(t0 + 9.2, 1.0, 3000, 300, 0.25)
    au.thud(t0 + 10.3, 0.5)
    au.boing(t0 + 10.35, 0.15)
    au.pop(t0 + 11.5, 0.3, 600)
    au.sparkle(t0 + 11.5, 0.5, 0.06, 2)
    au.blip(t0 + 12.0, 1300, 0.2)
    au.sparkle(t0 + 14.6, 0.8, 0.07, 6)
    au.bell(t0 + 14.8, 1046, 0.12, 0.8)
    au.whoosh(t0 + 15.5, 1.9, 2500, 500, 0.3)
    for i in range(4):
        au.boing(t0 + 17.4 + i * 0.4, 0.1)
    # reencuentro: caja de música cálida
    mel = [(0, 72, 1), (1, 76, 1), (2, 79, 1.5), (3.5, 77, 0.5), (4, 76, 1), (5, 74, 1), (6, 72, 2),
           (8, 69, 1), (9, 72, 1), (10, 76, 1.5), (11.5, 74, 0.5), (12, 72, 2)]
    au.seq(t0 + 19.2, 96, mel, 'musicbox', 0.12)
    for (b, n) in ((0, 48), (4, 45), (8, 41), (12, 43)):
        au.note(t0 + 19.2 + b * 0.625, n, 2.6, 'pad', 0.07)
        au.note(t0 + 19.2 + b * 0.625, n + 7, 2.6, 'pad', 0.05)
    au.heart(t0 + 24.7, 0.25)
    au.heart(t0 + 25.4, 0.2)


SCENES.append(Scene('abuela', 30.0, a_draw, a_sound, A_LINES))

# ====================================================================== 6. LA ABUELA SE BORRA
B_LINES = [
    (2.6, 5.6, 'MATHEO', 'Abu… ¿no ves lo que te está pasando?', [['abuela_x', '!?']]),
    (6.0, 7.8, 'ABUELA', '¿Qué cosa, nene?'),
    (12.2, 13.8, 'MATHEO', '¡ABU! ¡MIRATE!', ['eye', 'abuela_x', '!!']),
    (14.8, 16.4, 'ABUELA', '(grito)'),
    (17.8, 21.4, 'MATHEO', 'No… no, no, no. ¡ABUELA!', [['...'], ['no', 'no'], ['abuela', 'broken']]),
    (22.6, 25.8, 'MATHEO', '¡Eh! ¡EH! ¡A MÍ NO! ¡A MÍ N…!', [['!', '!'], ['head_scared', 'no', '!']]),
]
BX_A, BX_M = AB_X + 48, MAT_END - 48
HOLES_A = make_holes(BX_A, -AB_R, AB_R * 1.1, 26, 4)
HOLES_M = make_holes(BX_M, -M_R, M_R * 1.05, 26, 8)
B_END = 25.8


def b_draw(cr, t):
    cam = cam_kf(t, [(0, (AB_X + 150, -160.0, 1.45)), (8.0, (AB_X + 150, -160.0, 1.5)), (12.0, (AB_X + 120, -150.0, 1.7)),
                     (17.0, (AB_X + 150, -160.0, 1.5)), (21.5, (BX_M, -150.0, 1.85)), (25.8, (BX_M, -140.0, 2.2))],
                 shake_amt=(10 if 22.6 < t < B_END else 0))
    if t >= B_END:
        cr.set_source_rgb(0, 0, 0)
        cr.paint()
        return
    head_world(cr, t, cam)
    cr.save()
    cam.apply(cr)
    # --- abuela
    ero = 0.0
    if t >= 1.2:
        ero = 0.25 * seg(t, 1.2, 3.0) + 0.75 * seg(t, 7.8, 11.0)
    op = talk(t, B_LINES, 'ABUELA')
    look = (-1.0, 0.0) if t < 14.0 else (0.0, 1.0)
    mth = 'smile' if t < 7.8 else 'o'
    if t >= 14.8:
        mth = 'scream'
    if op is not None and t < 14.8:
        mth = 'talk'
    if t < 16.6:
        if ero < 1.0:
            ground_shadow(cr, BX_A, 2, AB_R * (1 - ero), 0.45)
            eroded(cr, lambda c: abuela_head(c, BX_A, -AB_R, AB_R, mth, look, clothes='color', parts=('ball', 'hair')),
                   HOLES_A, ero, t)
        if t < 11.0:
            parts = ('eyes', 'mouth')
        elif t < 12.0:
            parts = ('eye1', 'mouth')
        else:
            parts = ('pupil', 'mouth')
        fl = 1.0 if t < 10.0 else (0.7 + 0.3 * abs(math.sin(t * 20)))
        abuela_head(cr, BX_A, -AB_R + (math.sin(t * 2) * 6 if t > 11 else 0), AB_R, mth,
                    (0.0, 0.8) if t >= 14.0 else look, parts=parts, alpha=fl,
                    open_amt=op if op is not None else 1.0)
    elif t < 17.8:
        k = seg(t, 16.6, 17.8)
        for i in range(14):
            a = i * 0.45
            px = BX_A + math.cos(a) * 80 * k + math.sin(i) * 30
            py = -AB_R - k * 260 * (0.5 + (i % 3) * 0.3)
            star(cr, px, py, 12 * (1 - k), a + k * 4, 1 - k, mix(SKIN, GOLD, 0.5))
    # --- Matheo
    opm = talk(t, B_LINES, 'MATHEO')
    meye, mmth, mlook = 'happy', 'smile', (-1.0, 0.0)
    if t >= 1.8:
        meye, mmth = 'surprised', 'o'
    if t >= 2.6:
        meye = 'worried'
    if t >= 12.2:
        meye = 'scared'
    if 17.8 <= t < 21.6:
        meye, mmth = 'sad', 'sad'
        mlook = (-1.0, 0.4)
    if t >= 21.6:
        meye, mmth = 'surprised', 'o'
        mlook = (0.0, 1.0) if t < 22.6 else (0.0, 0.3)
    if t >= 22.6:
        meye = 'scared'
    if opm is not None:
        mmth = 'talk' if t < 22.6 else 'scream'
    mero = 0.55 * seg(t, 21.6, B_END)
    mdx = shake(t, 5, 45)[0] if t >= 22.6 else 0.0
    ground_shadow(cr, BX_M, 2, M_R, 0.45)
    eroded(cr, lambda c: matheo_head(c, BX_M + mdx, -M_R, M_R, meye, mmth, mlook, bumped=True,
                                     open_amt=opm if opm is not None else 1.0, blink=pulse(t, 9.3),
                                     sweating=t >= 12.2 and not (17.8 <= t < 21.6)),
           HOLES_M, mero, t)
    if 17.8 <= t < 21.6:
        tears(cr, BX_M, -M_R, M_R, t, seg(t, 18.0, 18.6))
    cr.restore()
    # globos
    if 6.0 <= t < 7.9:
        sx, sy = cam.to_screen(BX_A - AB_R * 0.9, -AB_R * 2.25)
        bubble(cr, sx, sy, 48, '?', seg(t, 6.0, 6.2) * (1 - seg(t, 7.6, 7.9)))
    if 14.4 <= t < 16.6:
        sx, sy = cam.to_screen(BX_A - AB_R * 0.6, -AB_R * 2.25)
        bubble(cr, sx, sy, 48, '!', seg(t, 14.4, 14.6))
    if 21.9 <= t < 22.8:
        sx, sy = cam.to_screen(BX_M + M_R * 0.9, -M_R * 2.2)
        bubble(cr, sx, sy, 48, '!', seg(t, 21.9, 22.1) * (1 - seg(t, 22.5, 22.6)))
    say(cr, cam, t, B_LINES, 'MATHEO', BX_M, -M_R * 2 - 15)
    # glitch: líneas de interferencia
    gl = 0.0
    if 1.2 <= t < 3.0 or 7.8 <= t < 16.6:
        gl = 0.4
    if t >= 21.6:
        gl = 0.3 + 0.5 * seg(t, 22.6, B_END)
    if gl > 0:
        rr = random.Random(int(t * 20))
        for i in range(int(6 * gl) + 1):
            y = rr.uniform(0, H)
            cr.rectangle(0, y, W, rr.uniform(2, 10))
            cr.set_source_rgba(1, 0.3, 0.4, 0.15 * gl)
            cr.fill()
    vignette(cr, 0.6 if t < 17.8 else 0.75)


def b_sound(au, t0):
    au.drone(t0, B_END, 0.1)
    # caja de música que se desafina
    mel = [(0, 72, 1), (1, 76, 1), (2, 79, 2), (4, 77, 1), (5, 76, 1), (6, 74, 2)]
    au.seq(t0, 96, mel, 'musicbox', 0.1, until=t0 + 2.0)
    for b in np.arange(1.2, 3.0, 0.23):
        au.blip(t0 + b, 180 + random.random() * 300, 0.06)
    au.blip(t0 + 1.8, 1300, 0.15)
    au.tension(t0 + 2.6, 3.0, 120, 0.1)
    au.blip(t0 + 6.0, 1000, 0.15)
    for b in np.arange(7.8, 16.6, 0.19):
        au.blip(t0 + b, 150 + random.random() * 400, 0.05)
    au.rumble(t0 + 7.8, 8.8, 0.12, 3.0)
    au.hit(t0 + 12.2, 0.2, 69)
    au.blip(t0 + 14.4, 1300, 0.2)
    au.pop(t0 + 16.6, 0.4, 700)
    au.sparkle(t0 + 16.6, 1.0, 0.06, 7)
    # tristeza
    sad = [(0, 69, 1.5), (1.5, 67, 0.5), (2, 65, 1), (3, 64, 3)]
    au.seq(t0 + 17.4, 70, sad, 'musicbox', 0.12)
    for (b, n) in ((0, 41), (2, 40)):
        au.note(t0 + 17.4 + b * 0.857, n, 2.0, 'pad', 0.08)
        au.note(t0 + 17.4 + b * 0.857, n + 3, 2.0, 'pad', 0.06)
    # Matheo también
    au.blip(t0 + 21.9, 1300, 0.2)
    for b in np.arange(21.6, B_END, 0.15):
        au.blip(t0 + b, 150 + random.random() * 500, 0.07)
    au.tension(t0 + 22.6, 3.2, 180, 0.22)
    au.rumble(t0 + 22.6, 3.2, 0.2)


SCENES.append(Scene('borrado', 26.4, b_draw, b_sound, B_LINES))


# ====================================================================== 7. EL TSUNAMI ROJO
T_LINES = [
    (8.0, 10.4, 'OR', '¡Maldita cosa! ¡Abrite!', [['angry', '!!'], ['door', 'angry']]),
    (11.6, 13.6, 'OR', 'Ay no. Esto no es bue…', [['wave', '!'], ['wave', 'no', '...']]),
]
WALL_X = 9000.0
T_OR_X = WALL_X - 170


def red_wave(cr, fx, t, alpha=1.0):
    """Ola roja en pantalla: todo lo que queda a la izquierda de fx (borde frontal) es ola."""
    if fx <= -300:
        return
    cr.save()
    pts = []
    for i in range(41):
        y = -40 + i * (H + 80) / 40
        k = y / H
        bulge = 140 * math.sin(math.pi * clamp(k, 0, 1)) + 30 * math.sin(y * 0.02 + t * 6)
        crest = -160 * math.exp(-((k - 0.12) / 0.09) ** 2)
        pts.append((fx + bulge + crest, y))
    cr.move_to(-400, -40)
    for p in pts:
        cr.line_to(*p)
    cr.line_to(-400, H + 40)
    cr.close_path()
    g = cairo.LinearGradient(fx - 900, 0, fx + 150, 0)
    g.add_color_stop_rgba(0, 0.45, 0.0, 0.05, alpha)
    g.add_color_stop_rgba(0.8, 0.85, 0.05, 0.12, alpha)
    g.add_color_stop_rgba(1, 1.0, 0.35, 0.4, alpha)
    cr.set_source(g)
    cr.fill()
    # espuma
    rr = random.Random(int(t * 10))
    for (px, py) in pts[1:-1]:
        for j in range(2):
            circle(cr, px + rr.uniform(-25, 20), py + rr.uniform(-20, 20), rr.uniform(10, 30))
            cr.set_source_rgba(1, 0.75, 0.78, 0.8 * alpha)
            cr.fill()
    # vetas
    cr.set_line_width(6)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(14):
        y = (i * 97 + t * 400) % (H + 200) - 100
        x0 = fx - 250 - (i * 53) % 500
        cr.move_to(x0, y)
        cr.line_to(x0 - 260, y + 40)
        cr.set_source_rgba(1, 0.5, 0.55, 0.35 * alpha)
        cr.stroke()
    cr.restore()


def mystery_wall(cr, t):
    x0 = WALL_X
    cr.rectangle(x0, -2400, 4000, 2400)
    g = cairo.LinearGradient(x0, 0, x0 + 600, 0)
    g.add_color_stop_rgb(0, 0.2, 0.17, 0.28)
    g.add_color_stop_rgb(1, 0.12, 0.1, 0.18)
    cr.set_source(g)
    cr.fill()
    cr.set_line_width(4)
    cr.set_source_rgba(0.05, 0.04, 0.08, 0.7)
    for row in range(16):
        y = -row * 150
        cr.move_to(x0, y)
        cr.line_to(x0 + 4000, y)
        off = 120 if row % 2 else 0
        for c in range(14):
            cr.move_to(x0 + off + c * 240, y)
            cr.line_to(x0 + off + c * 240, y - 150)
    cr.stroke()
    cr.rectangle(x0 - 8, -2400, 16, 2400)
    setc(cr, INK)
    cr.fill()
    # puerta sellada con runas
    cr.save()
    door(cr, x0 + 160, 0, 300, 520, hexc('2b2440'), None, alpha=1.0, dark=hexc('2b2440'))
    for i in range(6):
        a = -math.pi + i * math.pi / 5
        rx = x0 + 310 + math.cos(a) * 110
        ry = -330 + math.sin(a) * 110
        glow = 0.4 + 0.4 * math.sin(t * 3 + i)
        star(cr, rx, ry, 18, a, 0.4 + 0.5 * glow, hexc('b48cff'))
    cr.restore()


def t_draw(cr, t):
    if t < 4.6:
        # la gema se vuelve estrella
        cam = cam_kf(t, [(0, (PORTAL[0], PORTAL[1] + 40, 1.6)), (4.6, (PORTAL[0], PORTAL[1] + 20, 2.0))],
                     shake_amt=4 + 10 * seg(t, 0.3, 4.4))
        head_world(cr, t, cam)
        cr.save()
        cam.apply(cr)
        gx, gy = PORTAL
        k = seg(t, 2.5, 4.0)
        if k <= 0:
            tremble = shake(t, 4 + 8 * seg(t, 0.3, 2.5), 60)
            gem(cr, gx + tremble[0], gy + tremble[1], 50, 'red', t=t * 3)
            # grietas de luz
            for i in range(int(seg(t, 0.8, 2.5) * 8)):
                a = i * 0.8
                cr.move_to(gx, gy)
                cr.line_to(gx + math.cos(a) * 90, gy + math.sin(a) * 90)
            cr.set_line_width(4)
            cr.set_source_rgba(1, 0.9, 0.9, 0.8)
            cr.stroke()
        else:
            star(cr, gx, gy, 50 + 160 * ease_out_back(k), t * (2 + 6 * k), 1.0, GEM_R)
            star(cr, gx, gy, (50 + 160 * ease_out_back(k)) * 0.45, -t * 4, 0.9, hexc('ffb0b8'))
        cr.restore()
        red_light(cr, cam, gx, gy, 0.6 + 0.8 * seg(t, 0.3, 4.4), 600)
        fl = seg(t, 4.0, 4.6)
        if fl > 0:
            cr.set_source_rgba(1, 0.85, 0.88, fl)
            cr.paint()
        vignette(cr, 0.6)
        fade(cr, 1 - seg(t, 0, 0.3), (0, 0, 0))
        return
    if t < 7.5:
        # la ola barre el mundo
        cam = cam_kf(t, [(4.6, (PORTAL[0] + 400, -400.0, 0.55)), (7.5, (PORTAL[0] + 700, -400.0, 0.52))], shake_amt=12)
        head_world(cr, t, cam)
        cr.save()
        cam.apply(cr)
        # Matheo, medio borrado, a punto de ser alcanzado
        mx = BX_M
        eroded(cr, lambda c: matheo_head(c, mx, -M_R, M_R, 'scared', 'scream', (-1.0, 0.0), bumped=True),
               HOLES_M, 0.6, t)
        cr.restore()
        # onda expansiva
        sx, sy = cam.to_screen(*PORTAL)
        k = seg(t, 4.6, 5.6)
        if k < 1:
            circle(cr, sx, sy, 50 + k * 1600)
            cr.set_line_width(40 * (1 - k) + 4)
            cr.set_source_rgba(1, 0.7, 0.75, 1 - k)
            cr.stroke()
        fx = lerp(-200, W + 600, ease(seg(t, 4.9, 7.4)))
        red_wave(cr, fx, t)
        vignette(cr, 0.55)
        fl = 1 - seg(t, 4.6, 5.0)
        if fl > 0:
            cr.set_source_rgba(1, 0.85, 0.88, fl)
            cr.paint()
        return
    # OR en la pared misteriosa
    cam = cam_kf(t, [(7.5, (T_OR_X + 120, -260.0, 1.0)), (10.6, (T_OR_X + 60, -200.0, 1.3)), (13.6, (T_OR_X, -170.0, 1.55))],
                 shake_amt=(6 if 8.0 < t < 10.4 and (t * 1.67) % 1 < 0.2 else 0) + (10 * seg(t, 12.0, 14.6)))
    head_world(cr, t, cam)
    cr.save()
    cam.apply(cr)
    mystery_wall(cr, t)
    op = talk(t, T_LINES, 'OR')
    look = (1.0, -0.2)
    mth = 'flat'
    anger = 0.0
    hand = (T_OR_X + 170, -150)
    if 8.0 <= t < 10.5:
        ph = ((t - 8.0) / 0.6) % 1.0
        hand = (T_OR_X + 160 + 40 * math.sin(ph * math.pi), -150 - 30 * math.sin(ph * math.pi))
        anger = 0.55
    if t >= 10.6:
        look = keyframes(t, [(10.6, (1.0, -0.2)), (11.0, (-1.0, 0.0))])
        hand = (T_OR_X + 140, -60)
        mth = 'o'
    if t >= 13.2:
        mth = 'scream'
    if op is not None and t < 13.2:
        mth = 'talk'
    ground_shadow(cr, T_OR_X, 2, OR_R, 0.45)
    or_head(cr, T_OR_X, -OR_R, OR_R, mth, look, glow=0.8, arm=hand, anger=anger,
            open_amt=op if op is not None else 1.0)
    cr.restore()
    if 10.9 <= t < 12.0:
        sx, sy = cam.to_screen(T_OR_X - OR_R * 0.8, -OR_R * 2.25)
        bubble(cr, sx, sy, 50, '!', seg(t, 10.9, 11.05) * (1 - seg(t, 11.8, 12.0)))
    # luz de la ola que se acerca
    rl = seg(t, 10.4, 13.6)
    if rl > 0:
        g = cairo.LinearGradient(0, 0, W, 0)
        g.add_color_stop_rgba(0, 1, 0.1, 0.15, 0.6 * rl)
        g.add_color_stop_rgba(0.7, 1, 0.1, 0.15, 0.0)
        cr.rectangle(0, 0, W, H)
        cr.set_source(g)
        cr.fill()
    fx = lerp(-300, W + 500, ease(seg(t, 13.4, 14.6)))
    red_wave(cr, fx, t)
    say(cr, cam, t, T_LINES, 'OR', T_OR_X, -OR_R * 2 - 15)
    vignette(cr, 0.55)
    if t >= 14.6:
        pul = 0.06 * math.sin(t * 5)
        cr.set_source_rgb(0.82 + pul, 0.05, 0.1)
        cr.paint()
    if t >= 15.5:
        fade(cr, seg(t, 15.5, 16.0), (0.82, 0.05, 0.1))


def t_sound(au, t0):
    for b in np.arange(0.3, 2.5, 0.09):
        au.blip(t0 + b, 200 + random.random() * 900, 0.05 + 0.05 * (b / 2.5))
    au.rumble(t0 + 0.3, 4.3, 0.3, 2.0)
    au.tension(t0 + 1.5, 3.0, 300, 0.2)
    au.bell(t0 + 2.5, 1318, 0.2, 1.5)
    au.sparkle(t0 + 2.5, 1.5, 0.08, 11)
    au.hit(t0 + 4.0, 0.45, 49)
    au.whoosh(t0 + 4.0, 0.6, 5000, 500, 0.4)
    au.roar(t0 + 4.6, 3.0, 0.55)
    # pared
    au.drone(t0 + 7.5, 7.0, 0.1)
    for b in (8.2, 8.8, 9.4, 10.0):
        au.thud(t0 + b, 0.55)
    au.blip(t0 + 10.9, 1300, 0.2)
    au.hit(t0 + 11.0, 0.25, 65)
    au.roar(t0 + 10.6, 4.0, 0.5)
    au.whoosh(t0 + 13.4, 1.2, 300, 3000, 0.5)
    au.hit(t0 + 14.6, 0.5, 41)
    au.rumble(t0 + 14.6, 1.4, 0.4, 0.05)


SCENES.append(Scene('tsunami', 16.0, t_draw, t_sound, T_LINES))


# ====================================================================== main
def main():
    args = sys.argv[1:]
    if args and args[0] == 'preview':
        times = [float(v) for v in args[1].split(',')]
        for p in preview(SCENES, times, args[2]):
            print(p)
        return
    if args and args[0] == 'render':
        n = int(args[1])
        out = args[2] if len(args) > 2 else os.path.join(HERE, '..', 'video', 'CABEZAS_parte1.mp4')
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        total, starts = render_episode(SCENES[:n + 1], out)
        print(f'listo: {out} ({total:.1f}s)')
        for sc, s0 in zip(SCENES[:n + 1], starts):
            print(f'  {sc.name:12s} {int(s0 // 60)}:{s0 % 60:04.1f}')
        return
    acc = 0
    for sc in SCENES:
        print(f'{sc.name:12s} {acc:6.1f} -> {acc + sc.dur:6.1f}')
        acc += sc.dur


if __name__ == '__main__':
    main()
