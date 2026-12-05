"""Countryballs Mandístico · «El Nuevo Mundo» · PARTE 1: El reinicio. Empieza y termina en negro.

Uso: python3 nm1.py | render [salida.mp4] | preview T1,T2,... prefijo
"""
import math, os, sys, random
import cairo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ep2 import flag_chile, flag_bolivia
import ep1
import mundo as M
from mundo import W, H, cball, FLAGS, tierra, top_hat, subtitle, space_bg, speech_word, draw_world, center_of
from cab import hexc, setc, circle, ellipse, rrect, fill_stroke, poly, text, star, INK, WHITE
from engine import Scene, Cam, cam_kf, render_episode, preview, fade
from minipiloto import clamp, seg, ease, ease_out, ease_out_back, lerp, keyframes, pulse

ROOT = os.path.dirname(os.path.abspath(__file__))
SCENES = []
MMX, MMY = center_of('MM MANDA')


def vignette(cr, amt=0.4):
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.4, W / 2, H / 2, H * 0.95)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0, amt)
    cr.set_source(g)
    cr.paint()


def bob(t, lines, who):
    for ln in lines:
        if ln[2] == who and ln[0] <= t < ln[1]:
            return -abs(math.sin((t - ln[0]) * 9)) * 10
    return 0.0


def flag_dots(cr, x, y, r):
    cr.rectangle(x - r, y - r, 2 * r, 2 * r)
    setc(cr, hexc('ff8ac8'))
    cr.fill()
    for i in range(-3, 4):
        for j in range(-3, 4):
            circle(cr, x + i * r * 0.32 + (j % 2) * r * 0.16, y + j * r * 0.32, r * 0.08)
            setc(cr, hexc('fff36b'))
            cr.fill()


def flag_checker(cr, x, y, r):
    n = 6
    for i in range(n):
        for j in range(n):
            cr.rectangle(x - r + i * 2 * r / n, y - r + j * 2 * r / n, 2 * r / n + 1, 2 * r / n + 1)
            setc(cr, hexc('ff5a3c') if (i + j) % 2 else hexc('5a3cff'))
            cr.fill()


def flag_yellow(cr, x, y, r):
    cr.rectangle(x - r, y - r, 2 * r, 2 * r)
    setc(cr, hexc('ffe600'))
    cr.fill()


def poof(cr, x, y, r, k):
    if not 0 < k < 1:
        return
    for i in range(10):
        a = i / 10 * 6.28
        d = r * (0.6 + 0.9 * ease_out(k))
        circle(cr, x + math.cos(a) * d, y + math.sin(a) * d, r * 0.35 * (1 - k))
        cr.set_source_rgba(1, 1, 1, 0.9 * (1 - k))
        cr.fill()


# ====================================================================== 0. TÍTULO
def s0_draw(cr, t):
    cam = Cam(0.0, 0.0, 0.42 + 0.01 * t, 0.5)
    draw_world(cr, cam)
    cr.set_source_rgba(0.02, 0.03, 0.08, 0.72)
    cr.paint()
    a = seg(t, 0.3, 0.8) * (1 - seg(t, 4.2, 4.8))
    k = ease_out_back(seg(t, 0.3, 0.9))
    cr.save()
    cr.translate(W / 2, H * 0.42)
    cr.scale(k, k)
    cr.translate(-W / 2, -H * 0.42)
    text(cr, 'COUNTRYBALLS', W / 2, H * 0.30, 110, WHITE, outline=INK, alpha=a)
    text(cr, 'MANDÍSTICO', W / 2, H * 0.30 + 130, 130, hexc('3fe6c8'), outline=INK, alpha=a)
    cr.restore()
    a2 = seg(t, 1.2, 1.7) * (1 - seg(t, 4.2, 4.8))
    text(cr, 'EL NUEVO MUNDO', W / 2, H * 0.30 + 270, 70, hexc('ffd23a'), outline=INK, alpha=a2)
    pk = ease_out_back(seg(t, 1.6, 2.2))
    cball(cr, W / 2 - 160, H * 0.83, 90 * pk, M.flag_mmm2, 'happy', alpha=a2)
    tierra(cr, W / 2 + 160, H * 0.83, 100 * pk, 'normal', (-0.6, 0), alpha=a2)
    fade(cr, 1 - seg(t, 0, 0.4))
    fade(cr, seg(t, 4.4, 5.0))


def s0_sound(au, t0):
    for i, n in enumerate((60, 64, 67, 72, 76)):
        au.note(t0 + 0.3 + i * 0.12, n, 0.6, 'pluck', 0.16)
    au.bell(t0 + 1.2, 1318, 0.14, 1.5)
    au.note(t0 + 1.2, 48, 3.4, 'pad', 0.08)
    au.boing(t0 + 1.7, 0.2, 200, 600)


SCENES.append(Scene('titulo', 5.0, s0_draw, s0_sound))

# ====================================================================== 1. EL ESPEJO
E_LINES = [
    (1.0, 3.4, 'MM MANDA', 'Ya es hora de cambiar de bandera.'),
    (5.2, 6.6, 'MM MANDA', 'Mmm… no.'),
    (8.2, 9.6, 'MM MANDA', 'Tampoco.'),
    (11.2, 12.8, 'MM MANDA', '¿Muy amarillo?'),
    (14.8, 16.8, 'MM MANDA', '¡Esta! ¡Perfecta!'),
]
SWAPS = [(4.4, flag_dots), (7.4, flag_checker), (10.4, flag_yellow), (14.0, M.flag_mmm2)]


def room(cr):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.93, 0.88, 0.80)
    g.add_color_stop_rgb(1, 0.85, 0.78, 0.68)
    cr.set_source(g)
    cr.paint()
    for i in range(14):
        cr.rectangle(i * 150, 0, 6, H * 0.78)
        cr.set_source_rgba(1, 1, 1, 0.25)
        cr.fill()
    cr.rectangle(0, H * 0.78, W, H * 0.22)
    setc(cr, hexc('a06b45'))
    cr.fill()
    cr.rectangle(0, H * 0.78, W, 10)
    setc(cr, hexc('6b4429'))
    cr.fill()


def e_draw(cr, t):
    room(cr)
    flag = ep1.flag_mmm
    for t0, f in SWAPS:
        if t >= t0 + 0.2:
            flag = f
    eyes = 'normal'
    if 5.2 <= t < 6.8 or 8.2 <= t < 9.8:
        eyes = 'half'
    if 11.2 <= t < 13.0:
        eyes = 'wide'
    if t >= 14.4:
        eyes = 'sparkle' if t < 16.0 else 'happy'
    bx, by, br = W * 0.36, H * 0.78 - 170, 160
    # espejo
    mx, my, mw, mh = W * 0.68, H * 0.47, 470, 640
    rrect(cr, mx - mw / 2 - 26, my - mh / 2 - 26, mw + 52, mh + 52, 60)
    fill_stroke(cr, hexc('c99a3a'), 8)
    rrect(cr, mx - mw / 2, my - mh / 2, mw, mh, 44)
    g = cairo.LinearGradient(mx - mw / 2, my - mh / 2, mx + mw / 2, my + mh / 2)
    g.add_color_stop_rgb(0, 0.78, 0.9, 0.97)
    g.add_color_stop_rgb(1, 0.6, 0.76, 0.88)
    cr.set_source(g)
    cr.fill()
    cr.save()
    rrect(cr, mx - mw / 2, my - mh / 2, mw, mh, 44)
    cr.clip()
    cball(cr, mx, by - 40 + bob(t, E_LINES, 'MM MANDA'), br * 0.9, flag, eyes, (-1.0, 0), -0.4)
    for k in range(3):
        cr.move_to(mx - mw / 2 + 60 + k * 120, my - mh / 2)
        cr.rel_line_to(-200, mh)
        cr.set_line_width(30)
        cr.set_source_rgba(1, 1, 1, 0.18)
        cr.stroke()
    cr.restore()
    cball(cr, bx, by + bob(t, E_LINES, 'MM MANDA'), br, flag, eyes, (1.0, 0), 0.4)
    for t0, f in SWAPS:
        poof(cr, bx, by, br, seg(t, t0, t0 + 0.8))
        poof(cr, mx, by - 40, br * 0.9, seg(t, t0, t0 + 0.8))
    ep1.sparkles(cr, bx, by, br, t, 14.3, 1.2, 12)
    subtitle(cr, t, E_LINES)
    vignette(cr, 0.35)
    fade(cr, 1 - seg(t, 0, 0.5))
    fade(cr, seg(t, 19.0, 20.0))


def e_sound(au, t0):
    ev = []
    prog = [(60, 64, 67), (65, 69, 72), (62, 65, 69), (67, 71, 74)]
    for bar in range(8):
        ch = prog[bar % 4]
        for i in range(4):
            ev.append((bar * 4 + i, ch[i % 3] + 12, 0.5))
    au.seq(t0 + 0.5, 100, ev, 'musicbox', 0.05, until=t0 + 13.8)
    for t_, f in SWAPS:
        au.pop(t0 + t_, 0.3, 500)
        au.whoosh(t0 + t_, 0.4, 600, 2500, 0.12)
    au.boing(t0 + 5.3, 0.12, 300, 200)
    au.boing(t0 + 8.3, 0.12, 280, 180)
    au.sparkle(t0 + 14.2, 1.6, 0.08, 4)
    for i, n in enumerate((72, 76, 79, 84)):
        au.note(t0 + 14.2 + i * 0.12, n, 0.7, 'pluck', 0.14)


SCENES.append(Scene('espejo', 20.0, e_draw, e_sound, E_LINES))

# ====================================================================== 2. LA TIERRA, HARTA
T_LINES = [
    (8.6, 13.4, 'TIERRA', 'Ya me tienen harto estos países con sus peleas, y peleas, y peleas…'),
    (14.4, 16.6, 'TIERRA', '¿Saben qué? Reiniciaré el mundo.'),
    (17.2, 19.4, 'TIERRA', 'Pero de una manera distinta.'),
]
PEQUES = [('ARGENTINA', ep1.flag_arg), ('CHILE', flag_chile), ('BOLIVIA', flag_bolivia), ('MÉXICO', M.flag_mexico),
          ('INGLATERRA', M.flag_uk), ('EE. UU.', M.flag_usa), ('RUSIA', M.flag_russia), ('CHINA', M.flag_china)]
QUARRELS = [(1.2, '¡Mío!', 0), (1.9, '¡No, mío!', 1), (2.8, '¡MÍO!', 4), (3.5, '¡Es mío!', 5), (4.4, '¡Mío!', 6),
            (5.0, '¡No!', 7), (5.8, '¡MÍOOO!', 2), (6.5, '¡Mío!', 3), (10.2, '¡Mío!', 0), (11.4, '¡No, mío!', 4)]


def t_draw(cr, t):
    space_bg(cr, t)
    z = lerp(0.9, 1.15, ease(seg(t, 7.0, 14.0)))
    ex, ey, er = W / 2, H * 0.5, 230 * z
    eyes = 'normal'
    if t > 4.0:
        eyes = 'half'
    if t > 8.6:
        eyes = 'angry'
    if t > 17.2:
        eyes = 'smug'
    hat_off = seg(t, 20.0, 20.8)
    shake = math.sin(t * 50) * 6 if 12.0 < t < 13.4 else 0
    tierra(cr, ex + shake, ey + bob(t, T_LINES, 'TIERRA'), er, eyes, (0, 0.1), hat=hat_off < 1)
    # bolitas orbitando y peleando
    for i, (name, fl) in enumerate(PEQUES):
        a = t * 0.35 + i * 2 * math.pi / len(PEQUES)
        rx, ry = er * 1.85, er * 0.95
        x, y = ex + math.cos(a) * rx, ey + math.sin(a) * ry
        front = math.sin(a) > 0
        r = 48 * (1.15 if front else 0.85)
        bump = math.sin(t * 7 + i) * 6
        cball(cr, x, y + bump, r, fl, 'angry', (math.cos(a + 1.5), 0), 0)
        for (q0, s, who) in QUARRELS:
            if who == i:
                speech_word(cr, x, y - r - 30, s, t, q0, q0 + 1.0, 42, hexc('ffd23a'))
    # sacarse la galera y agitarla
    if hat_off > 0:
        hx = lerp(ex + er * 0.15, ex + er * 1.2, ease(hat_off))
        hy = lerp(ey - er * 0.82, ey - er * 0.9, ease(hat_off)) + math.sin(t * 14) * 20 * seg(t, 21.0, 21.5)
        top_hat(cr, hx, hy, er, math.sin(t * 14) * 0.5 * seg(t, 21.0, 21.5))
        if t > 21.0:
            ep1.sparkles(cr, hx, hy - er * 0.4, er * 0.4, (t - 21.0) % 0.8 + 21.0, 21.0, 0.8, 8)
    subtitle(cr, t, T_LINES)
    vignette(cr, 0.4)
    fade(cr, 1 - seg(t, 0, 0.6))
    cr.set_source_rgba(1, 1, 1, seg(t, 23.4, 24.0))
    cr.paint()


def t_sound(au, t0):
    au.drone(t0, 24.0, 0.07)
    for (q0, s, who) in QUARRELS:
        au.blip(t0 + q0, 700 + who * 90, 0.12)
    au.hit(t0 + 8.6, 0.35, 44)
    au.rumble(t0 + 12.0, 1.4, 0.2, 0.2)
    au.tension(t0 + 14.4, 5.0, 180, 0.1)
    au.whoosh(t0 + 20.0, 0.8, 300, 1500, 0.15)
    au.sparkle(t0 + 21.0, 2.4, 0.08, 5)
    au.whoosh(t0 + 22.6, 1.4, 200, 4000, 0.35)
    au.bell(t0 + 23.6, 880, 0.2, 2.0)


SCENES.append(Scene('tierra', 24.0, t_draw, t_sound, T_LINES))

# ====================================================================== 3. EL REMOLDEO
R_LINES = [
    (14.4, 16.8, 'TIERRA', '¡Listo! Mismo tamaño… otra forma.'),
]
MELT = (0.6, 4.2)
BUILD = (3.6, 11.0)


def appear_fn(t):
    k = seg(t, *BUILD)
    def f(i):
        x, y = M.SEEDS[i]
        d = math.hypot(x / 2000, y / 1300) / 1.2
        return clamp((k * 1.35 - d) / 0.35, 0, 1)
    return f


def r_draw(cr, t):
    if t < 4.4:
        # el mapa viejo se derrite en franjas
        k = seg(t, *MELT)
        cam = Cam(ep1.MX - 200, ep1.MY + 300, 0.42, 0.5)
        cr.push_group()
        ep1.draw_map(cr, cam, set())
        src = cr.pop_group()
        setc(cr, M.OCEAN)
        cr.paint()
        for s in range(0, H, 24):
            dx = math.sin(s * 0.03 + t * 6) * 120 * k
            dy = k * k * (300 + 200 * math.sin(s * 0.11))
            cr.save()
            cr.rectangle(0, s, W, 24)
            cr.clip()
            cr.translate(dx, dy)
            cr.set_source(src)
            cr.paint_with_alpha(1 - k)
            cr.restore()
    else:
        cam = cam_kf(t, [(4.4, (0.0, 0.0, 0.34)), (BUILD[1], (0.0, 0.0, 0.42)),
                         (12.0, center_of('RUSIA') + (0.6,)), (13.6, center_of('RUSIA') + (0.6,)),
                         (14.2, (0.0, 0.0, 0.42)), (17.4, (0.0, 0.0, 0.42)),
                         (19.0, center_of('ANDORRA') + (2.2,)), (22.0, center_of('ANDORRA') + (2.6,))])
        draw_world(cr, cam, appear=appear_fn(t) if t < BUILD[1] + 0.4 else None)
        if 11.8 < t < 14.0:
            a = seg(t, 11.8, 12.1) * (1 - seg(t, 13.7, 14.0))
            x, y = cam.to_screen(*center_of('RUSIA'))
            cball(cr, x, y, 80, M.flag_russia, 'smug', alpha=a)
            text(cr, 'RUSIA: sigue siendo el más grande', W / 2, 110, 58, WHITE, outline=INK, alpha=a)
        if t > 19.0:
            a = seg(t, 19.0, 19.3)
            x, y = cam.to_screen(*center_of('ANDORRA'))
            cball(cr, x, y - 20, 26, M.flag_andorra, 'wide', alpha=a)
            text(cr, 'ANDORRA: sigue siendo chiquita', W / 2, 110, 58, WHITE, outline=INK, alpha=a)
    # la Tierra arriba, sin galera, agitándola
    tx, ty, tr = W * 0.86, H * 0.2, 110
    tierra(cr, tx, ty + bob(t, R_LINES, 'TIERRA'), tr, 'happy' if t > 11 else 'angry', hat=False)
    wave = math.sin(t * 14) * 0.6 if t < BUILD[1] else 0.0
    top_hat(cr, tx + tr * 1.1, ty - tr * 0.8 + (math.sin(t * 14) * 15 if t < BUILD[1] else 0), tr, wave)
    subtitle(cr, t, R_LINES)
    cr.set_source_rgba(1, 1, 1, 1 - seg(t, 0, 0.6))
    cr.paint()
    vignette(cr, 0.3)
    fade(cr, seg(t, 21.4, 22.0))


def r_sound(au, t0):
    au.whoosh(t0, 4.0, 2000, 100, 0.25)
    au.rumble(t0 + 0.6, 3.6, 0.3, 0.4)
    for i in range(30):
        au.pop(t0 + BUILD[0] + i * (BUILD[1] - BUILD[0]) / 30, 0.1, 400 + (i % 10) * 60)
    au.sparkle(t0 + BUILD[0], 7.0, 0.05, 6)
    au.bell(t0 + BUILD[1], 1046, 0.15, 1.6)
    au.note(t0 + 11.8, 41, 2.0, 'bass', 0.14)
    for i, n in enumerate((67, 72, 76, 79)):
        au.note(t0 + 14.4 + i * 0.12, n, 0.6, 'pluck', 0.12)
    au.note(t0 + 19.0, 88, 0.3, 'pluck', 0.12)
    au.note(t0 + 19.3, 91, 0.3, 'pluck', 0.1)


SCENES.append(Scene('remoldeo', 22.0, r_draw, r_sound, R_LINES))

# ====================================================================== 4. LA GALERA CAE
SLIP = 3.6
LAND = 7.0
HIDE = 10.4


def g_draw(cr, t):
    if t < SLIP + 1.6:
        # la Tierra festeja en el cielo y la galera se le resbala
        space_bg(cr, t, 8)
        ex, ey, er = W / 2, H * 0.45, 220
        hop = -abs(math.sin(t * 6)) * 30 if t < SLIP else 0
        eyes = 'happy' if t < SLIP + 0.3 else 'wide'
        tierra(cr, ex, ey + hop, er, eyes, hat=False)
        if t < SLIP:
            top_hat(cr, ex + er * 0.9, ey - er * 1.0 + hop + math.sin(t * 12) * 25, er, math.sin(t * 12) * 0.5)
        else:
            k = seg(t, SLIP, SLIP + 1.6)
            top_hat(cr, ex + er * 0.9 + k * 200, ey - er * 1.0 + k * k * 900, er, k * 6)
        text(cr, '¡Ja ja ja!', ex, ey - er * 1.6, 60, hexc('ffd23a'), outline=INK, alpha=seg(t, 0.4, 0.6) * (1 - seg(t, SLIP - 0.3, SLIP)))
        fade(cr, 1 - seg(t, 0, 0.5))
        return
    # baja hasta el mapa: cae al lado de MM Manda
    cam = cam_kf(t, [(SLIP + 1.6, (MMX, MMY - 400, 0.5)), (LAND, (MMX, MMY - 60, 2.2)), (18.0, (MMX + 40, MMY - 60, 2.5))],
                 shake_amt=(10 if LAND < t < LAND + 0.3 else 0))
    draw_world(cr, cam)
    bx, by = cam.to_screen(MMX, MMY)
    r = 26 * cam.z
    by -= r * 0.6
    # galera cayendo
    hk = seg(t, SLIP + 1.6, LAND)
    land_x = MMX + 60
    hx, hy = cam.to_screen(land_x, MMY)
    if t < LAND:
        top_hat(cr, hx + (1 - hk) * 300, hy - (1 - hk) ** 2 * 1400, r, (1 - hk) * 8)
    eyes, look = 'normal', (0.0, 0.0)
    if t >= LAND:
        eyes, look = 'wide', (1.0, 0.4)
    if t >= LAND + 1.2:
        eyes = 'sparkle'
    if t >= HIDE - 0.6:
        eyes, look = 'half', (-1.0, -0.2)
    if t >= HIDE + 2.0:
        look = (1.0, -0.2)
    if t >= HIDE + 3.2:
        eyes, look = 'smug', (0.0, 0.0)
    # la esconde detrás suyo
    hk2 = ease(seg(t, HIDE - 0.4, HIDE))
    if t >= LAND:
        hxx = lerp(hx, bx + r * 0.55, hk2)
        hyy = lerp(hy, by + r * 0.9, hk2)
        top_hat(cr, hxx, hyy, r * (1 - 0.15 * hk2), 0.4 * hk2 - (0 if t > LAND + 0.3 else (LAND + 0.3 - t) * 2))
    sq = 0.2 * pulse(t, LAND, 0.3)
    cball(cr, bx, by, r, M.flag_mmm2, eyes, look, 0.0, sx=1 + sq, sy=1 - sq)
    ep1.qmark(cr, bx + r * 0.9, by - r * 1.5, t, LAND + 0.1, LAND + 1.2, '!', 90, hexc('ffd23a'))
    if HIDE + 0.4 < t < HIDE + 3.2:
        ep1.qmark(cr, bx - r * 1.2, by - r * 1.4, t, HIDE + 0.4, HIDE + 3.2, '…', 70)
    vignette(cr, 0.35)
    fade(cr, seg(t, 17.2, 18.0))


def g_sound(au, t0):
    au.drone(t0, 5.0, 0.05)
    for i in range(6):
        au.boing(t0 + 0.2 + i * 0.5, 0.08, 300, 500)
    au.whoosh(t0 + SLIP, 0.6, 1200, 400, 0.2)
    au.blip(t0 + SLIP + 0.2, 600, 0.15)
    au.whoosh(t0 + SLIP + 1.6, LAND - SLIP - 1.6, 3000, 300, 0.25)
    au.thud(t0 + LAND, 0.5)
    au.boing(t0 + LAND + 0.1, 0.2, 200, 500)
    au.sparkle(t0 + LAND + 1.2, 1.4, 0.07, 3)
    au.whoosh(t0 + HIDE - 0.4, 0.4, 400, 900, 0.15)
    for i, n in enumerate((74, 72, 74, 71)):
        au.note(t0 + HIDE + 0.6 + i * 0.6, n, 0.5, 'pluck', 0.08)


SCENES.append(Scene('galera', 18.0, g_draw, g_sound))

# ====================================================================== 5. LA REGLA
L_LINES = [
    (1.0, 4.0, 'TIERRA', '¡Escuchen! Se acabaron las guerras porque sí.'),
    (4.6, 9.4, 'TIERRA', 'Si dos países quieren el mismo pedazo, lo resuelven en el Torneo del Nuevo Mundo.'),
    (10.0, 13.0, 'TIERRA', 'Quien pierda, pasa a ser del ganador.'),
    (14.6, 16.8, 'TIERRA', '…¿Alguien vio mi galera?'),
    (18.0, 20.4, 'MM MANDA', '♪ ♪ ♪'),
]
SHOWN = ['RUSIA', 'CANADÁ', 'EE. UU.', 'CHINA', 'BRASIL', 'AUSTRALIA', 'ARGENTINA', 'MÉXICO', 'COLOMBIA', 'ALEMANIA',
         'INGLATERRA', 'URUGUAY', 'GUATEMALA', 'ANDORRA']


def l_draw(cr, t):
    if t < 17.4:
        cam = Cam(0.0, 80.0, 0.4, 0.5)
    else:
        cam = cam_kf(t, [(17.4, (0.0, 80.0, 0.4)), (18.4, (MMX, MMY - 60, 2.4)), (24.0, (MMX, MMY - 60, 2.6))])
    draw_world(cr, cam)
    # las bolitas en sus países
    for i, n in enumerate(SHOWN):
        x, y = cam.to_screen(*center_of(n))
        k = ease_out_back(seg(t, 0.2 + i * 0.08, 0.6 + i * 0.08))
        look = (0.0, -1.0)
        eyes = 'normal' if t < 10 else ('wide' if t < 14.6 else 'half')
        cball(cr, x, y, 22 * cam.z / 0.4 * k, FLAGS[n], eyes, look)
    bx, by = cam.to_screen(MMX, MMY)
    r = max(26 * cam.z, 24)
    by -= r * 0.6
    top_hat(cr, bx + r * 0.55, by + r * 0.9, r * 0.85, 0.4)
    eyes = 'normal' if t < 14.6 else ('half' if t < 17.4 else 'closed')
    cball(cr, bx, by + bob(t, L_LINES, 'MM MANDA'), r, M.flag_mmm2, eyes, (-0.6, -0.6) if t < 17.4 else (0, 0))
    if t >= 18.0:
        for k_ in range(3):
            kk = ((t - 18.0) * 0.7 + k_ / 3) % 1
            text(cr, '♪', bx + r * 0.8 + kk * r * 1.2, by - r * 0.8 - kk * r * 1.5, r * 0.5, INK, alpha=(1 - kk) * seg(t, 18.0, 18.3))
    # la Tierra en el cielo, sin galera (con un cartel del torneo)
    if t < 17.4:
        tx, ty, tr = W * 0.5, 150, 110
        eyes_t = 'normal' if t < 14.6 else 'wide'
        tierra(cr, tx, ty + bob(t, L_LINES, 'TIERRA'), tr, eyes_t, (0, 0.5), hat=False)
        a = seg(t, 5.6, 6.0) * (1 - seg(t, 13.0, 13.4))
        if a > 0:
            s_ = ease_out_back(seg(t, 5.6, 6.0))
            cr.save()
            cr.translate(W / 2, 330)
            cr.scale(s_, s_)
            rrect(cr, -440, -60, 880, 120, 30)
            fill_stroke(cr, hexc('1d2433'), 6)
            text(cr, 'TORNEO DEL NUEVO MUNDO', 0, 0, 56, hexc('ffd23a'), alpha=a)
            cr.restore()
        if 10.0 <= t < 13.4:   # flecha: el perdedor pasa al ganador
            a = seg(t, 10.0, 10.3) * (1 - seg(t, 13.0, 13.4))
            k = seg(t, 10.3, 12.0)
            cball(cr, W / 2 - 220, 380, 60, ep1.flag_plain, 'happy', alpha=a)
            col = ep1.flag_plain
            cball(cr, W / 2 + 220, 380, 60 * (1 - 0.6 * k), lambda c, x, y, r: (c.rectangle(x - r, y - r, 2 * r, 2 * r), setc(c, hexc('ff7a59')), c.fill()),
                  'wide', alpha=a * (1 - k))
            text(cr, '→', W / 2, 380, 90, WHITE, outline=INK, alpha=a)
    subtitle(cr, t, L_LINES)
    vignette(cr, 0.3)
    fade(cr, 1 - seg(t, 0, 0.5))
    fade(cr, seg(t, 23.0, 24.0))


def l_sound(au, t0):
    au.note(t0 + 0.4, 48, 9.0, 'pad', 0.07)
    for i in range(len(SHOWN)):
        au.pop(t0 + 0.3 + i * 0.08, 0.08, 500 + i * 30)
    au.bell(t0 + 5.6, 1318, 0.15, 1.6)
    for i, n in enumerate((72, 76, 79, 84)):
        au.note(t0 + 5.6 + i * 0.1, n, 0.6, 'pluck', 0.12)
    au.whoosh(t0 + 10.3, 1.6, 400, 1600, 0.12)
    au.blip(t0 + 14.6, 900, 0.12)
    au.tension(t0 + 15.0, 2.4, 200, 0.08)
    for i, n in enumerate((79, 76, 79, 81, 79, 76, 74, 76)):   # silbido
        au.note(t0 + 18.0 + i * 0.32, n, 0.3, 'musicbox', 0.08)


SCENES.append(Scene('regla', 24.0, l_draw, l_sound, L_LINES))


def main():
    args = sys.argv[1:]
    if args and args[0] == 'preview':
        for p in preview(SCENES, [float(v) for v in args[1].split(',')], args[2]):
            print(p)
        return
    if args and args[0] == 'render':
        out = args[1] if len(args) > 1 else os.path.join(ROOT, '..', 'video', 'NUEVO_MUNDO_parte1.mp4')
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        total, _ = render_episode(SCENES, out)
        print(f'listo: {out} ({total:.1f}s)')
        return
    acc = 0
    for sc in SCENES:
        print(f'{sc.name:12s} {acc:6.1f} -> {acc + sc.dur:6.1f}')
        acc += sc.dur


if __name__ == '__main__':
    main()
