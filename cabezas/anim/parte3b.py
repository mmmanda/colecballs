"""CABEZAS - Parte 3 «La búsqueda del FBI», tramo B. Empieza y termina en negro (para unir en CapCut).

Uso: python3 parte3b.py | render [salida.mp4] | preview T1,T2,... prefijo
"""
import math, os, sys, random
import cairo
sys.path.insert(0, os.path.dirname(__file__))
from cab import *
from engine import *
from minipiloto import clamp, seg, ease, ease_out, ease_out_back, lerp, keyframes, pulse, vignette
import parte1 as p1
from parte1 import hop, head_world, OR_R
import parte1b as p1b
import parte1c as p1c
from parte2a import agent_ball, azul_ball
from parte2b import astro, ship_bg, table, stars_bg, cartel, COLS, AH
from parte3a import tomi_alien, poof, hw_door

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = []
R = 100.0
M_R = 105.0


def blurry(cr, draw, k):
    """Dibuja la escena borrosa (k=0 nítido, 1 muy borroso)."""
    f = max(1, int(1 + 14 * k))
    if f == 1:
        draw(cr)
        return
    w, h = W // f, H // f
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(s)
    c.scale(w / W, h / H)
    draw(c)
    cr.save()
    cr.scale(W / w, H / h)
    cr.set_source_surface(s, 0, 0)
    cr.get_source().set_filter(cairo.FILTER_GOOD)
    cr.paint()
    cr.restore()


def matheo_red(cr, x, y, r, mth='flat', look=(0, 0), red=1.0, open_amt=1.0, closed=False):
    """Matheo con un ojo rojo por la irritación."""
    if closed:
        matheo_head(cr, x, y, r, 'closed', mth, look, open_amt=open_amt)
        return
    matheo_head(cr, x, y, r, 'normal', mth, look, open_amt=open_amt, which='left')
    eyes(cr, x, y, r, 'normal', look, color=mix(INK, RED, red), which='right')


def mix(a, b, k):
    return tuple(a[i] + (b[i] - a[i]) * k for i in range(3)) + (1.0,)


# ====================================================================== 1. LA NAVE, DESDE EL LADO DEL AGENTE
N_LINES = [
    (2.0, 4.4, 'AGENTE', '¿Y ahora dónde estoy?', ['?', '0-0']),
    (9.2, 11.2, 'AZUL', '¡Es Negro! ¡Miren las letras!', ['angry', '!!']),
    (11.4, 12.8, 'AGENTE', '…', ['...', 'sweat']),
]
CREW = [('ROSA', -700), ('NARANJA', -420), ('AZUL', -140), ('VERDE', 420), ('NEGRO', 700), ('AMARILLO', 980)]
M1, M2, SPACE = 8.4, 15.4, 22.4


def n_draw(cr, t):
    if t < M1:
        # aparece en un pasillo de la nave: los demás lo toman por «Negro»
        cam = cam_kf(t, [(0, (0.0, -300.0, 1.0)), (M1, (150.0, -300.0, 0.9))])
        ship_bg(cr, t, cam)
        cr.save()
        cam.apply(cr)
        k = ease_out_back(seg(t, 0.6, 1.2))
        sq = 0.2 * pulse(t, 1.2, 0.3)
        if t < 0.9:
            poof(cr, 0, -150, 150, seg(t, 0.4, 1.4))
        astro(cr, 0, 0, AH * k if k > 0 else 1, COLS['NEGRO'], look=keyframes(t, [(1.4, 0.0), (2.4, -1.0), (3.4, 1.0), (4.4, 0.0)]) if t > 1.4 else 0,
              fbi=True, mood='scared' if t < 5 else 'normal') if k > 0.05 else None
        poof(cr, 0, -150, 150, seg(t, 0.4, 1.4))
        wk = seg(t, 5.0, 7.0)
        astro(cr, lerp(900, 380, ease(wk)), 0, AH, COLS['ROSA'], -1.0, facing=-1, walk=(t * 1.6) % 1 if wk < 1 else 0,
              mood='happy' if t > 7.0 else 'normal')
        cr.restore()
        say(cr, cam, t, N_LINES, 'AGENTE', 0, -AH * 1.15)
        if t > 7.0:
            sx, sy = cam.to_screen(380, -AH * 1.15)
            speech(cr, sx, sy, ['wave', ':D'], seg(t, 7.0, 7.2) * (1 - seg(t, 8.0, 8.3)), pulse(t, 7.0, 0.3))
        vignette(cr, 0.4)
        fade(cr, 1 - seg(t, 0, 0.6))
        fade(cr, seg(t, M1 - 0.4, M1))
        return
    if t < SPACE:
        second = t >= M2
        lt = t - (M2 if second else M1)
        cam = cam_kf(lt, [(0, (100.0, -360.0, 0.62)), (0.8, (100.0, -360.0, 0.66)), (3.0, (400.0, -300.0, 0.95)),
                          (5.0, (700.0, -300.0, 1.2)), (7.0, (100.0, -360.0, 0.62))])
        ship_bg(cr, t, cam, seg(lt, 0, 0.3) * (1 - seg(lt, 1.6, 2.0)))
        cr.save()
        cam.apply(cr)
        table(cr)
        for name, x in CREW:
            if name == 'AZUL' and second:
                continue
            look = 1.0 if x < 700 else -1.0
            mood = 'angry' if (name == 'AZUL' and 0.8 < lt < 3.0) or (second and name != 'NEGRO' and lt > 1.0) else 'normal'
            if name == 'NEGRO':
                mood = 'scared' if lt > 3.0 else 'normal'
            astro(cr, x, 0, AH, COLS[name], look if name != 'NEGRO' else -1.0, facing=1 if x < 0 else -1,
                  fbi=(name == 'NEGRO'), mood=mood)
        cr.restore()
        if lt < 1.8:
            text(cr, '¡REUNIÓN!', W / 2, H * 0.3, 110, hexc('ff3b47'), outline=INK, alpha=seg(lt, 0.1, 0.3) * (1 - seg(lt, 1.4, 1.8)))
        for name, x in CREW:
            if not second:
                say(cr, cam, t, N_LINES, name if name != 'NEGRO' else 'AGENTE', x, -AH * 1.15)
        target = 700 if second else -140
        tcol = COLS['NEGRO'] if second else COLS['AZUL']
        for i, (name, x) in enumerate(c for c in CREW if c[1] != target and not (second and c[0] == 'AZUL')):
            kk = seg(lt, 3.0 + i * 0.4, 3.5 + i * 0.4)
            if kk > 0:
                sx, sy = cam.to_screen(x, -AH * 1.25)
                tx, ty = cam.to_screen(target, -AH * 1.3)
                px, py = lerp(sx, tx, ease(kk)), lerp(sy, ty, ease(kk)) - math.sin(kk * math.pi) * 80
                rrect(cr, px - 22, py - 16, 44, 32, 6)
                fill_stroke(cr, tcol, 3)
        if not second:
            text(cr, 'Expulsan a Azul…', W / 2, H - 80, 44, WHITE, outline=INK, alpha=seg(lt, 5.4, 5.8))
        vignette(cr, 0.45)
        fade(cr, 1 - seg(lt, 0, 0.4))
        fade(cr, seg(lt, 6.6, 7.0))
        return
    # el Agente flota en el espacio
    stars_bg(cr, t, 50, seed=9)
    k = seg(t, SPACE, SPACE + 7.0)
    cr.save()
    cr.translate(lerp(-150, W + 150, k), H * 0.5 + AH * 0.4 + math.sin(k * 3) * 50)
    astro(cr, 0, 0, AH * 0.8, COLS['NEGRO'], 0.0, fbi=True, mood='scared', rot=-t * 1.4)
    cr.restore()
    a = seg(t, SPACE + 3.6, SPACE + 4.2) * (1 - seg(t, SPACE + 7.4, SPACE + 8.0))
    text(cr, 'Negro NO era el traidor.', W / 2, H * 0.82, 64, WHITE, outline=INK, alpha=a)
    fade(cr, 1 - seg(t, SPACE, SPACE + 0.5))
    fade(cr, seg(t, SPACE + 7.6, SPACE + 8.0))


def n_sound(au, t0):
    au.zap(t0 + 0.5, 0.3)
    au.thud(t0 + 1.2, 0.4)
    au.drone(t0, M1, 0.05)
    for i in range(5):
        au.step(t0 + 5.0 + i * 0.4, 0.1)
    for m in (M1, M2):
        for i in range(4):
            au.blip(t0 + m + 0.1 + i * 0.4, 1400 if i % 2 else 1000, 0.16)
        au.hit(t0 + m + 0.1, 0.3, 49)
        for i in range(5):
            au.pop(t0 + m + 3.5 + i * 0.4, 0.18, 500 + i * 80)
    au.whoosh(t0 + SPACE - 0.5, 1.2, 2000, 200, 0.35)
    au.note(t0 + SPACE + 0.5, 50, 7.0, 'pad', 0.08)
    for i, n in enumerate((62, 60, 57, 55)):
        au.note(t0 + SPACE + 3.6 + i * 0.8, n, 1.0, 'musicbox', 0.08)


SCENES.append(Scene('nave_negro', SPACE + 8.0, n_draw, n_sound, N_LINES))

# ====================================================================== 2. LABERINTO → LA ESCALERA ROJA
E_LINES = [
    (15.6, 18.0, 'AGENTE', '¿Los cuerpos… de las criaturas?', [['?'], ['or', 'exe', '?']]),
    (20.0, 21.6, 'AGENTE', '¡Ahí está!', ['matheo_h', '!']),
]
LADDER = 5.0
TOP = 12.0
TOWER_X = 0.0
TOWER_H = 1500.0
BUTTON = 24.6


def tower(cr, t):
    rrect(cr, TOWER_X - 260, -TOWER_H, 520, TOWER_H, 10)
    fill_stroke(cr, hexc('16151c'), 6)
    # escalera roja
    for s in (-1, 1):
        cr.move_to(TOWER_X - 300 + s * 50, 0)
        cr.line_to(TOWER_X - 300 + s * 50, -TOWER_H)
    cr.set_line_width(14)
    setc(cr, hexc('d01a26'))
    cr.stroke()
    for i in range(int(TOWER_H / 70)):
        cr.move_to(TOWER_X - 350, -40 - i * 70)
        cr.line_to(TOWER_X - 250, -40 - i * 70)
    cr.set_line_width(10)
    cr.stroke()
    # plataforma de arriba
    rrect(cr, TOWER_X - 420, -TOWER_H - 30, 840, 40, 8)
    fill_stroke(cr, hexc('2a2833'), 6)


def body(cr, x, y, color):
    """Cuerpo sin cabeza, en un soporte (estilo maniquí)."""
    rrect(cr, x - 8, y - 60, 16, 60, 4)
    fill_stroke(cr, hexc('59606e'), 4)
    rrect(cr, x - 55, y - 230, 110, 150, 30)
    fill_stroke(cr, color, 6)
    for s in (-1, 1):
        rrect(cr, x + s * 70 - 16, y - 220, 32, 120, 14)
        fill_stroke(cr, color, 5)
        rrect(cr, x + s * 25 - 18, y - 95, 36, 40, 10)
        fill_stroke(cr, darken(color, 0.1), 5)
    circle(cr, x, y - 238, 14)
    fill_stroke(cr, hexc('59606e'), 4)


def e_draw(cr, t):
    if t < LADDER:
        # cae al Laberinto y entra por una puerta brillante (la figura que vio Azul)
        cam = Cam(400.0, -260.0, 0.9)
        p1b.laberinto_bg(cr, t, cam)
        cr.save()
        cam.apply(cr)
        door(cr, 900, 0, 260, 470, hexc('6b3fa0'), open_amt=1.0)
        p1b.door_glow(cr, 900, 0, 260, 470, 0.95)
        k = seg(t, 0.4, 1.1)
        y = lerp(-1200, 0, k * k)
        wk = ease(seg(t, 1.6, 4.4))
        astro(cr, lerp(0, 1030, wk), y, 230, COLS['NEGRO'], fbi=True, back=True, walk=(t * 1.6) % 1 if 0 < wk < 1 else 0,
              alpha=1 - seg(t, 4.0, 4.5))
        # Azul, chiquito, espiando desde atrás (lo que ya vimos)
        azul_ball(cr, -500, -60, 60, 1.0, alpha=seg(t, 1.8, 2.2))
        cr.restore()
        vignette(cr, 0.5)
        fade(cr, 1 - seg(t, 0, 0.5))
        cr.set_source_rgba(1, 0.97, 0.85, seg(t, 4.2, LADDER))
        cr.paint()
        return
    # mundo de las cabezas: torre negra, escalera roja; Tomi lo persigue
    climb = seg(t, LADDER + 2.0, TOP)
    ay = lerp(-R, -TOWER_H - 10 - R, ease(climb))
    cam_y = lerp(-250, -TOWER_H - 150, ease(seg(t, LADDER + 2.0, TOP + 0.5)))
    if t < LADDER + 2.0:
        cam = cam_kf(t, [(LADDER, (-700.0, -250.0, 0.9)), (LADDER + 2.0, (-500.0, -250.0, 0.9))])
    elif t < 18.6:
        cam = Cam(-300.0, cam_y, 0.85)
    elif t < 22.0:
        # mira hacia abajo: a lo lejos, Matheo
        cam = cam_kf(t, [(18.6, (-300.0, -TOWER_H - 150, 0.85)), (20.0, (-1300.0, -900.0, 0.55)), (22.0, (-1300.0, -900.0, 0.55))])
    else:
        cam = cam_kf(t, [(22.0, (-300.0, -TOWER_H - 150, 0.85)), (BUTTON, (-300.0, -TOWER_H - 120, 1.1)),
                         (30.0, (-300.0, -TOWER_H - 120, 0.95))], shake_amt=(6 if t > BUTTON else 0))
    head_world(cr, t, cam)
    cr.save()
    cam.apply(cr)
    tower(cr, t)
    for i, (c, lab) in enumerate(((WHITE, 'M'), (RED, 'E'), (hexc('e8b48c'), ''), (hexc('3c78d8'), ''))):
        body(cr, TOWER_X - 110 + i * 170, -TOWER_H - 30, c)
    # botón rojo
    bp = 1 - 0.5 * seg(t, BUTTON, BUTTON + 0.2)
    rrect(cr, TOWER_X - 430, -TOWER_H - 80, 60, 50, 8)
    fill_stroke(cr, hexc('59606e'), 4)
    ellipse(cr, TOWER_X - 400, -TOWER_H - 80, 24, 14 * bp)
    fill_stroke(cr, hexc('ff2030'), 4)
    # Matheo y Exe, lejos y abajo
    matheo_head(cr, -2200, -M_R, M_R, 'normal', 'flat', (1.0, 0.0))
    or_head(cr, -1950, -OR_R * 0.9, OR_R * 0.9, 'flat', (-1.0, 0.0), glow=0)
    # Tomi persiguiéndolo
    tk = seg(t, LADDER, LADDER + 4.0)
    tx = lerp(-1500, -500, ease(tk))
    tomi_alien(cr, tx, -95 - abs(math.sin(t * 7)) * 30 * (1 - seg(t, LADDER + 4.0, LADDER + 4.4)), 95,
               'angry', 'o', (1.0, -0.4 * climb), t=t, antena=1.0)
    # el Agente
    if t < LADDER + 2.0:
        ax, dy, sx_, sy_ = hop(t, LADDER, LADDER + 2.0, -800, TOWER_X - 300, 0.3, 50)
        agent_ball(cr, ax, -R + dy, R, 1.0, sx=sx_, sy=sy_)
    elif t < TOP:
        agent_ball(cr, TOWER_X - 300, ay, R * 0.9, -0.5 + 0.2 * math.sin(t * 8))
    else:
        if t < 22.0:
            ax = lerp(TOWER_X - 300, TOWER_X - 290, ease(seg(t, TOP, TOP + 1.0)))
        else:
            ax = lerp(TOWER_X - 290, TOWER_X - 380, ease(seg(t, 22.0, BUTTON)))
        agent_ball(cr, ax, -TOWER_H - 10 - R * 0.9, R * 0.9, 1.0 if t < 18.6 else -1.0)
    cr.restore()
    say(cr, cam, t, E_LINES, 'AGENTE', TOWER_X - 290, -TOWER_H - 10 - 2 * R)
    if t > BUTTON:
        cr.set_source_rgba(1, 0, 0, 0.25 * (0.5 + 0.5 * math.sin(t * 10)))
        cr.paint()
        sx, sy = cam.to_screen(TOWER_X - 380, -TOWER_H - 10 - 2 * R)
        speech(cr, sx, sy, ['0∆0', '!!'], seg(t, BUTTON + 0.2, BUTTON + 0.4), pulse(t, BUTTON + 0.2, 0.3))
    vignette(cr, 0.55)
    cr.set_source_rgba(1, 0.97, 0.85, 1 - seg(t, LADDER, LADDER + 0.6))
    cr.paint()
    fade(cr, seg(t, 29.0, 30.0))


def e_sound(au, t0):
    au.whoosh(t0 + 0.3, 0.8, 3000, 300, 0.3)
    au.thud(t0 + 1.1, 0.5)
    for i in range(6):
        au.step(t0 + 1.6 + i * 0.45, 0.12)
    au.whoosh(t0 + 4.2, 0.9, 300, 3000, 0.3)
    au.drone(t0 + LADDER, 25.0, 0.08)
    for i in range(10):
        au.boing(t0 + LADDER + i * 0.4, 0.08, 200, 380)
    for i in range(18):
        au.step(t0 + LADDER + 2.0 + i * 0.27, 0.12)
    au.tension(t0 + TOP, 3.0, 180, 0.12)
    au.hit(t0 + 15.0, 0.4, 44)
    au.blip(t0 + 20.0, 1200, 0.12)
    au.blip(t0 + BUTTON, 600, 0.3)
    for i in range(6):
        au.note(t0 + BUTTON + 0.2 + i * 0.8, 76 if i % 2 == 0 else 71, 0.7, 'square' if False else 'pluck', 0.12)
        au.blip(t0 + BUTTON + 0.2 + i * 0.4, 1600 if i % 2 else 1100, 0.15)


SCENES.append(Scene('escalera', 30.0, e_draw, e_sound, E_LINES))

# ====================================================================== 3. VISTA DE EXE
V_LINES = [
    (1.0, 2.4, 'MATHEO', '¿Qué es eso?', ['?', '!']),
]
SUCK = 3.0
WAKE = 9.0


def v_draw(cr, t):
    if t < 8.0:
        cam = cam_kf(t, [(0, (0.0, -190.0, 1.35)), (SUCK, (0.0, -260.0, 1.2))], shake_amt=(8 if t > SUCK else 0))
        head_world(cr, t, cam)
        cr.save()
        cam.apply(cr)
        # tubos que bajan
        for x in (-200, 200):
            k = ease(seg(t, 2.0, SUCK))
            rrect(cr, x - 70, -1600, 140, 1600 - 250 * k - 600 * (1 - k) + 500, 20)
            fill_stroke(cr, hexc('59606e'), 6)
        up = ease(seg(t, SUCK + 0.6, SUCK + 2.6))
        op = talk(t, V_LINES, 'MATHEO')
        matheo_head(cr, -200, -M_R - 700 * up, M_R, 'surprised' if t > 1 else 'normal', 'scream' if op is not None else 'o',
                    (0.0, -0.6), open_amt=op if op is not None else 1.0)
        or_head(cr, 200, -OR_R * 0.9 - 700 * up, OR_R * 0.9, 'o', (0.0, -0.6), glow=0)
        cr.restore()
        say(cr, cam, t, V_LINES, 'MATHEO', -200, -2 * M_R - 15)
        text(cr, 'Vista de Exe', W - 160, 60, 36, WHITE, outline=INK, alpha=seg(t, 0.2, 0.6))
        vignette(cr, 0.55)
        fade(cr, 1 - seg(t, 0, 0.5))
        fade(cr, seg(t, SUCK + 2.0, 7.0))
        return
    # Exe despierta en una cápsula: borroso, no puede abrir bien los ojos

    def scene(c):
        cam = Cam(0.0, -320.0, 1.35)
        head_world(c, t, cam)
        c.save()
        cam.apply(c)
        p1c.capsule(c, -330, t, 1.0, inside=lambda cc: matheo_head(cc, -330, -330, M_R, 'closed', 'flat'))
        # silueta verde (Tomi) que parece un fantasma
        gk = seg(t, 12.0, 15.0)
        if gk > 0:
            tomi_alien(c, lerp(600, 150, ease(gk)), -260, 150, 'normal', 'flat', (0.0, 0.0), alpha=0.85 * gk, t=t, antena=1.0)
        c.restore()
        c.set_source_rgba(0.3, 0.95, 0.5, 0.25)
        c.paint()
    blur = 1 - 0.35 * seg(t, 15.0, 19.0)
    blurry(cr, scene, blur)
    # párpados
    open_ = 0.6 + 0.2 * math.sin(max(0, t - WAKE) * 1.5) ** 2 if t > WAKE else 0
    lid = H / 2 * (1 - open_)
    cr.set_source_rgb(0.02, 0.0, 0.0)
    cr.rectangle(0, 0, W, lid)
    cr.rectangle(0, H - lid, W, lid)
    cr.fill()
    cr.set_source_rgba(0.9, 0.1, 0.1, 0.15)
    cr.paint()
    if 12.6 < t < 16.0:
        text(cr, '¿Un… fantasma?', W / 2, H - 70, 44, WHITE, outline=INK, alpha=seg(t, 12.6, 13.0) * (1 - seg(t, 15.6, 16.0)))
    fade(cr, seg(t, 19.0, 20.0))


def v_sound(au, t0):
    au.blip(t0 + 1.0, 900, 0.15)
    au.rumble(t0 + 2.0, 3.0, 0.3, 0.3)
    au.whoosh(t0 + SUCK + 0.4, 2.2, 200, 2500, 0.4)
    au.pop(t0 + SUCK + 2.6, 0.3, 300)
    au.heart(t0 + 8.2, 0.2)
    au.heart(t0 + 9.0, 0.2)
    au.note(t0 + WAKE, 45, 10.0, 'pad', 0.1)
    for i in range(10):
        au.plip(t0 + WAKE + i * 0.9, 0.08)
    au.tension(t0 + 12.0, 4.0, 160, 0.12)


SCENES.append(Scene('vista_exe', 20.0, v_draw, v_sound, V_LINES))

# ====================================================================== 4. ¡NO, ELLOS NO!
X_LINES = [
    (1.0, 2.8, 'TOMI', '¡No, ellos no!', ['no', '!!']),
    (12.2, 13.6, 'TOMI', '¿Quién sos?', ['?']),
    (16.6, 18.0, 'MATHEO', '…Matheo.', ['...', 'matheo_h']),
    (19.2, 20.6, 'TOMI', '¡¿QUÉ?!', ['!?', '!!']),
]
CAPX = (-450.0, -50.0)
OPEN = 6.0


def x_draw(cr, t):
    if t >= 23.0:
        cr.set_source_rgb(0.04, 0.035, 0.06)
        cr.paint()
        text(cr, 'CONTINUARÁ…', W / 2, H / 2 - 20, 92, WHITE, alpha=seg(t, 23.6, 24.4))
        al2 = seg(t, 25.0, 25.8)
        text(cr, 'CABEZAS', W / 2, H / 2 + 90, 44, hexc('ff3b47'), alpha=al2)
        text(cr, 'Fin de la Parte 3: «La búsqueda del FBI»', W / 2, H / 2 + 150, 32, hexc('c9c7d9'), weight='normal', alpha=al2)
        pk = ease_out_back(seg(t, 26.4, 27.2))
        if pk > 0:
            matheo_red(cr, W / 2 - 180, H + 60 - 150 * pk, 80, 'smile', (0.4, -0.5))
            or_head(cr, W / 2, H + 60 - 150 * pk, 80, 'smirk', (0.0, -0.5), glow=0)
            tomi_alien(cr, W / 2 + 180, H + 60 - 150 * pk, 80, 'normal', 'smile', (-0.4, -0.5), t=t, antena=0.5)
        fade(cr, seg(t, 30.0, 31.0))
        return
    cam = cam_kf(t, [(0, (-200.0, -300.0, 0.95)), (OPEN, (-100.0, -300.0, 1.0)), (10.0, (-100.0, -230.0, 1.1)),
                     (16.0, (-200.0, -200.0, 1.5)), (19.0, (0.0, -200.0, 1.3)), (23.0, (0.0, -200.0, 1.35))],
                 shake_amt=(12 if 19.2 < t < 20.0 else 0))
    head_world(cr, t, cam)
    cr.save()
    cam.apply(cr)
    # el Agente noqueado y atado, en un rincón
    AGX = 620.0
    agent_ball(cr, AGX, -R * 0.9, R * 0.9, 0.0)
    for i in range(3):
        cr.move_to(AGX - R * 0.95, -R * 0.9 - 40 + i * 40)
        cr.curve_to(AGX - 30, -R * 0.9 - 20 + i * 40, AGX + 30, -R * 0.9 - 20 + i * 40, AGX + R * 0.95, -R * 0.9 - 40 + i * 40)
    cr.set_line_width(10)
    setc(cr, hexc('c9a46a'))
    cr.stroke()
    for i in range(3):
        a = t * 3 + i * 2.1
        star(cr, AGX + math.cos(a) * 110, -2 * R + math.sin(a) * 30, 20, a, color=hexc('ffd23a'))
    # teclado
    rrect(cr, 175, -300, 10, 300, 3)
    fill_stroke(cr, hexc('59606e'), 4)
    rrect(cr, 100, -380, 160, 110, 10)
    fill_stroke(cr, hexc('59606e'), 5)
    for i in range(9):
        rrect(cr, 115 + (i % 3) * 48, -368 + (i // 3) * 32, 38, 24, 5)
        hit_ = any(abs(t - (3.4 + j * 0.5)) < 0.15 and j % 9 == i for j in range(5))
        fill_stroke(cr, hexc('7ee0a0') if hit_ else hexc('cfd6df'), 3)
    # cápsulas
    for i, x in enumerate(CAPX):
        lvl = 1 - seg(t, OPEN, OPEN + 1.5)
        lift = ease(seg(t, OPEN, OPEN + 1.0))
        cr.save()
        cr.translate(0, -400 * lift)
        cr.rectangle(x - 200, -2000, 400, 1930)
        cr.clip()
        if t < OPEN + 1.6:
            inside = (lambda c, x=x: matheo_head(c, x, -330 + 260 * seg(t, OPEN, OPEN + 1.5), M_R, 'closed', 'flat')) if i == 0 else \
                     (lambda c, x=x: or_head(c, x, -330 + 260 * seg(t, OPEN, OPEN + 1.5), OR_R * 0.9, 'flat', glow=0))
            p1c.capsule(cr, x, t, lvl, inside=inside)
        cr.restore()
    if t >= OPEN + 1.6:
        cough = math.sin(t * 14) * 6 if t < 11.0 else 0
        op = talk(t, X_LINES, 'MATHEO')
        if t < 15.6:
            matheo_head(cr, CAPX[0], -M_R + cough, M_R, 'closed' if t < 15 else 'squeeze', 'o' if t < 11 else 'flat')
        else:
            matheo_red(cr, CAPX[0], -M_R, M_R, 'talk' if op is not None else 'flat', (1.0, 0.0),
                       red=seg(t, 15.6, 16.2), open_amt=op if op is not None else 1.0)
        or_head(cr, CAPX[1], -OR_R * 0.9 + cough * 0.8, OR_R * 0.9, 'o' if t < 11 else 'flat', (-0.5, 0.2), glow=0)
        if t < 11.0:
            for j, x in enumerate(CAPX):
                ph = (t * 1.6 + j * 0.5) % 1
                circle(cr, x + 80 + ph * 40, -150 - ph * 60, 14 * (1 - ph))
                cr.set_source_rgba(0.9, 0.9, 0.9, 1 - ph)
                cr.fill()
    # Tomi
    opt = talk(t, X_LINES, 'TOMI')
    tx = lerp(600, 380, ease(seg(t, 0.2, 1.0))) if t < 9.0 else lerp(380, 250, ease(seg(t, 9.0, 10.4)))
    teye = 'angry' if t < 5.0 else ('normal' if t < 19.2 else 'surprised')
    tomi_alien(cr, tx, -95 - (60 * abs(math.sin(seg(t, 19.2, 19.8) * math.pi))), 95, teye,
               'talk' if opt is not None else 'flat', (-1.0, 0.0), t=t, antena=1.0 if t < 19.2 or t > 20.6 else 1.3,
               open_amt=opt if opt is not None else 1.0)
    cr.restore()
    say(cr, cam, t, X_LINES, 'TOMI', tx, -2 * 95 - 60)
    say(cr, cam, t, X_LINES, 'MATHEO', CAPX[0], -2 * M_R - 15)
    vignette(cr, 0.55)
    fade(cr, 1 - seg(t, 0, 0.6))
    fade(cr, seg(t, 22.0, 23.0))


def x_sound(au, t0):
    au.drone(t0, 23.0, 0.08)
    au.hit(t0 + 1.0, 0.35, 49)
    for j in range(5):
        au.blip(t0 + 3.4 + j * 0.5, 800 + j * 120, 0.15)
    au.bell(t0 + 5.8, 1318, 0.15, 1.0)
    au.whoosh(t0 + OPEN, 1.4, 300, 1200, 0.2)
    au.thud(t0 + OPEN + 1.5, 0.5)
    au.thud(t0 + OPEN + 1.6, 0.45)
    for i in range(8):
        au.pop(t0 + 7.8 + i * 0.4, 0.12, 250)
    au.note(t0 + 12.0, 57, 6.0, 'pad', 0.07)
    au.tension(t0 + 15.6, 1.8, 200, 0.1)
    au.hit(t0 + 19.2, 0.5, 41)
    au.boing(t0 + 19.3, 0.25, 200, 600)
    for i, n in enumerate((60, 64, 67, 72)):
        au.note(t0 + 23.6 + i * 0.5, n, 1.4, 'musicbox', 0.1)


SCENES.append(Scene('ellos_no', 31.0, x_draw, x_sound, X_LINES))


def main():
    args = sys.argv[1:]
    if args and args[0] == 'preview':
        for p in preview(SCENES, [float(v) for v in args[1].split(',')], args[2]):
            print(p)
        return
    if args and args[0] == 'render':
        out = args[1] if len(args) > 1 else os.path.join(HERE, '..', 'video', 'CABEZAS_parte3B.mp4')
        total, _ = render_episode(SCENES, out)
        print(f'listo: {out} ({total:.1f}s)')
        return
    acc = 0
    for sc in SCENES:
        print(f'{sc.name:14s} {acc:6.1f} -> {acc + sc.dur:6.1f}')
        acc += sc.dur


if __name__ == '__main__':
    main()
