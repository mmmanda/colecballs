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



# ====================================================================== EPÍLOGO (antes Parte 6)
import ep1
from engine import Cam


CRED_B = os.environ.get('CRED_B') == '1'   # créditos de la versión en español (B)


def credits_draw(cr, t):
    cr.set_source_rgb(0.02, 0.02, 0.04)
    cr.paint()
    rows = [('COUNTRYBALLS MANDÍSTICO', 64, hexc('00f0c0')), ('«El Nuevo Mundo»', 56, WHITE), ('', 20, WHITE),
            ('Video original: 2022', 42, WHITE), ('Reimaginación y reanimación: Claude', 42, WHITE),
            ('Personajes e idea original: Friveq', 42, WHITE)]
    if CRED_B:
        rows.append(('Voces Loquendo: La Voz de Zueira', 42, WHITE))
        rows.append(('', 10, WHITE))
        rows.append(('Versión alternativa (cada país en su idioma):', 38, hexc('8fd8ff')))
        rows.append(('youtu.be/F0MYDy2QAs8', 46, hexc('8fd8ff')))
    y = H * (0.12 if CRED_B else 0.18)
    for k, (s, sz, col) in enumerate(rows):
        text(cr, s, W / 2, y, sz, col, outline=INK, alpha=seg(t, 0.3 + k * 0.3, 0.8 + k * 0.3))
        y += sz * 1.7
    k = ease_out_back(seg(t, 2.4, 2.9))
    cr.save()
    cr.translate(W / 2, H * (0.8 if CRED_B else 0.78))
    cr.scale(k, k)
    text(cr, 'Gracias por ver', 0, 0, 90, hexc('ffd23a'), outline=INK)
    cr.restore()
    for k2, n in enumerate(['MM MANDA', 'ARGENTINA', 'MÉXICO', 'GUATEMALA', 'ALEMANIA', 'CANADÁ', 'TIERRA']):
        kk = ease_out_back(seg(t, 3.2 + k2 * 0.15, 3.6 + k2 * 0.15))
        x = W / 2 + (k2 - 3) * 170
        if n == 'TIERRA':
            tierra(cr, x, H * 0.92, 50 * kk, 'happy')
        else:
            cball(cr, x, H * 0.92, 50 * kk, FLAGS[n], 'happy', shadow=False)
    fade(cr, 1 - seg(t, 0, 0.5))
    fade(cr, seg(t, 8.3, 9.0))


def credits_sound(au, t0):
    prog = [(60, 64, 67), (57, 60, 64), (53, 57, 60), (55, 59, 62)]
    mel = []
    for bar in range(4):
        ch = prog[bar]
        for i in range(4):
            mel.append((bar * 4 + i, ch[i % 3] + 12, 0.9))
    au.seq(t0 + 0.3, 110, mel, 'pluck', 0.1, until=t0 + 8.6)
    au.bell(t0 + 2.4, 1318, 0.12, 1.4)


SCENES.append(Scene('creditos', 9.0, credits_draw, credits_sound))


def tease_draw(cr, t):
    cr.set_source_rgb(0.0, 0.0, 0.0)
    cr.paint()
    text(cr, 'Pero esto aún no termina,', W / 2, H * 0.44, 70, WHITE, alpha=seg(t, 0.4, 1.0) * (1 - seg(t, 5.2, 5.8)))
    text(cr, 'sino que…', W / 2, H * 0.56, 70, WHITE, alpha=seg(t, 2.0, 2.6) * (1 - seg(t, 5.2, 5.8)))


SCENES.append(Scene('tease', 6.0, tease_draw, lambda au, t0: (au.note(t0 + 0.4, 45, 5.0, 'pad', 0.08),
                                                          au.bell(t0 + 2.0, 659, 0.1, 2.0))))

S_LINES = [
    (2.4, 4.4, 'ARGENTINA', 'Uf… todo fue un sueño.'),
    (7.4, 9.2, 'MM MANDA', '¿Qué? ¡Soy un nuevo país!'),
    (9.4, 11.4, 'MM MANDA', 'Seré… ¡la República de MM Manda!'),
    (11.6, 13.0, 'MM MANDA', '¡Iré por una bandera!'),
    (16.0, 18.6, 'ARGENTINA', 'No, no. De vuelta no.'),
]
MX0, MY0 = ep1.MX, ep1.MY
RM = ep1.R_M


def dream_draw(cr, t):
    cam = cam_kf(t, [(0, (MX0 - 60, MY0, 1.1)), (5.0, (MX0 - 60, MY0 - 30, 1.5)), (15.0, (MX0 - 60, MY0 - 30, 1.6)),
                     (30.0, (MX0 - 60, MY0 - 30, 1.75))], shake_amt=(5 if 19.0 < t < 19.4 else 0))
    born = 5.6 <= t < 19.4
    glow = seg(t, 4.8, 5.6) * (1 - seg(t, 5.6, 6.2))
    flash = {ep1.START: seg(t, 18.8, 19.3)} if 18.8 <= t < 19.4 else None
    ep1.draw_map(cr, cam, set([ep1.START]) if born else set(), flash=flash, glow=(ep1.START, glow), t=t)
    sx, sy = cam.to_screen(MX0, MY0 - RM)
    r = RM * cam.z
    # Argentina: dormida a la izquierda, después se asoma
    ax0, ay = sx - r * 3.4, sy + r * 0.2
    peek = ease(seg(t, 13.6, 15.6)) * (1 - ease(seg(t, 19.8, 21.0)))
    ax = ax0 + peek * r * 1.6
    ae = 'closed' if t < 2.0 else 'half'
    al = (0.6, 0.0)
    if 15.6 <= t < 19.0:
        al = (0.0, 0.4)            # mira a cámara
    if 19.0 <= t:
        ae = 'smug'
    ab = bob(t, S_LINES, 'ARGENTINA')
    cball(cr, ax, ay + ab, r * 1.3, ep1.flag_arg, ae, al, 0.3 if peek < 0.5 else 0.0)
    if t < 2.2:
        ep1.zzz(cr, ax + r, ay - r * 1.3, t)
    # MM Manda: se repite el EP 1
    pk = ease_out_back(seg(t, 6.0, 6.5))
    if pk > 0:
        dy = 0.0
        flag = ep1.flag_plain
        if 13.0 <= t < 13.35:
            dy = -lerp(0, 1400, ease(seg(t, 13.0, 13.35)))
        elif 13.35 <= t < 22.0:
            dy = -1400
        elif 22.0 <= t < 22.3:
            dy = -lerp(1400, 0, ease(seg(t, 22.0, 22.3)))
            flag = M.flag_mmm2
        elif t >= 22.3:
            flag = M.flag_mmm2
        me = 'normal'
        if 7.4 <= t < 9.2:
            me = 'wide'
        elif 9.2 <= t < 11.6:
            me = 'happy'
        elif 11.6 <= t < 13.0:
            me = 'angry'
        elif 22.3 <= t < 23.0:
            me = 'sparkle'
        elif t >= 23.0:
            me = 'wide'
        look = (0.0, 0.6) if t >= 23.0 else (0.0, 0.0)
        if dy > -1350:
            cball(cr, sx, sy + dy + bob(t, S_LINES, 'MM MANDA'), r * pk, flag, me, look)
    if t >= 23.2:
        a = seg(t, 23.2, 23.5)
        text(cr, '¿?', sx + r * 1.2, sy - r * 1.4, 120, hexc('ffd23a'), outline=INK, alpha=a)
    # FIN
    if t >= 26.0:
        cr.set_source_rgba(0, 0, 0, 0.7 * seg(t, 26.0, 26.6))
        cr.paint()
        k = ease_out_back(seg(t, 26.4, 27.0))
        cr.save()
        cr.translate(W / 2, H * 0.45)
        cr.scale(k, k)
        text(cr, 'FIN', 0, 0, 200, WHITE, outline=INK)
        cr.restore()
        text(cr, 'de la saga «El Nuevo Mundo»', W / 2, H * 0.62, 54, WHITE, outline=INK,
             alpha=seg(t, 27.0, 27.4) * (1 - seg(t, 29.6, 30.0)))
    # post-crédito
    if t >= 30.0:
        cr.set_source_rgb(0, 0, 0)
        cr.paint()
        a = seg(t, 30.4, 31.0) * (1 - seg(t, 36.0, 36.6))
        text(cr, 'Se vienen nuevos y renovados episodios de', W / 2, H * 0.42, 60, WHITE, alpha=a)
        k = ease_out_back(seg(t, 31.6, 32.2))
        cr.save()
        cr.translate(W / 2, H * 0.56)
        cr.scale(k, k)
        text(cr, 'Countryballs Mandístico 2...', 0, 0, 90, hexc('00f0c0'), outline=INK, alpha=a)
        cr.restore()
        cball(cr, W / 2, H * 0.78, 70 * k, M.flag_mmm2, 'sparkle', alpha=a)
    subtitle(cr, t, S_LINES)
    vignette(cr, 0.35)
    fade(cr, 1 - seg(t, 0, 0.6))
    fade(cr, seg(t, 36.4, 37.0))


def dream_sound(au, t0):
    au.note(t0, 50, 2.4, 'pad', 0.06)
    au.boing(t0 + 2.2, 0.1, 200, 300)
    au.sparkle(t0 + 4.8, 1.0, 0.07, 3)
    au.bell(t0 + 5.6, 988, 0.15, 1.0)
    au.pop(t0 + 6.0, 0.35, 600)
    au.blip(t0 + 7.4, 1200, 0.15)
    au.boing(t0 + 13.0, 0.2, 300, 900)
    au.tension(t0 + 13.6, 5.0, 150, 0.08)
    au.hit(t0 + 19.2, 0.5, 40)
    au.pop(t0 + 19.3, 0.3, 300)
    au.boing(t0 + 22.0, 0.2, 900, 300)
    au.bell(t0 + 22.3, 1318, 0.12, 0.8)
    au.blip(t0 + 23.2, 500, 0.2)
    au.hit(t0 + 26.4, 0.6, 36)
    for i, n in enumerate((60, 64, 67, 72)):
        au.note(t0 + 26.6 + i * 0.15, n, 1.2, 'pluck', 0.12)
    au.boing(t0 + 31.6, 0.2, 200, 700)
    au.bell(t0 + 31.8, 1568, 0.15, 1.6)


SCENES.append(Scene('sueno', 37.0, dream_draw, dream_sound, S_LINES))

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
