"""CABEZAS - Parte 2 «El otro Matheo», tramo B. Empieza y termina en negro (para unir en CapCut).

Uso: python3 parte2b.py | render [salida.mp4] | preview T1,T2,... prefijo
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
import parte2a as p2a
from parte2a import agent_ball, azul_ball, exe_drain, OM, OE, OS

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = []
M_R = 105.0
COLS = {'AZUL': hexc('2f6fe0'), 'ROSA': hexc('f06fb4'), 'NARANJA': hexc('f28a1e'),
        'VERDE': hexc('3cbf4a'), 'NEGRO': hexc('2a2b33'), 'AMARILLO': hexc('f2d21e')}


# ---------------------------------------------------------------- astronautitas
def astro(cr, x, feet, h, color, look=0.0, alpha=1.0, facing=1, walk=0.0, fbi=False, mood='normal',
          rot=0.0, back=False):
    """Astronautita: cuerpo de huevo, casco redondo de vidrio y antenita. Sin pupilas."""
    cr.save()
    cr.translate(x, feet - h * 0.5)
    cr.rotate(rot)
    cr.translate(0, h * 0.5)
    w = h * 0.62
    # piecitos
    for s in (-1, 1):
        lift = max(0, math.sin((walk + (0.5 if s > 0 else 0)) * 2 * math.pi)) * h * 0.06
        ellipse(cr, s * w * 0.25, -h * 0.03 - lift, w * 0.2, h * 0.06)
        fill_stroke(cr, darken(color, 0.25), h * 0.018, alpha=alpha)
    # cuerpo
    cr.save()
    cr.translate(0, -h * 0.48)
    cr.scale(w / 2, h * 0.46)
    cr.arc(0, 0, 1, 0, 2 * math.pi)
    cr.restore()
    g = cairo.LinearGradient(-w / 2, 0, w / 2, 0)
    g.add_color_stop_rgba(0, *lighten(color, 0.18)[:3], alpha)
    g.add_color_stop_rgba(1, *darken(color, 0.22)[:3], alpha)
    cr.set_source(g)
    cr.fill_preserve()
    cr.set_line_width(h * 0.025)
    setc(cr, INK, alpha)
    cr.stroke()
    if fbi:
        text(cr, 'FBI', 0, -h * 0.3, h * 0.13, hexc('f2e9a0'), alpha=alpha) if not back else \
            text(cr, 'FBI', 0, -h * 0.42, h * 0.16, hexc('f2e9a0'), alpha=alpha)
    # casco de vidrio con la cara
    hy = -h * 0.66
    hr = w * 0.36
    fx = facing * w * 0.1
    if not back:
        circle(cr, fx, hy, hr)
        cr.set_source_rgba(0.75, 0.93, 1.0, 0.55 * alpha)
        cr.fill_preserve()
        cr.set_line_width(h * 0.02)
        setc(cr, INK, alpha)
        cr.stroke()
        ex = fx + look * hr * 0.2
        for s in (-1, 1):
            if mood == 'closed':
                cr.arc(ex + s * hr * 0.35, hy, hr * 0.12, 0, math.pi)
                cr.set_line_width(h * 0.016)
                setc(cr, INK, alpha)
                cr.stroke()
            else:
                ellipse(cr, ex + s * hr * 0.35, hy - hr * 0.05, hr * 0.12, hr * (0.2 if mood != 'happy' else 0.1))
                setc(cr, INK, alpha)
                cr.fill()
            if mood == 'angry':
                cr.move_to(ex + s * hr * 0.55, hy - hr * 0.42)
                cr.line_to(ex + s * hr * 0.15, hy - hr * 0.28)
                cr.set_line_width(h * 0.016)
                cr.stroke()
        if mood in ('smug', 'happy'):
            cr.arc(ex, hy + hr * 0.3, hr * 0.25, 0.2, math.pi - 0.2)
        elif mood in ('scared', 'angry'):
            ellipse(cr, ex, hy + hr * 0.4, hr * 0.13, hr * 0.12)
        else:
            cr.move_to(ex - hr * 0.15, hy + hr * 0.38)
            cr.line_to(ex + hr * 0.15, hy + hr * 0.38)
        cr.set_line_width(h * 0.016)
        setc(cr, INK, alpha)
        cr.stroke()
        ellipse(cr, fx - hr * 0.4, hy - hr * 0.45, hr * 0.25, hr * 0.1)
        cr.set_source_rgba(1, 1, 1, 0.7 * alpha)
        cr.fill()
    else:
        circle(cr, 0, hy, hr)
        fill_stroke(cr, darken(color, 0.1), h * 0.02, alpha=alpha)
    # antenita
    cr.move_to(fx * 0.5, hy - hr)
    cr.line_to(fx * 0.5 + facing * h * 0.05, hy - hr - h * 0.12)
    cr.set_line_width(h * 0.018)
    setc(cr, INK, alpha)
    cr.stroke()
    circle(cr, fx * 0.5 + facing * h * 0.05, hy - hr - h * 0.12, h * 0.03)
    fill_stroke(cr, hexc('ffd23a'), h * 0.012, alpha=alpha)
    cr.restore()


def cartel(cr, s, alpha, sub=None):
    if alpha <= 0:
        return
    cr.set_source_rgba(0.02, 0.02, 0.05, 0.85 * alpha)
    cr.paint()
    text(cr, s, W / 2, H / 2 - (20 if sub else 0), 70, WHITE, alpha=alpha)
    if sub:
        text(cr, sub, W / 2, H / 2 + 60, 34, hexc('c9c7d9'), weight='normal', alpha=alpha)


def stars_bg(cr, t, speed=0.0, seed=5):
    cr.set_source_rgb(0.02, 0.02, 0.06)
    cr.paint()
    rr = random.Random(seed)
    for i in range(160):
        x = (rr.uniform(0, W) - t * speed * rr.uniform(0.3, 1.0)) % W
        y = rr.uniform(0, H)
        circle(cr, x, y, rr.uniform(1, 3))
        cr.set_source_rgba(1, 1, 1, rr.uniform(0.3, 0.9))
        cr.fill()


def ship_bg(cr, t, cam, alarm=0.0):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.16, 0.2, 0.28)
    g.add_color_stop_rgb(1, 0.08, 0.1, 0.15)
    cr.set_source(g)
    cr.paint()
    cr.save()
    cam.apply(cr)
    # paneles de pared
    for i in range(-8, 9):
        rrect(cr, i * 320 - 140, -760, 280, 640, 18)
        fill_stroke(cr, hexc('39475c'), 5)
        circle(cr, i * 320 + 100, -700, 10)
        setc(cr, hexc('7ee0a0') if (i + int(t * 2)) % 3 else hexc('f05050'))
        cr.fill()
    # ventana redonda
    for wx in (-1100, 1100):
        circle(cr, wx, -520, 150)
        cr.set_source_rgb(0.02, 0.02, 0.07)
        cr.fill_preserve()
        cr.set_line_width(22)
        setc(cr, hexc('8a9ab0'))
        cr.stroke()
        rr = random.Random(wx)
        for i in range(14):
            a, d = rr.uniform(0, 6.28), rr.uniform(0, 130)
            circle(cr, wx + math.cos(a) * d, -520 + math.sin(a) * d, 2.5)
            cr.set_source_rgba(1, 1, 1, 0.8)
            cr.fill()
    # piso
    cr.rectangle(-5000, 0, 10000, 3000)
    setc(cr, hexc('556274'))
    cr.fill()
    for i in range(-30, 30):
        cr.move_to(i * 160, 0)
        cr.line_to(i * 160 - 80, 600)
    cr.set_line_width(3)
    setc(cr, hexc('47536a'))
    cr.stroke()
    cr.move_to(-5000, 0)
    cr.line_to(5000, 0)
    cr.set_line_width(6)
    setc(cr, INK)
    cr.stroke()
    cr.restore()
    if alarm > 0:
        cr.set_source_rgba(1, 0.1, 0.1, alarm * (0.2 + 0.2 * math.sin(t * 12)))
        cr.paint()


def table(cr):
    ellipse(cr, 0, -150, 420, 70)
    fill_stroke(cr, hexc('8a9ab0'), 6)
    rrect(cr, -60, -150, 120, 150, 10)
    fill_stroke(cr, hexc('6b7a90'), 6)
    rrect(cr, -70, -200, 140, 44, 12)
    fill_stroke(cr, hexc('e84040'), 5)


# ====================================================================== 1. NAVE ESTRELLA
N_LINES = [
    (6.6, 9.4, 'AZUL', '¡Es Negro! ¡Miren las letras raras de su traje!', [['angry', 'arrow'], ['!!', '>:(']]),
    (10.0, 11.6, 'NEGRO', '…', ['...']),
]
CREW = [('ROSA', -700), ('NARANJA', -420), ('AZUL', -140), ('VERDE', 420), ('NEGRO', 700), ('AMARILLO', 980)]
AH = 300.0
VOTE0 = 12.6
EJECT = 20.4


def n_draw(cr, t):
    if t < 3.0:
        cr.set_source_rgb(0.04, 0.035, 0.06)
        cr.paint()
        a = seg(t, 0.3, 0.9) * (1 - seg(t, 2.4, 3.0))
        text(cr, 'Mientras tanto, en la Nave Estrella…', W / 2, H / 2 - 20, 60, WHITE, alpha=a)
        text(cr, '(un rato antes)', W / 2, H / 2 + 50, 34, hexc('c9c7d9'), weight='normal', alpha=a)
        return
    if t < EJECT:
        cam = cam_kf(t, [(3.0, (100.0, -360.0, 0.62)), (6.2, (100.0, -360.0, 0.68)), (6.6, (-140.0, -300.0, 1.1)),
                         (9.6, (300.0, -300.0, 1.05)), (11.6, (700.0, -300.0, 1.2)), (12.6, (100.0, -360.0, 0.62))],
                     shake_amt=(8 if 3.6 < t < 4.4 else 0))
        alarm = seg(t, 3.4, 3.8) * (1 - seg(t, 5.6, 6.2))
        ship_bg(cr, t, cam, alarm)
        cr.save()
        cam.apply(cr)
        table(cr)
        for name, x in CREW:
            if name == 'AZUL' and t > 18.6:
                continue
            look = 0.0
            mood = 'normal'
            fac = 1 if x < 0 else -1
            if name == 'AZUL' and 6.6 <= t < 12.6:
                mood, look, fac = 'angry', 1.0, 1
            elif t >= 6.6 and name != 'AZUL':
                look = 1.0 if x < 700 else -1.0
                if t >= 10.0:
                    look = -1.0 if name != 'ROSA' else 1.0
            if t >= 13.4 and name != 'AZUL':
                look, fac = (1.0 if x < -140 else -1.0), (1 if x < -140 else -1)
            if name == 'AZUL' and t >= 13.4:
                mood = 'scared'
            hopy = -abs(math.sin(t * 9)) * 18 if (name == 'AZUL' and 6.6 <= t < 9.4) else 0
            astro(cr, x, hopy, AH, COLS[name], look, facing=fac, fbi=(name == 'NEGRO'), mood=mood)
        cr.restore()
        if t < 6.0:
            a = seg(t, 3.6, 3.9) * (1 - seg(t, 5.6, 6.0))
            z = 1 + 0.1 * math.sin(t * 10)
            text(cr, '¡REUNIÓN!', W / 2, H * 0.3, 110 * z, hexc('ff3b47'), outline=INK, alpha=a)
        for name, x in CREW:
            say(cr, cam, t, N_LINES, name, x, -AH * 1.15)
        # votación: papelitos con el color de Azul
        if VOTE0 <= t < 18.6:
            for i, (name, x) in enumerate(CREW):
                if name == 'AZUL':
                    continue
                k = seg(t, VOTE0 + 0.8 + i * 0.5, VOTE0 + 1.3 + i * 0.5)
                if k > 0:
                    sx, sy = cam.to_screen(x, -AH * 1.25)
                    tx, ty = cam.to_screen(-140, -AH * 1.3)
                    px, py = lerp(sx, tx, ease(k)), lerp(sy, ty, ease(k)) - math.sin(k * math.pi) * 80
                    rrect(cr, px - 22, py - 16, 44, 32, 6)
                    fill_stroke(cr, COLS['AZUL'], 3)
            n = sum(1 for i in range(5) if t > VOTE0 + 1.3 + i * 0.5)
            if n:
                text(cr, f'Votos: {n}', W / 2, 90, 50, WHITE, outline=INK)
        vignette(cr, 0.45)
        fade(cr, 1 - seg(t, 3.0, 3.6))
        fade(cr, seg(t, 18.6, 19.4))
        return
    # Azul expulsado al espacio
    stars_bg(cr, t, 60)
    k = seg(t, EJECT, EJECT + 7.0)
    x = lerp(-150, W + 150, k)
    y = H * 0.5 + math.sin(k * 3) * 60
    cr.save()
    cr.translate(x, y + AH * 0.5)
    astro(cr, 0, 0, AH * 0.8, COLS['AZUL'], 0.0, mood='scared', rot=t * 1.6)
    cr.restore()
    a = seg(t, EJECT + 4.5, EJECT + 5.2) * (1 - seg(t, EJECT + 9.0, EJECT + 9.6))
    text(cr, 'Azul NO era el traidor.', W / 2, H * 0.82, 64, WHITE, outline=INK, alpha=a)
    fade(cr, 1 - seg(t, EJECT, EJECT + 0.6))
    fade(cr, seg(t, EJECT + 9.2, EJECT + 9.6))


def n_sound(au, t0):
    au.drone(t0 + 3.0, 26.0, 0.06)
    for i in range(5):
        au.blip(t0 + 3.6 + i * 0.45, 1400 if i % 2 else 1000, 0.18)
    au.hit(t0 + 3.6, 0.35, 49)
    au.tension(t0 + 6.4, 6.0, 200, 0.08)
    au.pop(t0 + 6.8, 0.15, 600)
    for i in range(5):
        au.pop(t0 + VOTE0 + 1.3 + i * 0.5, 0.2, 500 + i * 80)
    au.hit(t0 + 17.0, 0.35, 44)
    au.whoosh(t0 + EJECT - 0.6, 1.2, 2000, 200, 0.35)
    au.note(t0 + EJECT + 0.5, 50, 9.0, 'pad', 0.08)
    for i, n in enumerate((62, 60, 57, 55)):
        au.note(t0 + EJECT + 4.5 + i * 0.8, n, 1.0, 'musicbox', 0.08)


SCENES.append(Scene('nave', EJECT + 9.6, n_draw, n_sound, N_LINES))

# ====================================================================== 2. SALA DE ESPERA
S_LINES = [
    (1.6, 4.8, 'AZUL', '¡NO! ¡NO! Esperá… tengo una idea.', [['no', '!!'], ['star', '!']]),
    (5.4, 6.8, 'ROSA', '¿De qué?', ['?']),
    (8.6, 10.6, 'NARANJA', 'Ahora soy el anfitrión.', ['star', '>:)']),
]
MENU = 12.4


def s_draw(cr, t):
    if t < MENU:
        cam = cam_kf(t, [(0, (0.0, -320.0, 0.85)), (5.4, (0.0, -320.0, 0.95)), (8.0, (250.0, -520.0, 0.9)),
                         (MENU, (250.0, -520.0, 1.0))])
        ship_bg(cr, t + 40, cam)
        cr.save()
        cam.apply(cr)
        # Naranja se asoma desde el techo (cabeza abajo)
        pk = ease_out_back(seg(t, 7.6, 8.4)) * (1 - seg(t, 11.4, 11.9))
        if pk > 0:
            cr.save()
            cr.rectangle(-5000, -900, 10000, 3000)
            cr.clip()
            astro(cr, 520, -900 + AH * 0.8 * pk, AH, COLS['NARANJA'], -1.0, mood='smug', facing=-1, rot=math.pi)
            cr.restore()
            rrect(cr, 380, -940, 280, 40, 8)
            fill_stroke(cr, hexc('39475c'), 5)
        hop_ = -abs(math.sin(t * 10)) * 20 if 1.6 <= t < 2.8 else 0
        astro(cr, -160, hop_, AH, COLS['AZUL'], 1.0, mood='angry' if t < 3.4 else 'happy')
        astro(cr, 160, 0, AH, COLS['ROSA'], -1.0, facing=-1)
        cr.restore()
        say(cr, cam, t, S_LINES, 'AZUL', -160, -AH * 1.15)
        say(cr, cam, t, S_LINES, 'ROSA', 160, -AH * 1.15)
        say(cr, cam, t, S_LINES, 'NARANJA', 340, -900 + AH * 0.5)
        text(cr, 'SALA DE ESPERA', W / 2, 70, 40, hexc('c9d6ea'), outline=INK)
        vignette(cr, 0.4)
        fade(cr, 1 - seg(t, 0, 0.6))
        return
    # menú: Azul aprieta «Salir»
    ship_bg(cr, t + 40, Cam(0.0, -320.0, 0.85))
    cr.set_source_rgba(0, 0, 0, 0.55 * seg(t, MENU, MENU + 0.3))
    cr.paint()
    pa = ease_out_back(seg(t, MENU, MENU + 0.4))
    cr.save()
    cr.translate(W / 2, H / 2)
    cr.scale(pa, pa)
    rrect(cr, -330, -260, 660, 520, 30)
    fill_stroke(cr, hexc('1d2433'), 6)
    text(cr, 'MENÚ', 0, -180, 56, WHITE)
    press = pulse(t, MENU + 2.6, 0.3)
    for i, (lab, c) in enumerate((('Continuar', hexc('3a6ea8')), ('Opciones', hexc('3a6ea8')), ('Salir', hexc('c0392b')))):
        y = -80 + i * 110
        sc = 1 - 0.08 * press if lab == 'Salir' else 1
        cr.save()
        cr.translate(0, y)
        cr.scale(sc, sc)
        rrect(cr, -230, -40, 460, 80, 20)
        fill_stroke(cr, lighten(c, 0.2) if (lab == 'Salir' and t > MENU + 1.6) else c, 5)
        text(cr, lab, 0, 0, 44, WHITE)
        cr.restore()
    cr.restore()
    # cursor
    k = ease(seg(t, MENU + 0.6, MENU + 2.2))
    cx, cy = lerp(W * 0.8, W / 2 + 120, k), lerp(H * 0.85, H / 2 + 150, k)
    cr.move_to(cx, cy)
    cr.rel_line_to(0, 60)
    cr.rel_line_to(16, -14)
    cr.rel_line_to(14, 28)
    cr.rel_line_to(12, -6)
    cr.rel_line_to(-14, -28)
    cr.rel_line_to(22, -2)
    cr.close_path()
    fill_stroke(cr, WHITE, 4)
    a = seg(t, MENU + 3.4, MENU + 3.8)
    if a > 0:
        cr.set_source_rgba(0, 0, 0, a * 0.9)
        cr.paint()
        text(cr, 'Azul salió de la partida.', W / 2, H / 2, 64, WHITE, alpha=a * (1 - seg(t, MENU + 6.6, MENU + 7.2)))
    fade(cr, seg(t, MENU + 6.8, MENU + 7.4))


def s_sound(au, t0):
    au.drone(t0, MENU, 0.05)
    au.hit(t0 + 1.6, 0.3, 52)
    au.bell(t0 + 3.4, 1046, 0.12, 1.0)
    au.creak(t0 + 7.6, 0.5, 0.15)
    au.pop(t0 + 8.2, 0.2, 400)
    au.note(t0 + 8.6, 45, 2.0, 'bass', 0.12)
    au.note(t0 + 9.4, 46, 2.0, 'bass', 0.12)
    au.whoosh(t0 + MENU, 0.4, 500, 2500, 0.15)
    au.blip(t0 + MENU + 2.6, 900, 0.25)
    au.blip(t0 + MENU + 2.75, 600, 0.25)
    au.zap(t0 + MENU + 3.4, 0.25)


SCENES.append(Scene('sala', MENU + 7.4, s_draw, s_sound, S_LINES))

# ====================================================================== 3. EL LABERINTO
L_LINES = [
    (8.6, 13.0, 'AZUL', '¿Qué hace ese en este lugar?… No importa. ¡Es el verdadero traidor!', [['eye', '?'], ['angry', '!!']]),
    (19.6, 21.4, 'AZUL', '¿Qué lugar es este?', ['?', '0-0']),
]
GDX, GW, GH = 900.0, 260.0, 470.0
LAB = 18.0


def l_draw(cr, t):
    if t < LAB:
        cam = cam_kf(t, [(0, (0.0, -230.0, 0.9)), (3.0, (0.0, -200.0, 1.15)), (5.0, (400.0, -260.0, 0.85)),
                         (8.0, (450.0, -260.0, 0.85)), (13.0, (300.0, -230.0, 1.0)), (LAB, (700.0, -260.0, 1.1))])
        p1b.laberinto_bg(cr, t, cam)
        cr.save()
        cam.apply(cr)
        # puerta brillante
        door(cr, GDX, 0, GW, GH, hexc('6b3fa0'), open_amt=1.0)
        p1b.door_glow(cr, GDX, 0, GW, GH, 0.9 + 0.1 * math.sin(t * 4))
        # la figura negra entra (de espaldas)
        fk = seg(t, 5.0, 8.2)
        if fk < 1:
            fx = lerp(GDX - 300, GDX + GW / 2, ease(fk))
            astro(cr, fx, 0, 230, COLS['NEGRO'], back=True, fbi=True, walk=(t * 1.6) % 1,
                  alpha=1 - seg(t, 7.6, 8.2))
        # Azul cae y se vuelve bola
        r = 80.0
        k = seg(t, 0.8, 1.6)
        ax = 0.0
        y = lerp(-1200, -r, k * k)
        if t >= 13.4:
            ax, dy, _, _ = hop(t, 13.4, 17.0, 0, GDX + GW / 2, 0.5, 40)
            y = -r + dy
        sq = 0.25 * pulse(t, 1.65, 0.35)
        look = 0.0 if t < 4.8 else 1.0
        al = 1 - seg(t, 16.6, 17.2)
        ground_shadow(cr, ax, 2, r, 0.45 * k * al)
        azul_ball(cr, ax, y, r, look, alpha=al, sx=1 + sq, sy=1 - sq)
        cr.restore()
        say(cr, cam, t, L_LINES, 'AZUL', ax, y - r * 1.4)
        vignette(cr, 0.5)
        fade(cr, 1 - seg(t, 0, 0.6))
        cr.set_source_rgba(1, 0.97, 0.85, seg(t, 17.0, LAB))
        cr.paint()
        return
    # mundo de las cabezas
    cam = cam_kf(t, [(LAB, (0.0, -200.0, 1.3)), (24.0, (0.0, -200.0, 1.0))])
    head_world(cr, t, cam)
    cr.save()
    cam.apply(cr)
    r = 80.0
    k = seg(t, LAB, LAB + 0.6)
    y = lerp(-900, -r, k * k)
    look = keyframes(t, [(LAB + 1.0, -1.0), (LAB + 1.6, 1.0), (LAB + 2.2, 0.0)]) if t > LAB + 1 else 0.0
    ground_shadow(cr, 0, 2, r, 0.45)
    azul_ball(cr, 0, y, r, look)
    cr.restore()
    say(cr, cam, t, L_LINES, 'AZUL', 0, y - r * 1.4)
    vignette(cr, 0.5)
    cr.set_source_rgba(1, 0.97, 0.85, 1 - seg(t, LAB, LAB + 0.6))
    cr.paint()
    cartel(cr, 'Después se encontró con…', seg(t, 22.4, 23.0))
    fade(cr, seg(t, 25.0, 25.6))


def l_sound(au, t0):
    au.drone(t0, LAB, 0.08)
    au.whoosh(t0 + 0.6, 1.0, 3000, 300, 0.3)
    au.thud(t0 + 1.65, 0.6)
    au.sparkle(t0 + 4.0, 5.0, 0.05, 4)
    for i in range(6):
        au.step(t0 + 5.0 + i * 0.5, 0.12)
    au.hit(t0 + 11.4, 0.3, 52)
    for i in range(7):
        au.boing(t0 + 13.4 + i * 0.5, 0.1, 220, 440)
    au.whoosh(t0 + 16.8, 1.2, 300, 3000, 0.3)
    au.thud(t0 + LAB + 0.6, 0.5)
    au.note(t0 + LAB + 1.0, 57, 6.0, 'pad', 0.07)
    au.tension(t0 + 22.4, 3.0, 180, 0.1)


SCENES.append(Scene('laberinto', 25.6, l_draw, l_sound, L_LINES))

# ====================================================================== 4. VUELTA AL PRESENTE
P_LINES = [
    (2.2, 4.0, 'AZUL', '¡¿ROJO?!…', ['exe', '!?']),
    (5.6, 7.2, 'AZUL', '¡¿Cambió de color?!', [['!?'], ['or', '!!']]),
    (12.6, 15.4, 'EXE', 'Matheo… no estamos solos.', [['eye', 'arrow'], ['head', '!']]),
]
TURN = (9.0, 11.6)


def p_draw(cr, t):
    if t >= 18.0:
        cr.set_source_rgb(0.04, 0.035, 0.06)
        cr.paint()
        text(cr, 'CONTINUARÁ…', W / 2, H / 2 - 20, 92, WHITE, alpha=seg(t, 18.6, 19.4))
        al2 = seg(t, 20.0, 20.8)
        text(cr, 'CABEZAS', W / 2, H / 2 + 90, 44, hexc('ff3b47'), alpha=al2)
        text(cr, 'Fin de la Parte 2: «El otro Matheo»', W / 2, H / 2 + 150, 32, hexc('c9c7d9'),
             weight='normal', alpha=al2)
        fade(cr, seg(t, 25.0, 26.0))
        return
    # plano desde atrás de la esfera, del lado de Azul
    cam = cam_kf(t, [(0, (900.0, -200.0, 1.05)), (5.4, (800.0, -200.0, 1.1)), (8.4, (500.0, -200.0, 0.95)),
                     (11.6, (OE + 150, -190.0, 1.5)), (16.0, (OE + 150, -190.0, 1.8))],
                 shake_amt=(6 if 5.6 < t < 6.2 else 0))
    head_world(cr, t, cam)
    cr.save()
    cam.apply(cr)
    k = seg(t, 4.2, 5.6)   # el rojo se escurre (mismo momento, otro ángulo)
    ground_shadow(cr, OM, 2, M_R, 0.45)
    matheo_head(cr, OM, -M_R, M_R, 'surprised' if t < 12 else 'worried', 'o', (1.0, 0.0))
    elook = (0.3, 0.3) if t < TURN[0] else (keyframes(t, [(TURN[0], 0.3), (TURN[1], 1.0)]), 0.0)
    mth = 'talk' if talk(t, P_LINES, 'EXE') is not None else 'flat'
    ground_shadow(cr, OE, 2, OR_R * 0.9, 0.45)
    exe_drain(cr, OE, -OR_R * 0.9, OR_R * 0.9, k, t, mth, elook)
    shaded_ball(cr, OS, -230, 230, hexc('8a86a8'), hexc('5c5878'))
    eyes(cr, OS, -230, 230, 'closed')
    mouth(cr, OS, -230, 230, 'flat')
    # Azul en primer plano, del lado de acá de la esfera
    hide = seg(t, 7.2, 7.6)
    az = OS + 170 - 40 * hide
    jump = -abs(math.sin(seg(t, 5.6, 6.0) * math.pi)) * 40
    azul_ball(cr, az, -80 + jump, 80, -1.0 + hide * 0.5)
    if t >= TURN[1]:
        sx, sy = OS + 260, -220
        text(cr, '!', sx, sy - 40 * pulse(t, TURN[1] + 0.2, 0.5), 80, hexc('ff3b47'), outline=INK,
             alpha=seg(t, TURN[1], TURN[1] + 0.2))
    cr.restore()
    say(cr, cam, t, P_LINES, 'AZUL', az, -200)
    say(cr, cam, t, P_LINES, 'EXE', OE, -2 * OR_R * 0.9 - 15)
    vignette(cr, 0.55)
    fade(cr, 1 - seg(t, 0, 0.6))
    fade(cr, seg(t, 17.0, 18.0))


def p_sound(au, t0):
    au.drone(t0, 18.0, 0.09)
    for i in range(6):
        au.heart(t0 + 0.3 + i * 0.6, 0.12)
    au.hit(t0 + 2.2, 0.3, 52)
    au.whoosh(t0 + 4.2, 1.4, 900, 150, 0.16)
    au.pop(t0 + 7.3, 0.15, 500)
    au.tension(t0 + TURN[0], 3.0, 160, 0.14)
    au.hit(t0 + TURN[1], 0.45, 41)
    au.note(t0 + 12.6, 45, 5.0, 'pad', 0.1)
    au.hit(t0 + 15.6, 0.5, 37)
    for i, n in enumerate((57, 60, 64, 69)):
        au.note(t0 + 18.6 + i * 0.5, n, 1.4, 'musicbox', 0.1)


SCENES.append(Scene('presente', 26.0, p_draw, p_sound, P_LINES))


def main():
    args = sys.argv[1:]
    if args and args[0] == 'preview':
        for p in preview(SCENES, [float(v) for v in args[1].split(',')], args[2]):
            print(p)
        return
    if args and args[0] == 'render':
        out = args[1] if len(args) > 1 else os.path.join(HERE, '..', 'video', 'CABEZAS_parte2B.mp4')
        total, _ = render_episode(SCENES, out)
        print(f'listo: {out} ({total:.1f}s)')
        return
    acc = 0
    for sc in SCENES:
        print(f'{sc.name:14s} {acc:6.1f} -> {acc + sc.dur:6.1f}')
        acc += sc.dur


if __name__ == '__main__':
    main()
