"""Countryballs Mandístico · «El Nuevo Mundo» · PARTE 2: Nadie conoce a MM Manda. Empieza y termina en negro.

Uso: python3 nm2.py | render [salida.mp4] | preview T1,T2,... prefijo
"""
import math, os, sys, random
import cairo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ep1
import mundo as M
from mundo import W, H, cball, FLAGS, tierra, top_hat, paper_hat, subtitle, draw_world, center_of, OWNER
from nm1 import vignette, bob, poof
from cab import hexc, setc, circle, ellipse, rrect, fill_stroke, poly, text, star, INK, WHITE
from engine import Scene, Cam, cam_kf, render_episode, preview, fade
from minipiloto import clamp, seg, ease, ease_out, ease_out_back, lerp, keyframes, pulse

ROOT = os.path.dirname(os.path.abspath(__file__))
SCENES = []
MMX, MMY = center_of('MM MANDA')
MXX, MXY = center_of('MÉXICO')


def ball_on(cr, cam, name, r_world, eyes='normal', look=(0, 0), face=0.0, dy=0.0, sc=1.0, alpha=1.0, rot=0.0, at=None,
            sx=1.0, sy=1.0):
    x, y = at or center_of(name)
    r = r_world * cam.z * sc
    px, py = cam.to_screen(x, y)
    cball(cr, px, py - r * 0.4 + dy, r, FLAGS[name], eyes, look, face, alpha=alpha, rot=rot, sx=sx, sy=sy)
    return px, py - r * 0.4 + dy, r


# ====================================================================== 1. EL DESPERTAR
D_LINES = [
    (3.2, 5.4, 'ARGENTINA', '¿Eh? ¿Dónde quedó mi mar?'),
    (6.0, 7.6, 'ARGENTINA', 'Ah… ahí está.'),
    (10.6, 12.8, 'RUSIA', 'Sigo siendo grande. Bien.'),
    (15.6, 17.4, 'ANDORRA', '¡Acá estoy!'),
    (18.0, 19.8, 'ANDORRA', '¡ACÁ ABAJO!'),
]
D_NAMES = ['RUSIA', 'CANADÁ', 'EE. UU.', 'CHINA', 'BRASIL', 'AUSTRALIA', 'ARGENTINA', 'MÉXICO', 'COLOMBIA',
           'ALEMANIA', 'INGLATERRA', 'URUGUAY', 'GUATEMALA']


def d_draw(cr, t):
    ARG = center_of('ARGENTINA')
    RUS = center_of('RUSIA')
    AND = center_of('ANDORRA')
    cam = cam_kf(t, [(0, (0.0, 60.0, 0.42)), (2.6, (0.0, 60.0, 0.42)), (3.2, (ARG[0], ARG[1], 1.3)),
                     (8.6, (ARG[0] + 80, ARG[1] + 60, 1.2)), (9.6, (RUS[0], RUS[1], 1.4)), (13.6, (RUS[0], RUS[1], 1.5)),
                     (14.6, (AND[0], AND[1] - 20, 3.2)), (20.4, (AND[0], AND[1] - 20, 3.6))])
    draw_world(cr, cam)
    wake = lambda i: 'closed' if t < 1.0 + i * 0.1 else 'normal'
    for i, n in enumerate(D_NAMES):
        if n in ('ARGENTINA', 'RUSIA'):
            continue
        ball_on(cr, cam, n, 52, wake(i), (math.sin(t + i), 0))
    # Argentina busca el mar
    look = (-1.0, 0.0)
    if 3.2 <= t < 6.0:
        look = keyframes(t, [(3.2, (-1.0, 0.0)), (4.0, (1.0, 0.0)), (4.8, (-1.0, 0.0)), (5.6, (0.0, 1.0))])
    if t >= 6.0:
        look = (-1.0, 1.0)
    ball_on(cr, cam, 'ARGENTINA', 60, 'wide' if 3.2 <= t < 6.0 else wake(6), look, dy=bob(t, D_LINES, 'ARGENTINA') * cam.z)
    # Rusia: enorme
    rk = ease_out_back(seg(t, 9.8, 10.4))
    rr_ = lerp(52, 240, rk)
    ball_on(cr, cam, 'RUSIA', rr_, 'smug' if t > 10.6 else wake(0), (0, 0.2), dy=bob(t, D_LINES, 'RUSIA') * cam.z)
    # Andorra: chiquitita
    jump = -abs(math.sin(t * 9)) * 6 if 15.6 <= t < 19.8 else 0
    ball_on(cr, cam, 'ANDORRA', 7, 'wide' if t > 15.6 else 'normal', (0, -1), dy=jump * cam.z * 0.2)
    if t >= 18.0:
        x, y = cam.to_screen(*AND)
        text(cr, '↓', x, y - 110, 70, hexc('ffd23a'), outline=INK, alpha=seg(t, 18.0, 18.3))
    subtitle(cr, t, D_LINES)
    vignette(cr, 0.3)
    fade(cr, 1 - seg(t, 0, 0.6))
    fade(cr, seg(t, 20.0, 20.6))


def d_sound(au, t0):
    au.note(t0, 55, 3.0, 'pad', 0.06)
    for i in range(len(D_NAMES)):
        au.blip(t0 + 1.0 + i * 0.1, 900 + i * 40, 0.06)
    for i in range(3):
        au.blip(t0 + 3.4 + i * 0.8, 1100, 0.08)
    au.bell(t0 + 6.0, 1046, 0.1, 1.0)
    au.whoosh(t0 + 9.6, 0.5, 400, 1500, 0.12)
    au.note(t0 + 9.8, 36, 1.6, 'bass', 0.2)
    for i in range(6):
        au.blip(t0 + 15.6 + i * 0.35, 2200, 0.08)


SCENES.append(Scene('despertar', 20.6, d_draw, d_sound, D_LINES))

# ====================================================================== 2. MÉXICO
X_LINES = [
    (2.4, 5.8, 'MÉXICO', 'Bueno, ya que nadie quiere este territorio, lo agarraré.'),
    (9.4, 13.2, 'MM MANDA', '¡HEY HEY HEY! ¿Qué hacés, México? ¿Por qué me robás territorio?'),
    (14.0, 16.2, 'MÉXICO', 'Perdón, no sabía que existías.'),
    (17.4, 20.8, 'MÉXICO', '…Igual ya es mío. Si lo querés, ganámelo en el torneo.'),
    (22.0, 26.6, 'MM MANDA', '¡Trato! Te reto… ¡y armá tu equipo, que yo armo el mío!'),
    (27.4, 29.0, 'MÉXICO', 'Ja. Hecho.'),
]
MM_CELLS = sorted(M.cells_of('MM MANDA'), key=lambda i: -M.SEEDS[i][0])
KEEP = MM_CELLS[0]
TAKE = [i for i in MM_CELLS if i != KEEP]
TAKE_T = 6.4


def owner_at(t):
    if t < TAKE_T:
        return None
    o = dict(OWNER)
    for k, i in enumerate(TAKE):
        if t >= TAKE_T + 0.5 + k * 0.4:
            o[i] = 'MÉXICO'
    return o


def x_draw(cr, t):
    mid = ((MXX + MMX) / 2, (MXY + MMY) / 2)
    cam = cam_kf(t, [(0, (mid[0], mid[1] - 40, 1.4)), (6.0, (mid[0] + 60, mid[1] - 40, 1.6)),
                     (9.4, (mid[0] + 60, mid[1] - 40, 1.6)), (13.4, (mid[0] + 40, mid[1] - 40, 1.7)),
                     (30.0, (mid[0] + 40, mid[1] - 40, 1.75))],
                 shake_amt=(8 if 9.4 < t < 10.6 else 0))
    flash = {}
    for k, i in enumerate(TAKE):
        ta = TAKE_T + 0.5 + k * 0.4
        if ta - 0.4 <= t < ta:
            flash[i] = seg(t, ta - 0.4, ta - 0.1)
    draw_world(cr, cam, owner=owner_at(t), flash=flash)
    # México
    me, ml = 'normal', (1.0, 0.0)
    if 2.4 <= t < 6.0:
        me = 'happy'
    if 9.4 <= t < 14.0:
        me, ml = 'wide', (1.0, 0.2)
    if 14.0 <= t < 17.4:
        me = 'half'
    if 17.4 <= t < 22.0:
        me = 'smug'
    if 22.0 <= t < 27.4:
        me = 'half'
    if t >= 27.4:
        me = 'smug'
    ball_on(cr, cam, 'MÉXICO', 75, me, ml, -0.4 if t > 9.4 else 0.3, dy=bob(t, X_LINES, 'MÉXICO') * cam.z,
            at=(MXX + 40, MXY))
    # MM Manda: no se lo ve hasta que salta
    kx, ky = M.SEEDS[KEEP]
    pop_ = ease_out_back(seg(t, 9.0, 9.5))
    if pop_ > 0:
        sc = 1 + 0.2 * seg(t, 9.4, 9.7) * (1 - seg(t, 12.8, 13.2))
        eyes = 'angry' if t < 14.0 else ('wide' if t < 17.4 else ('angry' if t < 22.0 else 'smug'))
        if t >= 26.6:
            eyes = 'happy'
        jump = -abs(math.sin(t * 10)) * 30 if 9.4 <= t < 13.2 else 0
        x, y, r = ball_on(cr, cam, 'MM MANDA', 32 * pop_, eyes, (-1.0, 0.0), -0.4, dy=(bob(t, X_LINES, 'MM MANDA') + jump) * cam.z,
                          sc=sc, at=(kx, ky))
        # la galera, escondida detrás
        top_hat(cr, x + r * 0.7, y + r * 0.7, r * 0.8, 0.5)
    ep1.qmark(cr, *cam.to_screen(MXX + 40, MXY - 140), t, 0.4, 2.2, '?', 90)
    subtitle(cr, t, X_LINES)
    vignette(cr, 0.3)
    fade(cr, 1 - seg(t, 0, 0.5))
    fade(cr, seg(t, 29.6, 30.2))


def x_sound(au, t0):
    au.note(t0, 50, 6.0, 'pad', 0.06)
    au.blip(t0 + 0.5, 800, 0.12)
    for k in range(len(TAKE)):
        au.pop(t0 + TAKE_T + 0.5 + k * 0.4, 0.25, 500 + k * 80)
    au.hit(t0 + 9.4, 0.4, 49)
    au.boing(t0 + 9.1, 0.2, 200, 700)
    au.blip(t0 + 14.0, 700, 0.1)
    au.tension(t0 + 17.4, 3.4, 180, 0.08)
    au.bell(t0 + 22.0, 1318, 0.12, 1.2)
    for i, n in enumerate((67, 72, 76)):
        au.note(t0 + 26.6 + i * 0.12, n, 0.5, 'pluck', 0.12)
    au.hit(t0 + 27.4, 0.3, 44)


SCENES.append(Scene('mexico', 30.2, x_draw, x_sound, X_LINES))

# ====================================================================== 3. EL FIXTURE
F_LINES = [
    (1.4, 4.4, 'TIERRA', 'Bueno… sin mi galera me tuve que hacer esta.'),
    (5.4, 8.0, 'TIERRA', '¡Así queda el Torneo del Nuevo Mundo!'),
    (24.0, 27.0, 'TIERRA', '¡Que empiece el Round 1!'),
]
MATCHES = [('ROUND 1', 'ARGENTINA', 'INGLATERRA'), ('ROUND 2', 'URUGUAY', 'GUATEMALA'),
           ('ROUND 3', 'ALEMANIA', 'COLOMBIA'), ('ROUND 4', 'CANADÁ', 'EE. UU.'), ('FINAL', 'MM MANDA', 'MÉXICO')]
SHORT = {'ARGENTINA': 'Argentina', 'INGLATERRA': 'Inglaterra', 'URUGUAY': 'Uruguay', 'GUATEMALA': 'Guatemala',
         'ALEMANIA': 'Alemania', 'COLOMBIA': 'Colombia', 'CANADÁ': 'Canadá', 'EE. UU.': 'EE. UU.',
         'MM MANDA': 'MM Manda', 'MÉXICO': 'México'}


def chalk_text(cr, s, x, y, size, alpha, color=(0.95, 0.95, 0.9), align='center'):
    text(cr, s, x, y, size, tuple(color)[:3] + (1.0,), align=align, alpha=alpha)


def f_draw(cr, t):
    # aula: pared + pizarra
    setc(cr, hexc('e8dcc4'))
    cr.paint()
    cr.rectangle(0, H * 0.86, W, H * 0.14)
    setc(cr, hexc('a06b45'))
    cr.fill()
    bx0, by0, bw, bh = 520, 70, 1320, 820
    rrect(cr, bx0 - 24, by0 - 24, bw + 48, bh + 48, 16)
    fill_stroke(cr, hexc('8a5a2b'), 6)
    rrect(cr, bx0, by0, bw, bh, 8)
    setc(cr, hexc('234a3a'))
    cr.fill()
    chalk_text(cr, 'TORNEO DEL NUEVO MUNDO', bx0 + bw / 2, by0 + 70, 56, seg(t, 5.2, 5.8), (1, 0.92, 0.5))
    for k, (rnd, a_, b_) in enumerate(MATCHES):
        t0 = 8.6 + k * 2.8
        a = seg(t, t0, t0 + 0.4)
        y = by0 + 175 + k * 132
        final = rnd == 'FINAL'
        chalk_text(cr, rnd, bx0 + 150, y, 40, a, (1, 0.8, 0.5) if final else (0.85, 0.95, 1.0))
        k2 = ease_out_back(seg(t, t0 + 0.3, t0 + 0.8))
        cball(cr, bx0 + 380, y, 44 * k2, FLAGS[a_], 'angry' if final else 'normal', (1, 0), 0.3, shadow=False)
        chalk_text(cr, SHORT[a_], bx0 + 440, y, 40, a, align='left')
        chalk_text(cr, 'vs', bx0 + 760, y, 40, a, (1, 0.9, 0.4))
        cball(cr, bx0 + 860, y, 44 * k2, FLAGS[b_], 'angry' if final else 'normal', (-1, 0), -0.3, shadow=False)
        chalk_text(cr, SHORT[b_], bx0 + 920, y, 40, a, align='left')
        if final:
            # subrayado
            cr.move_to(bx0 + 90, y + 40)
            cr.line_to(bx0 + 90 + 1100 * seg(t, t0 + 0.6, t0 + 1.4), y + 40)
            cr.set_line_width(5)
            cr.set_source_rgba(1, 0.8, 0.5, a)
            cr.stroke()
    # la Tierra con sombrero de papel y una tiza
    tx, ty, tr = 270, 640, 150
    eyes = 'happy' if t < 5.4 else ('normal' if t < 24.0 else 'happy')
    look = (1.0, -0.4) if 8.0 <= t < 24.0 else (0.4, 0.0)
    hopv = -abs(math.sin(t * 8)) * 30 if t >= 24.0 else 0
    tierra(cr, tx, ty + bob(t, F_LINES, 'TIERRA') + hopv, tr, eyes, look, hat=False)
    paper_hat(cr, tx + tr * 0.1, ty - tr * 0.9 + bob(t, F_LINES, 'TIERRA') + hopv, tr * 1.1)
    # la tiza que escribe
    if 8.4 <= t < 22.6:
        k = int((t - 8.6) / 2.8)
        y = by0 + 175 + min(k, 4) * 132
        cx = bx0 + 300 + ((t - 8.6) % 2.8) / 2.8 * 900
        rrect(cr, cx - 6, y - 40, 12, 40, 4)
        fill_stroke(cr, WHITE, 2)
    subtitle(cr, t, F_LINES)
    vignette(cr, 0.3)
    fade(cr, 1 - seg(t, 0, 0.6))
    fade(cr, seg(t, 27.6, 28.4))


def f_sound(au, t0):
    ev = []
    prog = [(60, 64, 67), (62, 65, 69), (64, 67, 71), (65, 69, 72)]
    for bar in range(10):
        ch = prog[bar % 4]
        for i in range(4):
            ev.append((bar * 4 + i, ch[i % 3] + 12, 0.45))
    au.seq(t0 + 0.4, 108, ev, 'musicbox', 0.05, until=t0 + 23.8)
    au.bell(t0 + 5.4, 1318, 0.12, 1.2)
    for k in range(len(MATCHES)):
        for j in range(5):
            au.blip(t0 + 8.6 + k * 2.8 + j * 0.18, 2600 + (j % 2) * 300, 0.04)   # tiza
        au.pop(t0 + 8.9 + k * 2.8, 0.18, 500 + k * 60)
    au.hit(t0 + 8.6 + 4 * 2.8, 0.35, 44)
    au.drums(t0 + 24.0, 120, 2, 'x.x.xxx.', 0.2, until=t0 + 27.6)
    au.bell(t0 + 24.2, 1568, 0.15, 1.6)


SCENES.append(Scene('fixture', 28.4, f_draw, f_sound, F_LINES))


def main():
    args = sys.argv[1:]
    if args and args[0] == 'preview':
        for p in preview(SCENES, [float(v) for v in args[1].split(',')], args[2]):
            print(p)
        return
    if args and args[0] == 'render':
        out = args[1] if len(args) > 1 else os.path.join(ROOT, '..', 'video', 'NUEVO_MUNDO_parte2.mp4')
        total, _ = render_episode(SCENES, out)
        print(f'listo: {out} ({total:.1f}s)')
        return
    acc = 0
    for sc in SCENES:
        print(f'{sc.name:12s} {acc:6.1f} -> {acc + sc.dur:6.1f}')
        acc += sc.dur


if __name__ == '__main__':
    main()
