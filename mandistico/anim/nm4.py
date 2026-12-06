"""Countryballs Mandístico · «El Nuevo Mundo» · PARTE 4: Rounds 3 y 4 + el ERROR. Empieza y termina en negro.

Uso: python3 nm4.py | render [salida.mp4] | preview T1,T2,... prefijo
"""
import math, os, sys, random
import cairo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ep1
import mundo as M
from mundo import W, H, cball, FLAGS, tierra, paper_hat, top_hat, subtitle, draw_world, center_of, cells_of, SEEDS, OWNER
from nm1 import vignette, bob
from batalla import conquest_order, Timeline, round_card, winner_banner
from cab import hexc, text, setc, rrect, fill_stroke, INK, WHITE
from engine import Scene, Cam, cam_kf, render_episode, preview, fade
from minipiloto import seg, ease, ease_out_back, lerp
import nm2, nm3

ROOT = os.path.dirname(os.path.abspath(__file__))
SCENES = []


def referee(cr, t, lines, x=W - 140, y=150, r=80):
    b = bob(t, lines, 'TIERRA')
    tierra(cr, x, y + b, r, 'normal', (-0.6, 0.4), hat=False)
    paper_hat(cr, x + r * 0.1, y - r * 0.9 + b, r * 1.1)


def ball_at(cr, cam, name, pos, r_world, eyes='normal', look=(0, 0), face=0.0, dy=0.0, alpha=1.0, sc=1.0):
    if pos is None:
        return None
    r = r_world * cam.z * sc
    x, y = cam.to_screen(*pos)
    cball(cr, x, y - r * 0.3 + dy, r, FLAGS[name], eyes, look, face, alpha=alpha)
    return x, y - r * 0.3 + dy, r


def card(num, a, b):
    return Scene('card' + num[-3], 4.0, lambda cr, t: (round_card(cr, t, num, a, b),
                                                       fade(cr, 1 - seg(t, 0, 0.4)), fade(cr, seg(t, 3.6, 4.0))),
                 lambda au, t0: (au.hit(t0 + 0.2, 0.4, 44), au.pop(t0 + 1.0, 0.3, 500), au.pop(t0 + 1.6, 0.3, 400),
                                 au.bell(t0 + 2.2, 1318, 0.15, 1.2)))


def battle_music(au, t0, t1, prog, bpm=140, bars=16, pat='x.h.o.h.'):
    mel, bass = [], []
    for bar in range(bars):
        ch = prog[bar % len(prog)]
        for i in range(8):
            mel.append((bar * 4 + i * 0.5, ch[(i * 2) % 3] + 12, 0.35))
        bass.append((bar * 4, ch[0] - 24, 1.8))
        bass.append((bar * 4 + 2, ch[0] - 24, 1.8))
    au.seq(t0, bpm, mel, 'pluck', 0.07, until=t1)
    au.seq(t0, bpm, bass, 'bass', 0.12, until=t1)
    au.drums(t0, bpm, bars, pat, 0.12, until=t1)


def fanfare(au, t):
    au.bell(t, 1568, 0.15, 1.6)
    for i, n in enumerate((72, 76, 79, 84)):
        au.note(t + i * 0.12, n, 0.7, 'pluck', 0.14)


# ====================================================================== ROUND 3 · Alemania vs Colombia
SCENES.append(card('ROUND 3!!', 'ALEMANIA', 'COLOMBIA'))
G_LINES = [
    (0.8, 3.0, 'COLOMBIA', '¡Ese río es mío!'),
    (3.4, 5.4, 'ALEMANIA', 'Nein. Es mío.'),
    (5.8, 7.0, 'TIERRA', '¡A pelear!'),
    (7.4, 9.8, 'COLOMBIA', '¡Ataco por todos lados a la vez!'),
    (10.6, 12.6, 'ALEMANIA', 'Primero: un plan.'),
    (13.0, 15.8, 'ALEMANIA', 'Paso uno. Paso dos. Paso tres.'),
    (18.6, 21.0, 'COLOMBIA', '¡Eso no vale, tiene pizarra!'),
    (23.0, 24.6, 'ALEMANIA', 'Orden.'),
]
DE_C = cells_of('ALEMANIA')
CO_C = cells_of('COLOMBIA')
_r = random.Random(7)
RAID = _r.sample(DE_C, 6)
TL3 = Timeline()
TL3.take(7.6, 0.3, RAID, 'COLOMBIA')
TL3.take(16.2, 0.15, RAID, 'ALEMANIA')
CO_ORDER = conquest_order(DE_C, CO_C)
TL3.take(17.2, 0.28, CO_ORDER, 'ALEMANIA')
R3_END = 17.2 + 0.28 * len(CO_ORDER)
_co = set(CO_C)
_mids = [((SEEDS[i][0] + SEEDS[j][0]) / 2, (SEEDS[i][1] + SEEDS[j][1]) / 2) for i in DE_C for j in M.ADJ[i] if j in _co]
_dx, _dy = center_of('COLOMBIA')[0] - center_of('ALEMANIA')[0], center_of('COLOMBIA')[1] - center_of('ALEMANIA')[1]
RIVER_PTS = sorted(_mids, key=lambda p: p[0] * -_dy + p[1] * _dx)


def river(cr, cam, t, alpha):
    if alpha <= 0 or len(RIVER_PTS) < 2:
        return
    cr.save()
    cam.apply(cr)
    p = RIVER_PTS
    ex = ((p[0][0] - p[1][0]) * 0.8, (p[0][1] - p[1][1]) * 0.8)
    ey = ((p[-1][0] - p[-2][0]) * 0.8, (p[-1][1] - p[-2][1]) * 0.8)
    pts = [(p[0][0] + ex[0], p[0][1] + ex[1])] + p + [(p[-1][0] + ey[0], p[-1][1] + ey[1])]
    cr.move_to(*pts[0])
    for k in range(1, len(pts) - 1):
        mx, my = (pts[k][0] + pts[k + 1][0]) / 2, (pts[k][1] + pts[k + 1][1]) / 2
        cr.curve_to(pts[k][0], pts[k][1], pts[k][0], pts[k][1], mx, my)
    cr.line_to(*pts[-1])
    cr.set_line_cap(1)
    cr.set_line_join(1)
    cr.set_line_width(30 / max(cam.z, 0.3))
    cr.set_source_rgba(1, 1, 1, alpha)
    cr.stroke_preserve()
    cr.set_line_width(20 / max(cam.z, 0.3))
    cr.set_source_rgba(0.2, 0.55, 0.95, alpha)
    cr.stroke()
    cr.restore()


def plan_board(cr, t, t0, t1):
    a = seg(t, t0, t0 + 0.4) * (1 - seg(t, t1 - 0.4, t1))
    if a <= 0:
        return
    k = ease_out_back(seg(t, t0, t0 + 0.5))
    cr.save()
    cr.translate(330, 420)
    cr.scale(k, k)
    rrect(cr, -260, -190, 520, 380, 14)
    fill_stroke(cr, hexc('8a5a2b'), 6)
    rrect(cr, -240, -170, 480, 340, 8)
    setc(cr, hexc('234a3a'))
    cr.fill()
    text(cr, 'PLAN', 0, -130, 44, (1, 0.92, 0.5, 1.0))
    for n in range(3):
        p = seg(t, t0 + 0.8 + n * 1.2, t0 + 1.8 + n * 1.2)
        y = -60 + n * 80
        text(cr, f'{n + 1}.', -190, y, 40, (0.95, 0.95, 0.9, 1.0), alpha=seg(p, 0, 0.2))
        if p > 0:
            cr.move_to(-140, y)
            cr.line_to(-140 + 300 * p, y)
            cr.set_line_width(7)
            cr.set_source_rgba(0.95, 0.95, 0.9, 1)
            cr.stroke()
            if p >= 1:
                cr.move_to(160, y - 18)
                cr.line_to(185, y)
                cr.line_to(160, y + 18)
                cr.stroke()
    cr.restore()


def g_draw(cr, t):
    dc, cc = center_of('ALEMANIA'), center_of('COLOMBIA')
    mid = ((dc[0] + cc[0]) / 2, (dc[1] + cc[1]) / 2)
    cam = cam_kf(t, [(0, (mid[0], mid[1], 1.25)), (6.0, (mid[0], mid[1], 1.35)), (17.0, (mid[0] + 60, mid[1], 1.25)),
                     (29.0, (mid[0], mid[1], 1.3))], shake_amt=(5 if 7.6 < t < 9.6 else 0))
    draw_world(cr, cam, owner=TL3.owner(t), flash=TL3.flash(t))
    river(cr, cam, t, 1 - seg(t, R3_END - 2, R3_END))
    TL3.popups(cr, cam, t)
    de = 'half' if t < 3.4 else 'normal'
    if 7.6 <= t < 10.6:
        de = 'wide'
    if 10.6 <= t < 17:
        de = 'smug'
    if t >= 17:
        de = 'angry' if t < R3_END else 'happy'
    ball_at(cr, cam, 'ALEMANIA', TL3.center(t, 'ALEMANIA'), 62, de, (0.8, 0.8), 0.3, dy=bob(t, G_LINES, 'ALEMANIA'))
    cpos = TL3.center(t, 'COLOMBIA')
    if cpos is None and t < R3_END + 0.5:
        cpos = SEEDS[CO_ORDER[-1]]
    if cpos and t < R3_END + 0.5:
        ce = 'angry' if t < 17 else 'wide'
        jitter = (math.sin(t * 30) * 8, 0) if 7.4 <= t < 10.4 else (0, 0)
        ball_at(cr, cam, 'COLOMBIA', (cpos[0] + jitter[0], cpos[1]), 55 * (1 - 0.4 * seg(t, 17, R3_END)), ce,
                (-0.8, -0.8), -0.3, dy=bob(t, G_LINES, 'COLOMBIA'), alpha=1 - seg(t, R3_END, R3_END + 0.5))
    plan_board(cr, t, 10.6, 16.4)
    referee(cr, t, G_LINES)
    winner_banner(cr, t, R3_END + 0.6, 'ALEMANIA')
    subtitle(cr, t, G_LINES)
    vignette(cr, 0.3)
    fade(cr, 1 - seg(t, 0, 0.4))
    fade(cr, seg(t, 28.2, 29.0))


def g_sound(au, t0):
    au.hit(t0 + 3.4, 0.3, 45)
    au.bell(t0 + 6.0, 1046, 0.2, 1.4)
    battle_music(au, t0 + 7.2, t0 + 10.4, [(62, 66, 69), (64, 67, 71)], 170, 6, 'xhxhxhxh')
    for n in range(3):
        au.blip(t0 + 11.4 + n * 1.2, 600 + n * 150, 0.1)
    battle_music(au, t0 + 16.2, t0 + R3_END, [(55, 59, 62), (57, 60, 64), (53, 57, 60), (55, 59, 62)], 120, 6)
    for (te, i, who) in TL3.events:
        au.pop(t0 + te, 0.12, 450 if who == 'ALEMANIA' else 330)
    fanfare(au, t0 + R3_END + 0.6)


SCENES.append(Scene('round3', 29.0, g_draw, g_sound, G_LINES))

# ====================================================================== ROUND 4 · Canadá vs EE. UU.
SCENES.append(card('ROUND 4!!', 'CANADÁ', 'EE. UU.'))
C_LINES = [
    (1.0, 3.6, 'EE. UU.', '¿En serio me van a hacer pelear con él? Jaja.'),
    (4.0, 5.2, 'TIERRA', '¡A pelear!'),
    (7.0, 10.4, 'EE. UU.', '*bosteza* Uh… Canadá, ¿por qué seguís todavía acá?'),
    (13.0, 15.4, 'EE. UU.', 'Vamos, que no tengo tiempo para esto.'),
    (15.6, 18.6, 'EE. UU.', 'Dejate ganar de una vez, que tengo ganas de un Starbucks.'),
    (23.0, 25.4, 'EE. UU.', '¿Eh? ¿Por qué hay tanto rojo por acá?'),
    (29.0, 31.2, 'CANADÁ', 'Adiós… Estados Unidos.'),
]
CA_C = cells_of('CANADÁ')
US_C = cells_of('EE. UU.')
US_ORDER = conquest_order(CA_C, US_C)
TL4 = Timeline()
_step = (28.4 - 5.6) / (len(US_ORDER) - 1)
TL4.take(5.6, _step, US_ORDER[:-1], 'CANADÁ')
TL4.take(31.4, 0.1, US_ORDER[-1:], 'CANADÁ')
LAST_US = US_ORDER[-1]


def c_draw(cr, t):
    cc, uc = center_of('CANADÁ'), center_of('EE. UU.')
    mid = ((cc[0] + uc[0]) / 2, (cc[1] + uc[1]) / 2)
    cam = cam_kf(t, [(0, (mid[0], mid[1], 0.55)), (20.0, (mid[0], mid[1] + 80, 0.6)),
                     (27.0, SEEDS[LAST_US] + (1.1,)), (32.0, SEEDS[LAST_US] + (1.3,)), (36.0, (mid[0], mid[1], 0.6))],
                 shake_amt=(8 if 31.2 < t < 32.0 else 0))
    draw_world(cr, cam, owner=TL4.owner(t), flash=TL4.flash(t))
    if t < 26:
        TL4.popups(cr, cam, t)
    # Canadá: callada, paciente
    ce = 'half'
    if t >= 28.6:
        ce = 'smug' if t < 31.4 else 'happy'
    ball_at(cr, cam, 'CANADÁ', cc, 150, ce, (0.0, 1.0), 0.0, dy=bob(t, C_LINES, 'CANADÁ'))
    # EE. UU.: con los ojos cerrados hasta que abre
    upos = TL4.center(t, 'EE. UU.')
    if t >= 21.0:
        upos = SEEDS[LAST_US]
    if t < 31.8:
        ue = 'closed'
        if 7.0 <= t < 10.4 and math.sin(t * 2) > 0.3:
            ue = 'half'
        if t >= 23.0:
            ue = 'wide'
        if t >= 29.0:
            ue = 'half'
        shrink = 1 - 0.55 * seg(t, 19.0, 23.0)
        ball_at(cr, cam, 'EE. UU.', upos, 140 * shrink, ue, (0, -1.0), 0.2, dy=bob(t, C_LINES, 'EE. UU.'),
                alpha=1 - seg(t, 31.4, 31.8))
        if 7.0 <= t < 10.4 and upos:   # bostezo: «zzz»
            x, y = cam.to_screen(*upos)
            text(cr, 'z', x + 90 + 20 * math.sin(t * 2), y - 120 - 30 * ((t * 0.8) % 1), 50, WHITE, outline=INK,
                 alpha=0.8)
    referee(cr, t, C_LINES)
    winner_banner(cr, t, 31.8, 'CANADÁ')
    subtitle(cr, t, C_LINES)
    vignette(cr, 0.3)
    fade(cr, 1 - seg(t, 0, 0.4))
    fade(cr, seg(t, 35.2, 36.0))


def c_sound(au, t0):
    au.boing(t0 + 3.0, 0.1, 400, 250)
    au.bell(t0 + 4.2, 1046, 0.2, 1.4)
    battle_music(au, t0 + 5.6, t0 + 22.6, [(57, 60, 64), (55, 59, 62), (53, 57, 60), (52, 55, 59)], 90, 7, 'x...o...')
    for (te, i, who) in TL4.events:
        if te < 22:
            au.pop(t0 + te, 0.08, 420)
    au.tension(t0 + 23.0, 8.0, 160, 0.1)
    au.hit(t0 + 31.4, 0.5, 40)
    fanfare(au, t0 + 31.8)


SCENES.append(Scene('round4', 36.0, c_draw, c_sound, C_LINES))

# ====================================================================== EL «ERROR»
E_LINES = [
    (0.8, 3.4, 'TIERRA', '¡Y ahora… la gran FINAL!'),
    (7.6, 10.2, 'TIERRA', '¿Qué pasa? ¡Mi magia no anda!'),
    (11.0, 13.4, 'TIERRA', '¡¿Dónde está mi galera?!'),
]


def final_owner():
    o = dict(OWNER)
    for tl in (nm3.TL1, nm3.TL2, TL3, TL4):
        o.update(tl.owner(1e9))
    for i in nm2.TAKE:
        o[i] = 'MÉXICO'
    return o


FINAL_OWNER = final_owner()


def e_draw(cr, t):
    glitch = seg(t, 4.0, 4.4) * (1 - seg(t, 13.6, 14.2))
    if t < 14.2:
        cam = Cam(0.0, 0.0, 0.42)
        cam = cam_kf(t, [(0, (0.0, 60.0, 0.42)), (14.2, (0.0, 60.0, 0.45))], shake_amt=10 * glitch)
        colors = None
        if glitch > 0:
            rr = random.Random(int(t * 10))
            colors = {n: hexc(rr.choice(['ff2a2a', '111111', 'ffffff', 'ff00ff', '00ff66'])) + (1.0,) for n in set(FINAL_OWNER.values())}
        draw_world(cr, cam, owner=FINAL_OWNER, t=t, glitch=glitch, colors=colors)
        # la Tierra grande delante
        tx, ty, tr = W / 2, H * 0.5, 200
        eyes = 'happy' if t < 4.0 else ('wide' if t < 11.0 else 'angry')
        sh = (math.sin(t * 40) * 6 * glitch, 0)
        tierra(cr, tx + sh[0], ty + bob(t, E_LINES, 'TIERRA'), tr, eyes, (0, 0), hat=False)
        paper_hat(cr, tx + tr * 0.1 + sh[0], ty - tr * 0.9 + bob(t, E_LINES, 'TIERRA'), tr * 1.1)
        # chispitas que fallan
        if 3.4 <= t < 4.2:
            for k in range(8):
                a = k / 8 * math.tau
                d = 220 + 200 * seg(t, 3.4, 4.0)
                text(cr, '✦', tx + math.cos(a) * d, ty + math.sin(a) * d, 50, hexc('ffd23a'), alpha=1 - seg(t, 3.8, 4.2))
        if glitch > 0:
            rr = random.Random(int(t * 8))
            n = int(3 + 15 * seg(t, 4.0, 10.0))
            for _ in range(n):
                x, y = rr.uniform(150, W - 150), rr.uniform(60, H - 200)
                if abs(x - W / 2) < 420 and abs(y - H / 2) < 300:
                    x += 520 if x > W / 2 else -520
                rrect(cr, x - 130, y - 38, 260, 76, 6)
                setc(cr, hexc('c01818'))
                cr.fill()
                text(cr, 'ERROR', x, y, 52, WHITE)
            # franjas de glitch
            for _ in range(5):
                y = rr.uniform(0, H)
                cr.rectangle(0, y, W, rr.uniform(4, 22))
                cr.set_source_rgba(rr.random(), 0, rr.random(), 0.5 * glitch)
                cr.fill()
    else:
        # corte: MM Manda, con la galera escondida detrás, traga saliva
        mx, my = center_of('MM MANDA', FINAL_OWNER)
        cam = cam_kf(t - 14.2, [(0, (mx, my, 3.0)), (7.8, (mx, my, 3.6))])
        draw_world(cr, cam, owner=FINAL_OWNER, t=t)
        x, y = cam.to_screen(mx, my)
        r = 190
        peek = seg(t, 15.0, 15.6) * (1 - seg(t, 18.6, 19.0))
        top_hat(cr, x - r * 0.9 - 60 * peek, y - r * 0.2, r * 0.7, rot=-0.5)
        gulp = math.exp(-((t - 17.0) ** 2) * 20) * 0.06
        eyes = 'wide' if t < 18.6 else 'half'
        look = (-1.0, 0.2) if t < 16.4 else (1.0, -0.4)
        cball(cr, x, y - r * 0.3, r, FLAGS['MM MANDA'], eyes, look, 0.2, sx=1 + gulp, sy=1 - gulp)
        if 16.6 <= t < 18.4:
            text(cr, '*glup*', x + r * 1.3, y - r * 0.9, 64, WHITE, outline=INK, alpha=seg(t, 16.6, 16.9) * (1 - seg(t, 18.0, 18.4)))
        if 15.4 <= t < 18.4:   # gotita
            M.ellipse(cr, x + r * 0.9, y - r * 0.8 + 20 * seg(t, 15.4, 18.4), 14, 22) if hasattr(M, 'ellipse') else None
    subtitle(cr, t, E_LINES)
    vignette(cr, 0.35)
    fade(cr, 1 - seg(t, 0, 0.4))
    fade(cr, seg(t, 21.2, 22.0))


def e_sound(au, t0):
    au.bell(t0 + 0.8, 1318, 0.15, 1.0)
    for i, n in enumerate((60, 64, 67, 72)):
        au.note(t0 + 1.0 + i * 0.2, n, 0.6, 'pluck', 0.1)
    au.tension(t0 + 3.0, 1.0, 300, 0.08)
    for k in range(40):
        au.blip(t0 + 4.0 + k * 0.24, 200 + (k * 137) % 900, 0.07)
    au.rumble(t0 + 4.0, 9.6, 0.25, 0.1)
    au.hit(t0 + 11.0, 0.4, 38)
    au.boing(t0 + 17.0, 0.14, 220, 120)


SCENES.append(Scene('error', 22.0, e_draw, e_sound, E_LINES))


def main():
    args = sys.argv[1:]
    if args and args[0] == 'preview':
        for p in preview(SCENES, [float(v) for v in args[1].split(',')], args[2]):
            print(p)
        return
    if args and args[0] == 'render':
        out = args[1] if len(args) > 1 else os.path.join(ROOT, '..', 'video', 'NUEVO_MUNDO_parte4.mp4')
        total, _ = render_episode(SCENES, out)
        print(f'listo: {out} ({total:.1f}s)')
        return
    acc = 0
    for sc in SCENES:
        print(f'{sc.name:12s} {acc:6.1f} -> {acc + sc.dur:6.1f}')
        acc += sc.dur


if __name__ == '__main__':
    main()
