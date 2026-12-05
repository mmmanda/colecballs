"""Countryballs Mandístico · «El Nuevo Mundo» · PARTE 3: Rounds 1 y 2. Empieza y termina en negro.

Uso: python3 nm3.py | render [salida.mp4] | preview T1,T2,... prefijo
"""
import math, os, sys
import cairo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ep1
import mundo as M
from mundo import W, H, cball, FLAGS, tierra, paper_hat, subtitle, draw_world, center_of, cells_of, SEEDS
from nm1 import vignette, bob
from batalla import conquest_order, Timeline, round_card, winner_banner
from cab import hexc, text, INK, WHITE
from engine import Scene, Cam, cam_kf, render_episode, preview, fade
from minipiloto import seg, ease, ease_out_back, lerp, keyframes, pulse

ROOT = os.path.dirname(os.path.abspath(__file__))
SCENES = []


def referee(cr, t, lines, x=W - 140, y=150, r=80):
    """La Tierra de árbitro, con sombrero de papel."""
    b = bob(t, lines, 'TIERRA')
    tierra(cr, x, y + b, r, 'normal', (-0.6, 0.4), hat=False)
    paper_hat(cr, x + r * 0.1, y - r * 0.9 + b, r * 1.1)


def ball_at(cr, cam, name, pos, r_world, eyes='normal', look=(0, 0), face=0.0, dy=0.0, alpha=1.0, rot=0.0, sc=1.0):
    if pos is None:
        return None
    r = r_world * cam.z * sc
    x, y = cam.to_screen(*pos)
    cball(cr, x, y - r * 0.3 + dy * cam.z, r, FLAGS[name], eyes, look, face, alpha=alpha, rot=rot)
    return x, y - r * 0.3 + dy * cam.z, r


# ====================================================================== ROUND 1 · cartel
SCENES.append(Scene('card1', 4.0, lambda cr, t: (round_card(cr, t, 'ROUND 1!!', 'ARGENTINA', 'INGLATERRA'),
                                                  fade(cr, 1 - seg(t, 0, 0.4)), fade(cr, seg(t, 3.6, 4.0))),
                    lambda au, t0: (au.hit(t0 + 0.2, 0.4, 44), au.pop(t0 + 1.0, 0.3, 500), au.pop(t0 + 1.6, 0.3, 400),
                                    au.bell(t0 + 2.2, 1318, 0.15, 1.2))))

# ====================================================================== ROUND 1 · Argentina vs Inglaterra
A_LINES = [
    (1.0, 3.0, 'INGLATERRA', 'Las Malvinas son mi…'),
    (3.2, 4.6, 'ARGENTINA', 'Ni lo termines.'),
    (5.4, 7.0, 'TIERRA', '¡A pelear!'),
    (8.2, 10.8, 'INGLATERRA', '¡Ja! Mis barcos llegan a todos lados.'),
    (12.4, 15.6, 'ARGENTINA', 'Tus islas están todas separadas… ¡y yo estoy toda junta!'),
    (16.4, 19.4, 'INGLATERRA', '¡Esto no es justo! ¡Necesito más barcos!'),
    (22.4, 24.0, 'ARGENTINA', '¿Últimas palabras?'),
    (24.6, 26.6, 'INGLATERRA', '…Las Malvinas son…'),
    (27.0, 28.6, 'ARGENTINA', 'Argentinas.'),
]
ARG_C = cells_of('ARGENTINA')
UK_C = cells_of('INGLATERRA')
_ukc = center_of('INGLATERRA')
UK_HIT = sorted(ARG_C, key=lambda i: math.hypot(SEEDS[i][0] - _ukc[0], SEEDS[i][1] - _ukc[1]))[:3]
UK_ORDER = conquest_order(ARG_C, UK_C)
TL1 = Timeline()
TL1.take(8.6, 0.5, UK_HIT, 'INGLATERRA')
TL1.take(12.2, 0.25, UK_HIT, 'ARGENTINA')
end = TL1.take(13.2, 0.42, UK_ORDER[:-1], 'ARGENTINA')
TL1.take(28.8, 0.1, UK_ORDER[-1:], 'ARGENTINA')
LAST_UK = UK_ORDER[-1]


def a_draw(cr, t):
    ac, uc = center_of('ARGENTINA'), center_of('INGLATERRA')
    mid = ((ac[0] + uc[0]) / 2, (ac[1] + uc[1]) / 2)
    cam = cam_kf(t, [(0, (mid[0], mid[1], 0.85)), (5.0, (mid[0], mid[1], 0.9)), (20.0, (mid[0] - 80, mid[1] + 40, 1.0)),
                     (22.0, SEEDS[LAST_UK] + (1.7,)), (29.0, SEEDS[LAST_UK] + (1.9,)), (34.0, (mid[0], mid[1], 0.95))],
                 shake_amt=(8 if 27.0 < t < 29.2 else 0))
    draw_world(cr, cam, owner=TL1.owner(t), flash=TL1.flash(t))
    TL1.popups(cr, cam, t)
    # Argentina
    ae, al = 'half', (-1.0, 0.6)
    if 3.2 <= t < 4.8:
        ae = 'angry'
    if 8.2 <= t < 12.2:
        ae = 'wide'
    if 12.2 <= t < 22.4:
        ae = 'angry'
    if 22.4 <= t < 27.0:
        ae = 'smug'
    if t >= 27.0:
        ae = 'angry' if t < 29.4 else 'happy'
    ball_at(cr, cam, 'ARGENTINA', TL1.center(t, 'ARGENTINA') if t < 22 else ac, 80, ae, al, -0.3,
            dy=bob(t, A_LINES, 'ARGENTINA'))
    # Inglaterra
    upos = TL1.center(t, 'INGLATERRA')
    if t >= 20.0 and t < 28.8:
        upos = SEEDS[LAST_UK]
    if upos and t < 29.2:
        ue, ul = 'smug', (1.0, -0.6)
        if 12.2 <= t < 20:
            ue = 'wide'
        if 16.4 <= t < 19.4:
            ue = 'angry'
        if 22.4 <= t < 24.6:
            ue = 'wide'
        if 24.6 <= t:
            ue = 'half'
        shrink = 1 - 0.4 * seg(t, 20.0, 22.0)
        ball_at(cr, cam, 'INGLATERRA', upos, 60 * shrink, ue, ul, 0.3, dy=bob(t, A_LINES, 'INGLATERRA'),
                alpha=1 - seg(t, 28.8, 29.2))
    referee(cr, t, A_LINES)
    winner_banner(cr, t, 29.4, 'ARGENTINA')
    subtitle(cr, t, A_LINES)
    vignette(cr, 0.3)
    fade(cr, 1 - seg(t, 0, 0.4))
    fade(cr, seg(t, 33.2, 34.0))


def a_sound(au, t0):
    au.blip(t0 + 1.0, 900, 0.1)
    au.hit(t0 + 3.2, 0.3, 49)
    au.bell(t0 + 5.6, 1046, 0.2, 1.4)
    prog = [(57, 60, 64), (53, 57, 60), (55, 59, 62), (52, 56, 59)]
    mel, bass = [], []
    for bar in range(12):
        ch = prog[bar % 4]
        for i in range(8):
            mel.append((bar * 4 + i * 0.5, ch[(i * 2) % 3] + 12, 0.35))
        bass.append((bar * 4, ch[0] - 24, 1.8))
        bass.append((bar * 4 + 2, ch[0] - 24, 1.8))
    au.seq(t0 + 7.2, 140, mel, 'pluck', 0.07, until=t0 + 21.8)
    au.seq(t0 + 7.2, 140, bass, 'bass', 0.12, until=t0 + 21.8)
    au.drums(t0 + 7.2, 140, 9, 'x.h.o.h.', 0.12, until=t0 + 21.8)
    for (te, i, who) in TL1.events:
        au.pop(t0 + te, 0.14, 500 if who == 'ARGENTINA' else 350)
    au.tension(t0 + 22.0, 6.6, 180, 0.1)
    au.hit(t0 + 28.8, 0.5, 41)
    au.bell(t0 + 29.4, 1568, 0.15, 1.6)
    for i, n in enumerate((72, 76, 79, 84)):
        au.note(t0 + 29.4 + i * 0.12, n, 0.7, 'pluck', 0.14)


SCENES.append(Scene('round1', 34.0, a_draw, a_sound, A_LINES))

# ====================================================================== ROUND 2 · cartel
SCENES.append(Scene('card2', 4.0, lambda cr, t: (round_card(cr, t, 'ROUND 2!!', 'URUGUAY', 'GUATEMALA'),
                                                  fade(cr, 1 - seg(t, 0, 0.4)), fade(cr, seg(t, 3.6, 4.0))),
                    lambda au, t0: (au.hit(t0 + 0.2, 0.4, 44), au.pop(t0 + 1.0, 0.3, 500), au.pop(t0 + 1.6, 0.3, 400),
                                    au.bell(t0 + 2.2, 1318, 0.15, 1.2))))

# ====================================================================== ROUND 2 · Uruguay vs Guatemala
U_LINES = [
    (0.8, 2.6, 'URUGUAY', '¡Vamos, vamos, vamos!'),
    (5.6, 7.4, 'GUATEMALA', '¡Pará, pará!'),
    (8.6, 10.2, 'URUGUAY', '¿Últimas palabras?'),
    (10.8, 11.8, 'GUATEMALA', '¿Qué?'),
    (12.4, 14.4, 'URUGUAY', 'Dije: ¿últimas palabras?'),
    (15.4, 16.8, 'GUATEMALA', 'So…'),
    (21.8, 24.6, 'GUATEMALA', 'Te estiraste demasiado. Quedaste finito.'),
    (25.2, 26.4, 'URUGUAY', '…ups.'),
]
URU_C = cells_of('URUGUAY')
GUA_C = cells_of('GUATEMALA')
G_ORDER = conquest_order(URU_C, GUA_C)
G_KEEP = G_ORDER[-2:]
TL2 = Timeline()
TL2.take(1.0, 0.5, G_ORDER[:-2], 'URUGUAY')
URU_ALL = URU_C + G_ORDER[:-2]
COUNTER = conquest_order(G_KEEP, URU_ALL)
TL2.take(17.0, 0.24, COUNTER[:-1], 'GUATEMALA')
TL2.take(26.6, 0.1, COUNTER[-1:], 'GUATEMALA')
LAST_URU = COUNTER[-1]


def u_draw(cr, t):
    uc, gc = center_of('URUGUAY'), center_of('GUATEMALA')
    mid = ((uc[0] + gc[0]) / 2, (uc[1] + gc[1]) / 2)
    cam = cam_kf(t, [(0, (mid[0], mid[1], 1.7)), (8.0, (mid[0], mid[1], 1.8)), (15.0, (mid[0], mid[1], 2.0)),
                     (17.0, (mid[0], mid[1], 1.75)), (21.0, (mid[0], mid[1], 1.8)), (31.5, (mid[0], mid[1], 1.9))],
                 shake_amt=(10 if 15.4 < t < 17.0 else (5 if 17.0 < t < 21.0 else 0)))
    draw_world(cr, cam, owner=TL2.owner(t), flash=TL2.flash(t))
    TL2.popups(cr, cam, t)
    # Uruguay
    upos = TL2.center(t, 'URUGUAY')
    if t >= 22.0:
        upos = SEEDS[LAST_URU]
    if upos and t < 27.0:
        ue = 'happy' if t < 5.0 else 'smug'
        if 10.8 <= t < 12.4:
            ue = 'half'
        if 15.4 <= t:
            ue = 'wide'
        if 25.2 <= t:
            ue = 'half'
        shrink = 1 - 0.4 * seg(t, 17.0, 21.0)
        ball_at(cr, cam, 'URUGUAY', upos, 40 * shrink, ue, (1.0, 0.3), 0.3, dy=bob(t, U_LINES, 'URUGUAY'),
                alpha=1 - seg(t, 26.6, 27.0))
    # Guatemala
    gpos = TL2.center(t, 'GUATEMALA')
    ge = 'wide' if t < 8.6 else 'half'
    if 15.4 <= t:
        ge = 'angry' if t < 26.6 else 'happy'
    grow = 1 + 0.3 * seg(t, 17.0, 21.0)
    ball_at(cr, cam, 'GUATEMALA', gpos, 30 * grow, ge, (-1.0, -0.3), -0.3, dy=bob(t, U_LINES, 'GUATEMALA'))
    referee(cr, t, U_LINES)
    winner_banner(cr, t, 27.2, 'GUATEMALA')
    subtitle(cr, t, U_LINES)
    vignette(cr, 0.3)
    fade(cr, 1 - seg(t, 0, 0.4))
    fade(cr, seg(t, 30.6, 31.5))


def u_sound(au, t0):
    mel = []
    prog = [(60, 64, 67), (62, 65, 69), (64, 67, 71), (65, 69, 72)]
    for bar in range(3):
        ch = prog[bar % 4]
        for i in range(8):
            mel.append((bar * 4 + i * 0.5, ch[i % 3] + 12, 0.35))
    au.seq(t0 + 0.6, 150, mel, 'pluck', 0.08, until=t0 + 5.4)
    au.drums(t0 + 0.6, 150, 3, 'x.h.o.h.', 0.12, until=t0 + 5.4)
    for (te, i, who) in TL2.events:
        au.pop(t0 + te, 0.14, 500 if who == 'URUGUAY' else 350)
    au.blip(t0 + 10.8, 700, 0.12)
    au.tension(t0 + 12.4, 3.0, 180, 0.1)
    au.hit(t0 + 15.4, 0.55, 37)
    au.rumble(t0 + 15.4, 1.6, 0.3, 0.1)
    au.drums(t0 + 17.0, 160, 3, 'xxo.xxo.', 0.16, until=t0 + 21.6)
    au.boing(t0 + 25.3, 0.12, 300, 180)
    au.bell(t0 + 27.2, 1568, 0.15, 1.6)
    for i, n in enumerate((72, 76, 79, 84)):
        au.note(t0 + 27.2 + i * 0.12, n, 0.7, 'pluck', 0.14)


SCENES.append(Scene('round2', 31.5, u_draw, u_sound, U_LINES))


def main():
    args = sys.argv[1:]
    if args and args[0] == 'preview':
        for p in preview(SCENES, [float(v) for v in args[1].split(',')], args[2]):
            print(p)
        return
    if args and args[0] == 'render':
        out = args[1] if len(args) > 1 else os.path.join(ROOT, '..', 'video', 'NUEVO_MUNDO_parte3.mp4')
        total, _ = render_episode(SCENES, out)
        print(f'listo: {out} ({total:.1f}s)')
        return
    acc = 0
    for sc in SCENES:
        print(f'{sc.name:12s} {acc:6.1f} -> {acc + sc.dur:6.1f}')
        acc += sc.dur


if __name__ == '__main__':
    main()
