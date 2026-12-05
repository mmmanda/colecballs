"""Countryballs Mandístico · «El Nuevo Mundo» · PARTE 5: La Final. Empieza y termina en negro.

Uso: python3 nm5.py | render [salida.mp4] | preview T1,T2,... prefijo
"""
import math, os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mundo as M
from mundo import W, H, cball, FLAGS, tierra, top_hat, subtitle, draw_world, center_of, SEEDS
from nm1 import vignette, bob, poof
from batalla import conquest_order, Timeline, round_card, winner_banner
from cab import hexc, text, setc, rrect, INK, WHITE
from engine import Scene, cam_kf, render_episode, preview, fade
from minipiloto import seg, ease, ease_out_back, lerp
from nm4 import FINAL_OWNER, card, fanfare, battle_music

ROOT = os.path.dirname(os.path.abspath(__file__))
SCENES = [card('FINAL!!', 'MM MANDA', 'MÉXICO')]

L = [
    (0.8, 3.4, 'MÉXICO', '¡Equipo, todos conmigo!'),
    (6.4, 8.6, 'MÉXICO', 'Rendite, chiquito.'),
    (9.2, 12.4, 'MM MANDA', 'Nunca. Bueno… vos tampoco, ¿no?'),
    (13.0, 15.0, 'MÉXICO', '¡Nunca me rendiré!'),
    (15.6, 18.6, 'MM MANDA', 'Jaja. Tengo una idea. Mirá…'),
    (20.2, 21.8, 'MM MANDA', '¡Abracadabra!'),
    (25.4, 27.0, 'MÉXICO', '¡¿Eh?!'),
    (30.4, 34.4, 'TIERRA', '…Técnicamente es trampa. Pero sin galera no hay reglas.'),
    (35.0, 37.0, 'TIERRA', '¡Gana MM Manda!'),
]
MAIN = {'RUSIA', 'CANADÁ', 'EE. UU.', 'CHINA', 'BRASIL', 'AUSTRALIA', 'ARGENTINA', 'MÉXICO', 'COLOMBIA', 'ALEMANIA',
        'INGLATERRA', 'URUGUAY', 'MM MANDA', 'ANDORRA'}
MX = [i for i, n in FINAL_OWNER.items() if n == 'MÉXICO']
MMC = [i for i, n in FINAL_OWNER.items() if n == 'MM MANDA']
CAND = [i for i, n in FINAL_OWNER.items() if n not in MAIN and n != 'OCEANO' and i in M.VALID] if hasattr(M, 'VALID') else []
TEAM = conquest_order(MX, CAND)[:150]
TL = Timeline(FINAL_OWNER)
TL.take(1.0, 4.4 / len(TEAM), TEAM, 'MÉXICO')
ALL_MX = MX + TEAM
FLOOD = conquest_order(MMC, ALL_MX)
TL.take(22.2, 3.0 / len(FLOOD), FLOOD, 'MM MANDA')
MMX, MMY = center_of('MM MANDA', FINAL_OWNER)
MXC = (sum(SEEDS[i][0] for i in ALL_MX) / len(ALL_MX), sum(SEEDS[i][1] for i in ALL_MX) / len(ALL_MX))


def draw(cr, t):
    mid = ((MXC[0] + MMX) / 2, (MXC[1] + MMY) / 2)
    cam = cam_kf(t, [(0, (MMX - 200, MMY, 1.0)), (5.6, (mid[0], mid[1], 0.6)), (15.6, (MMX - 100, MMY, 1.1)),
                     (22.0, (MMX - 60, MMY, 1.4)), (22.6, (mid[0], mid[1], 0.6)), (28.0, (MMX - 100, MMY, 1.0)),
                     (37.5, (MMX - 100, MMY, 1.0)), (43.0, (0, 60, 0.42)), (45.0, (0, 60, 0.42))],
                 shake_amt=(10 if 22.2 < t < 25.2 else (4 if 13.0 < t < 15.0 else 0)))
    draw_world(cr, cam, owner=TL.owner(t), flash=TL.flash(t), t=t)
    # restos del ERROR hasta que vuelve la galera
    err = 1 - seg(t, 29.6, 30.0)
    if err > 0 and t < 37:
        rr = random.Random(int(t * 4))
        for _ in range(4):
            x = rr.choice([rr.uniform(120, 360), rr.uniform(W - 360, W - 120)])
            y = rr.uniform(260, H - 260)
            if rr.random() < 0.7:
                rrect(cr, x - 90, y - 26, 180, 52, 5)
                setc(cr, hexc('c01818') + (1.0,), err)
                cr.fill()
                text(cr, 'ERROR', x, y, 36, WHITE, alpha=err)
    # México
    if t < 26.4:
        mpos = TL.center(t, 'MÉXICO') or MXC
        if t >= 22.2:
            mpos = MXC
        me = 'smug' if t < 13 else 'angry'
        if 22.2 <= t:
            me = 'wide'
        grow = 1 + 0.5 * seg(t, 1.0, 5.4)
        mpos = (lerp(mpos[0], MMX - 260, seg(t, 6.0, 9.0) * (1 - seg(t, 21.0, 22.2))), mpos[1])
        ball_r = 70 * grow * cam.z
        x, y = cam.to_screen(*mpos)
        cball(cr, x, y - ball_r * 0.3 + bob(t, L, 'MÉXICO'), ball_r, FLAGS['MÉXICO'], me, (1.0, 0.2), 0.3)
    if 26.2 <= t < 27.2:
        x, y = cam.to_screen(*MXC)
        poof(cr, x, y, 160 * cam.z, seg(t, 26.2, 27.2))
    # MM Manda: retrocede contra el mar
    back = seg(t, 6.0, 9.0)
    px, py = cam.to_screen(MMX + 60 * back, MMY)
    r = 36 * cam.z * (1 + 0.6 * seg(t, 22.2, 25.2))
    ey = 'wide' if 6.4 <= t < 9.2 else 'half'
    if 15.6 <= t:
        ey = 'smug'
    if 22.2 <= t:
        ey = 'happy'
    if 28.0 <= t < 30.0:
        ey = 'half'
    lk = (-1.0, 0.0) if t < 28 else (1.0, -0.6)
    cball(cr, px, py - r * 0.3 + bob(t, L, 'MM MANDA'), r, FLAGS['MM MANDA'], ey, lk, -0.3)
    # la galera: sale de atrás (19), vuela a la Tierra (28.4-29.6)
    ex, ey2 = W - 260, 300
    if 18.8 <= t < 29.6:
        k = ease_out_back(seg(t, 18.8, 19.6))
        f = ease(seg(t, 28.4, 29.6))
        hx = lerp(px + r * 0.1, ex, f)
        hy = lerp(py - r * 1.25 - 20 * k, ey2 - 150, f)
        top_hat(cr, hx, hy, r * 0.9 * k * (1 - 0.3 * f) + 90 * f * 0.3, rot=-0.15 + 0.15 * f)
    # varita
    if 19.6 <= t < 23.0:
        tap = math.sin(seg(t, 21.6, 22.2) * math.pi) * 0.6
        a = -0.9 + tap
        x0, y0 = px - r * 0.8, py - r * 0.2
        x1, y1 = x0 + math.cos(math.pi + a) * r * 1.6, y0 + math.sin(math.pi + a) * r * 1.6
        cr.move_to(x0, y0)
        cr.line_to(x1, y1)
        cr.set_line_cap(1)
        cr.set_line_width(max(8, r * 0.14))
        cr.set_source_rgb(0.08, 0.08, 0.1)
        cr.stroke()
        cr.arc(x1, y1, max(5, r * 0.09), 0, math.tau)
        cr.set_source_rgb(1, 1, 1)
        cr.fill()
        if t >= 22.0:
            for kk in range(10):
                ang = kk / 10 * math.tau + t
                d = 40 + 260 * seg(t, 22.0, 23.0)
                text(cr, '✦', x1 + math.cos(ang) * d, y1 + math.sin(ang) * d, 48, hexc('00f0c0'), outline=INK,
                     alpha=1 - seg(t, 22.4, 23.0))
    # la Tierra vuelve con su galera
    if t >= 27.6:
        k = ease_out_back(seg(t, 27.6, 28.4))
        tx = lerp(W + 200, ex, k)
        b = bob(t, L, 'TIERRA')
        te = 'wide' if t < 29.6 else ('half' if t < 34.4 else 'happy')
        tierra(cr, tx, ey2 + b, 120, te, (-1.0, 0.3), hat=t >= 29.6, alpha=1 - seg(t, 37.6, 38.4))
    winner_banner(cr, t, 35.0, 'MM MANDA')
    subtitle(cr, t, L)
    vignette(cr, 0.3)
    fade(cr, 1 - seg(t, 0, 0.4))
    fade(cr, seg(t, 44.2, 45.0))


def sound(au, t0):
    for k in range(0, len(TEAM), 6):
        au.pop(t0 + 1.0 + k * 4.4 / len(TEAM), 0.08, 330 + k * 2)
    battle_music(au, t0 + 5.8, t0 + 15.0, [(57, 60, 64), (53, 57, 60), (52, 56, 59), (57, 60, 64)], 150, 6)
    au.hit(t0 + 13.0, 0.5, 40)
    au.tension(t0 + 15.6, 4.4, 200, 0.1)
    au.boing(t0 + 18.9, 0.12, 300, 600)
    au.bell(t0 + 20.4, 1760, 0.15, 1.0)
    au.bell(t0 + 22.0, 2093, 0.2, 2.0)
    for k in range(24):
        au.note(t0 + 22.2 + k * 0.12, 72 + (k * 5) % 24, 0.25, 'pluck', 0.08)
    au.rumble(t0 + 22.2, 3.0, 0.3, 0.1)
    au.pop(t0 + 26.2, 0.4, 220)
    au.boing(t0 + 28.6, 0.12, 500, 300)
    au.hit(t0 + 30.0, 0.3, 50)
    fanfare(au, t0 + 35.0)
    battle_music(au, t0 + 35.6, t0 + 44.0, [(60, 64, 67), (65, 69, 72), (67, 71, 74), (60, 64, 67)], 130, 5)


SCENES.append(Scene('final', 45.0, draw, sound, L))


def main():
    args = sys.argv[1:]
    if args and args[0] == 'preview':
        for p in preview(SCENES, [float(v) for v in args[1].split(',')], args[2]):
            print(p)
        return
    if args and args[0] == 'render':
        out = args[1] if len(args) > 1 else os.path.join(ROOT, '..', 'video', 'NUEVO_MUNDO_parte5.mp4')
        total, _ = render_episode(SCENES, out)
        print(f'listo: {out} ({total:.1f}s)')
        return
    print(len(TEAM), len(FLOOD), SCENES[0].name)


if __name__ == '__main__':
    main()
