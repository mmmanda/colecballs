"""Countryballs Mandístico · EP 2: «Bolivia con mar» (Short vertical 1080x1920).

Uso: python3 ep2.py | render [salida.mp4] | preview T1,T2,... prefijo
"""
import math, os, sys, random
import cairo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ep1
from ep1 import (W, H, P, OCEAN, MMM_C, CHILE, BOLIVIA, COUNTRIES, CHILE_P, BOLIVIA_P, ARG_W, SEEDS, CELLS, EDGES,
                 inside, cell_path, land_path, cball, flag_mmm, subtitle, vignette, sparkles, qmark, owned_until, ORDER)
from cab import hexc, setc, circle, rrect, fill_stroke, poly, text, star, INK, WHITE, darken
from engine import Scene, Cam, cam_kf, render_episode, preview, fade
from minipiloto import clamp, seg, ease, ease_out, ease_out_back, lerp, keyframes, pulse

ROOT = os.path.dirname(os.path.abspath(__file__))
SCENES = []
OWNED = owned_until(len(ORDER))

# celdas de Chile (de norte a sur) y la franja con mar para Bolivia
CHILE_W = [P(*p) for p in CHILE_P]
CH_CELLS = sorted([i for i in range(len(SEEDS)) if CELLS[i] and inside(SEEDS[i], CHILE_W)], key=lambda i: SEEDS[i][1])
_y0, _y1 = P(-70, -20.6)[1], P(-70, -23.4)[1]
STRIP = [i for i in CH_CELLS if _y0 <= SEEDS[i][1] <= _y1]


# ---------------------------------------------------------------- banderas
def flag_chile(cr, x, y, r):
    cr.rectangle(x - r, y - r, 2 * r, 2 * r)
    setc(cr, WHITE)
    cr.fill()
    cr.rectangle(x - r, y, 2 * r, r)
    setc(cr, hexc('d52b1e'))
    cr.fill()
    cr.rectangle(x - r, y - r, r * 0.95, r)
    setc(cr, hexc('0039a6'))
    cr.fill()
    star(cr, x - r * 0.52, y - r * 0.5, r * 0.26, 0.0, color=WHITE)


def flag_bolivia(cr, x, y, r):
    for k, c in enumerate(('d52b1e', 'f9e300', '007934')):
        cr.rectangle(x - r, y - r + k * 2 * r / 3, 2 * r, 2 * r / 3 + 1)
        setc(cr, hexc(c))
        cr.fill()
    circle(cr, x - r * 0.05, y, r * 0.16)
    fill_stroke(cr, hexc('9a7b3a'), r * 0.03)


ep1.FEMALE.add(flag_chile)
ep1.SPEAKER_FLAGS.update({'CHILE': flag_chile, 'BOLIVIA': flag_bolivia})


# ---------------------------------------------------------------- mapa
def draw_map2(cr, cam, taken, strip=0.0, flash=None):
    """taken: celdas chilenas que ya son de MM Manda. strip: 0..1, la franja pasa a Bolivia."""
    setc(cr, OCEAN)
    cr.paint()
    cr.save()
    cam.apply(cr)
    lw = 2.2 / cam.z
    for pg, col in COUNTRIES:
        land_path(cr, [P(*p) for p in pg])
        setc(cr, col)
        cr.fill()
    cr.save()
    land_path(cr, ARG_W)
    cr.clip()
    for i in OWNED:
        cell_path(cr, i)
        setc(cr, MMM_C)
        cr.fill()
    cr.restore()
    cr.save()
    land_path(cr, CHILE_W)
    cr.clip()
    if taken:
        front = max(SEEDS[i][1] for i in taken) + 60 if len(taken) < len(CH_CELLS) else 5e4
        cr.rectangle(-5e4, -5e4, 1e5, 5e4 + front)
        setc(cr, MMM_C)
        cr.fill()
    if strip > 0:
        cr.rectangle(-5e4, _y0 - 40, 1e5, _y1 - _y0 + 80)
        setc(cr, BOLIVIA)
        cr.fill_preserve()
        cr.set_source_rgba(1, 1, 1, 0.6 * (1 - strip))
        cr.fill()
    if flash:
        for i, a in flash.items():
            cell_path(cr, i)
            cr.set_line_width(lw * 3)
            cr.set_source_rgba(0.85, 0.15, 0.2, a)
            cr.stroke()
    cr.restore()
    cr.set_line_width(lw)
    cr.set_source_rgba(1, 1, 1, 0.55)
    for (a, b) in EDGES:
        cr.move_to(*a)
        cr.line_to(*b)
    cr.stroke()
    for pg, col in COUNTRIES:
        land_path(cr, [P(*p) for p in pg])
        cr.set_line_width(lw * 1.6)
        cr.set_source_rgba(1, 1, 1, 0.85)
        cr.stroke()
    cr.restore()


# posiciones (mundo)
MM_W = P(-67.4, -24.6)
CH_W = P(-70.0, -24.4)
BO_W = P(-65.0, -17.6)
R_MM, R_CH, R_BO = 60.0, 60.0, 75.0
CAM0 = (P(-68.6, -23.0)[0], P(-68.6, -23.0)[1], 1.55)


def ball_at(cr, cam, wp, r, flag, eyes, look=(0, 0), face=0.0, dy=0.0, sc=1.0, rot=0.0, alpha=1.0):
    sx, sy = cam.to_screen(wp[0], wp[1] - r)
    cball(cr, sx, sy + dy, r * cam.z * sc, flag, eyes, look, face, alpha=alpha, rot=rot)
    return sx, sy + dy, r * cam.z * sc


def bob(t, lines, who):
    for (t0, t1, sp, _) in lines:
        if sp == who and t0 <= t < t1:
            return -abs(math.sin((t - t0) * 9)) * 10
    return 0.0


# ====================================================================== 0. TÍTULO
def s0_draw(cr, t):
    cam = Cam(CAM0[0], CAM0[1] + 300, 0.55 + 0.04 * t, 0.45)
    draw_map2(cr, cam, set())
    cr.set_source_rgba(0.02, 0.03, 0.08, 0.72)
    cr.paint()
    a = seg(t, 0.2, 0.6) * (1 - seg(t, 2.4, 2.8))
    k = ease_out_back(seg(t, 0.2, 0.7))
    cr.save()
    cr.translate(W / 2, H * 0.4)
    cr.scale(k, k)
    cr.translate(-W / 2, -H * 0.4)
    text(cr, 'COUNTRYBALLS', W / 2, H * 0.36, 120, WHITE, outline=INK, alpha=a)
    text(cr, 'MANDÍSTICO', W / 2, H * 0.36 + 150, 140, MMM_C, outline=INK, alpha=a)
    cr.restore()
    a2 = seg(t, 0.8, 1.2) * (1 - seg(t, 2.4, 2.8))
    text(cr, 'EP 2 · Bolivia con mar', W / 2, H * 0.36 + 270, 56, WHITE, outline=INK, alpha=a2)
    pk = ease_out_back(seg(t, 1.0, 1.5))
    cball(cr, W / 2 - 200, H * 0.65, 110 * pk, flag_mmm, 'happy', alpha=a2)
    cball(cr, W / 2, H * 0.65, 110 * pk, flag_chile, 'normal', (0, 0), alpha=a2)
    cball(cr, W / 2 + 200, H * 0.65, 110 * pk, flag_bolivia, 'happy', alpha=a2)
    fade(cr, seg(t, 2.5, 2.8))


SCENES.append(Scene('titulo', 2.8, s0_draw, ep1.s0_sound))

# ====================================================================== 1. CHILE
C_LINES = [
    (0.8, 1.8, 'MM MANDA', '¡Chile!'),
    (2.2, 3.6, 'CHILE', '¿Quién eres?'),
    (4.0, 6.4, 'MM MANDA', '¡La República de MM Manda!'),
    (6.8, 7.6, 'CHILE', 'Ah…'),
    (8.4, 9.4, 'MM MANDA', 'Chile…'),
    (9.8, 10.6, 'CHILE', '¿Qué?'),
    (11.4, 12.6, 'MM MANDA', 'So…'),
]


def c_draw(cr, t):
    cam = cam_kf(t, [(0, CAM0), (8.2, (CAM0[0], CAM0[1], 1.65)), (11.2, ((MM_W[0] + CH_W[0]) / 2, CAM0[1], 2.4)),
                     (13.4, ((MM_W[0] + CH_W[0]) / 2, CAM0[1], 2.6))], anchor_y=0.42,
                 shake_amt=(8 if 11.4 < t < 12.6 else 0))
    draw_map2(cr, cam, set())
    # MM Manda
    me, ml = 'angry', (-1.0, 0.0)
    if 4.0 <= t < 6.8:
        me = 'happy'
    if 6.8 <= t < 8.4:
        me = 'normal'
    if 8.4 <= t < 11.4:
        me = 'half'
    if t >= 11.4:
        me = 'smug'
    sc = 1 + 0.12 * seg(t, 4.0, 4.3) * (1 - seg(t, 6.1, 6.4))
    mx, my, mr = ball_at(cr, cam, MM_W, R_MM, flag_mmm, me, ml, -0.4, bob(t, C_LINES, 'MM MANDA'), sc)
    # Chile
    ce, cl = 'normal', (1.0, 0.0)
    if 2.2 <= t < 3.6:
        ce = 'normal'
    if 4.0 <= t < 6.8:
        ce = 'wide'
    if 6.8 <= t < 8.4:
        ce = 'half'
    if 9.8 <= t < 11.4:
        ce = 'normal'
    if t >= 11.4:
        ce = 'wide'
    shiver = math.sin(t * 40) * 3 if t >= 11.4 else 0
    cx, cy, crr = ball_at(cr, cam, CH_W, R_CH, flag_chile, ce, cl, 0.4, bob(t, C_LINES, 'CHILE'))
    if shiver:
        cball(cr, cx + shiver, cy, crr, flag_chile, ce, cl, 0.4)
    if t >= 11.4:   # sombra sobre la cara de MM Manda
        circle(cr, mx, my, mr)
        cr.set_source_rgba(0.05, 0.0, 0.1, 0.35 * seg(t, 11.4, 11.8))
        cr.fill()
        sparkles(cr, mx, my, mr, t, 11.6, 0.8, 6)
    qmark(cr, cx + crr * 0.9, cy - crr * 1.3, t, 2.2, 3.6)
    qmark(cr, cx + crr * 0.9, cy - crr * 1.3, t, 11.6, 13.0, '!', 110, hexc('ffd23a'))
    subtitle(cr, t, C_LINES)
    vignette(cr, 0.35)
    fade(cr, 1 - seg(t, 0, 0.4))


def c_sound(au, t0):
    au.hit(t0 + 0.8, 0.3, 52)
    au.blip(t0 + 2.3, 900, 0.15)
    au.sparkle(t0 + 4.1, 1.0, 0.06, 6)
    for i, n in enumerate((67, 72, 76)):
        au.note(t0 + 4.0 + i * 0.14, n, 0.5, 'pluck', 0.1)
    au.boing(t0 + 6.9, 0.1, 300, 200)
    au.note(t0 + 8.4, 48, 5.0, 'pad', 0.07)
    au.blip(t0 + 9.9, 1000, 0.12)
    au.tension(t0 + 11.0, 2.4, 180, 0.14)
    au.hit(t0 + 11.4, 0.45, 41)


SCENES.append(Scene('chile', 13.4, c_draw, c_sound, C_LINES))

# ====================================================================== 2. LA INVASIÓN
I_STEP = 0.11
I_T0 = 0.6


def i_draw(cr, t):
    n = int(clamp((t - I_T0) / I_STEP + 1, 0, len(CH_CELLS))) if t >= I_T0 else 0
    ccy = P(-70, -30)[1]
    cam = cam_kf(t, [(0, (CAM0[0], CAM0[1], 2.0)), (1.6, (P(-70.5, -30)[0], ccy, 0.5)),
                     (I_T0 + len(CH_CELLS) * I_STEP + 0.6, (P(-70.5, -36)[0], P(-70, -36)[1], 0.38))], anchor_y=0.45)
    flash = {}
    for k, i in enumerate(CH_CELLS):
        ta = I_T0 + k * I_STEP
        if ta - 0.3 <= t < ta:
            flash[i] = seg(t, ta - 0.3, ta - 0.1)
    draw_map2(cr, cam, set(CH_CELLS[:n]), flash=flash)
    # MM Manda avanza; Chile sale corriendo hacia el sur y se va del mapa
    k = seg(t, 0.4, I_T0 + len(CH_CELLS) * I_STEP)
    cw = (lerp(CH_W[0], P(-73, -50)[0], ease(k)), lerp(CH_W[1], P(-73, -58)[1], ease(k)))
    mw = (lerp(MM_W[0], P(-71, -32)[0], ease(k)), lerp(MM_W[1], P(-71, -32)[1], ease(k)))
    ball_at(cr, cam, cw, R_CH * 1.6, flag_chile, 'wide', (0.0, 1.0), 0.0, -abs(math.sin(t * 14)) * 12, rot=math.sin(t * 20) * 0.15)
    ball_at(cr, cam, mw, R_MM * 1.8, flag_mmm, 'smug', (0.0, 1.0), 0.0, -abs(math.sin(t * 8)) * 16)
    for k2, i in enumerate(CH_CELLS):
        ta = I_T0 + k2 * I_STEP
        if ta <= t < ta + 0.6:
            sx, sy = cam.to_screen(*SEEDS[i])
            kk = seg(t, ta, ta + 0.6)
            text(cr, '+1', sx, sy - kk * 70, 40, WHITE, outline=INK, alpha=1 - kk)
    rrect(cr, W / 2 - 300, 110, 600, 110, 30)
    fill_stroke(cr, hexc('0f1b2e'), 6)
    text(cr, f'TERRITORIO: +{n}', W / 2, 190, 64, MMM_C)
    vignette(cr, 0.3)


I_DUR = I_T0 + len(CH_CELLS) * I_STEP + 1.4


def i_sound(au, t0):
    prog = [(57, 60, 64), (53, 57, 60), (55, 59, 62), (52, 56, 59)]
    mel, bass = [], []
    bars = int(I_DUR / (4 * 60 / 140)) + 1
    for bar in range(bars):
        ch = prog[bar % 4]
        for i in range(8):
            mel.append((bar * 4 + i * 0.5, ch[(i * 2) % 3] + 12, 0.35))
        bass.append((bar * 4, ch[0] - 24, 1.8))
        bass.append((bar * 4 + 2, ch[0] - 24, 1.8))
    au.seq(t0 + 0.2, 140, mel, 'pluck', 0.09, until=t0 + I_DUR - 0.2)
    au.seq(t0 + 0.2, 140, bass, 'bass', 0.14, until=t0 + I_DUR - 0.2)
    au.drums(t0 + 0.2, 140, bars, 'x.h.o.h.', 0.14, until=t0 + I_DUR - 0.2)
    for k in range(len(CH_CELLS)):
        if k % 2 == 0:
            au.pop(t0 + I_T0 + k * I_STEP, 0.16, 500 + (k % 12) * 40)


SCENES.append(Scene('invasion', I_DUR, i_draw, i_sound))

# ====================================================================== 3. BOLIVIA CON MAR
B_LINES = [
    (2.6, 5.0, 'MM MANDA', 'Bolivia, agarrá territorio con mar.'),
    (6.4, 7.8, 'BOLIVIA', 'No preguntaré.'),
]
STRIP_T = 8.4


def b_draw(cr, t):
    cam = cam_kf(t, [(0, (P(-69, -21)[0], P(-69, -21)[1], 0.9)), (2.4, (P(-68, -20.5)[0], P(-68, -20.5)[1], 1.2)),
                     (STRIP_T, (P(-68.5, -21)[0], P(-68.5, -21)[1], 1.1)), (12.0, (P(-69, -21.5)[0], P(-69, -21.5)[1], 1.25))],
                 anchor_y=0.45)
    sk = seg(t, STRIP_T, STRIP_T + 1.2)
    draw_map2(cr, cam, set(CH_CELLS), strip=sk if t >= STRIP_T else 0.0)
    mw = P(-69.4, -24.2)
    k = ease_out_back(seg(t, 0.4, 1.2))
    me = 'happy' if t < 6.4 else ('normal' if t < STRIP_T else 'sparkle')
    ball_at(cr, cam, mw, R_MM * 1.1, flag_mmm, me, (1.0, -1.0), 0.3, bob(t, B_LINES, 'MM MANDA'), sc=max(k, 0.01))
    # Bolivia: va hacia la franja y se mete al mar
    bk = ease(seg(t, STRIP_T + 0.4, STRIP_T + 2.0))
    bw = (lerp(BO_W[0], P(-69.8, -21.8)[0], bk), lerp(BO_W[1], P(-69.8, -21.8)[1], bk))
    be = 'normal'
    if 2.6 <= t < 5.0:
        be = 'wide'
    if 6.4 <= t < 7.8:
        be = 'closed'
    if t >= STRIP_T:
        be = 'sparkle' if t < STRIP_T + 2.4 else 'happy'
    jump = -abs(math.sin(seg(t, STRIP_T, STRIP_T + 0.5) * math.pi)) * 40
    bx, by, br = ball_at(cr, cam, bw, R_BO, flag_bolivia, be, (-1.0, 0.3), -0.3, bob(t, B_LINES, 'BOLIVIA') + jump)
    sparkles(cr, bx, by, br, t, STRIP_T + 2.0, 1.0, 10)
    if t >= STRIP_T + 2.0:
        a = seg(t, STRIP_T + 2.0, STRIP_T + 2.3) * (1 - seg(t, 12.0, 12.4))
        text(cr, '¡MAR!', bx, by - br * 1.8, 80, hexc('ffd23a'), outline=INK, alpha=a)
    subtitle(cr, t, B_LINES, H * 0.86)
    vignette(cr, 0.3)
    fade(cr, 1 - seg(t, 0, 0.3), (1, 1, 1))
    fade(cr, seg(t, 12.2, 12.6), (1, 1, 1))


def b_sound(au, t0):
    au.note(t0 + 0.4, 55, 7.0, 'pad', 0.06)
    au.pop(t0 + 0.6, 0.3, 600)
    au.blip(t0 + 6.4, 700, 0.12)
    au.bell(t0 + STRIP_T, 1046, 0.15, 1.2)
    au.whoosh(t0 + STRIP_T + 0.4, 1.4, 300, 2000, 0.2)
    au.plip(t0 + STRIP_T + 2.0, 0.4)
    au.sparkle(t0 + STRIP_T + 2.0, 1.0, 0.08, 5)
    for i, n in enumerate((72, 76, 79, 84)):
        au.note(t0 + STRIP_T + 2.0 + i * 0.1, n, 0.6, 'pluck', 0.14)


SCENES.append(Scene('bolivia', 12.6, b_draw, b_sound, B_LINES))

# ====================================================================== 4. A BAILAR
BPM = 124
BEAT = 60 / BPM
D_DUR = 10.0


def d_draw(cr, t):
    cam = Cam(P(-68.5, -24)[0], P(-68.5, -24)[1], 0.75, 0.5)
    draw_map2(cr, cam, set(CH_CELLS), strip=1.0)
    cr.set_source_rgba(0.05, 0.0, 0.15, 0.35)
    cr.paint()
    # luces de fiesta
    rr = random.Random(3)
    for i in range(6):
        a = t * 1.5 + i
        x = W / 2 + math.cos(a) * W * 0.4
        y = H * 0.3 + math.sin(a * 1.3) * H * 0.15
        g = cairo.RadialGradient(x, y, 0, x, y, 300)
        col = [(1, 0.3, 0.5), (0.3, 0.8, 1), (1, 0.9, 0.2)][i % 3]
        g.add_color_stop_rgba(0, *col, 0.35)
        g.add_color_stop_rgba(1, *col, 0)
        cr.set_source(g)
        cr.paint()
    # confeti
    for i in range(70):
        x = (rr.uniform(0, W) + math.sin(t * 2 + i) * 40) % W
        y = (rr.uniform(-H, H) + t * rr.uniform(200, 420)) % (H + 40) - 20
        cr.save()
        cr.translate(x, y)
        cr.rotate(t * 4 + i)
        cr.rectangle(-9, -5, 18, 10)
        cr.set_source_rgb(*[(1, 0.3, 0.4), (0.3, 0.9, 0.6), (1, 0.85, 0.2), (0.4, 0.6, 1)][i % 4])
        cr.fill()
        cr.restore()
    beat = (t / BEAT) % 1
    hopv = -abs(math.sin(beat * math.pi)) * 70
    sway = math.sin(t / BEAT * math.pi) * 0.25
    eyes = 'happy' if int(t / BEAT) % 4 != 3 else 'sparkle'
    cball(cr, W * 0.3, H * 0.6 + hopv, 170, flag_mmm, eyes, rot=sway)
    cball(cr, W * 0.7, H * 0.6 - abs(math.sin((beat + 0.5) * math.pi)) * 70, 180, flag_bolivia, eyes, rot=-sway)
    a = seg(t, 6.4, 7.0)
    rrect(cr, 90, H * 0.80, W - 180, 230, 40)
    cr.set_source_rgba(0.05, 0.08, 0.15, 0.75 * a)
    cr.fill()
    text(cr, 'FIN', W / 2, H * 0.80 + 105, 84, WHITE, outline=INK, alpha=a)
    text(cr, 'Countryballs Mandístico · EP 2', W / 2, H * 0.80 + 180, 42, MMM_C, alpha=a)
    fade(cr, 1 - seg(t, 0, 0.3), (1, 1, 1))
    fade(cr, seg(t, D_DUR - 0.6, D_DUR))


def d_sound(au, t0):
    # melodía alegre original
    prog = [(60, 64, 67), (65, 69, 72), (67, 71, 74), (60, 64, 67)]
    tune = [0, 2, 4, 2, 0, 1, 2, 4]
    mel, bass = [], []
    bars = int(D_DUR / (4 * BEAT)) + 1
    for bar in range(bars):
        ch = prog[bar % 4]
        for i in range(8):
            n = ch[tune[i] % 3] + 12 + (12 if tune[i] > 2 else 0)
            mel.append((bar * 4 + i * 0.5, n, 0.4))
        bass.append((bar * 4, ch[0] - 24, 0.9))
        bass.append((bar * 4 + 1, ch[2] - 24, 0.9))
        bass.append((bar * 4 + 2, ch[0] - 24, 0.9))
        bass.append((bar * 4 + 3, ch[1] - 24, 0.9))
    au.seq(t0, BPM, mel, 'musicbox', 0.12, until=t0 + D_DUR - 0.5)
    au.seq(t0, BPM, bass, 'bass', 0.15, until=t0 + D_DUR - 0.5)
    au.drums(t0, BPM, bars, 'x.hox.ho', 0.16, until=t0 + D_DUR - 0.5)


SCENES.append(Scene('baile', D_DUR, d_draw, d_sound))


def main():
    args = sys.argv[1:]
    if args and args[0] == 'preview':
        for p in preview(SCENES, [float(v) for v in args[1].split(',')], args[2]):
            print(p)
        return
    if args and args[0] == 'render':
        out = args[1] if len(args) > 1 else os.path.join(ROOT, '..', 'video', 'MANDISTICO_EP2.mp4')
        total, _ = render_episode(SCENES, out)
        print(f'listo: {out} ({total:.1f}s)')
        return
    acc = 0
    for sc in SCENES:
        print(f'{sc.name:12s} {acc:6.1f} -> {acc + sc.dur:6.1f}')
        acc += sc.dur
    print(len(CH_CELLS), 'celdas de Chile;', len(STRIP), 'en la franja')


if __name__ == '__main__':
    main()
