"""CABEZAS - Parte 3 «La búsqueda del FBI», tramo A. Empieza y termina en negro (para unir en CapCut).

Uso: python3 parte3a.py | render [salida.mp4] | preview T1,T2,... prefijo
"""
import math, os, sys, random
import cairo
sys.path.insert(0, os.path.dirname(__file__))
from cab import *
from engine import *
import minipiloto as mp
from minipiloto import clamp, seg, ease, ease_out, ease_out_back, lerp, keyframes, pulse, vignette
import parte1 as p1
from parte1 import hop, head_world
import parte1c as p1c
from parte2a import agent_ball, visor

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = []
R = 100.0
SKIN_A = hexc('e8b48c')
ALIEN = hexc('5fd35a')


# ---------------------------------------------------------------- personajes
def agent_bald(cr, x, y, r, eye='normal', mth='flat', look=(0, 0), alpha=1.0, open_amt=1.0, sx=1, sy=1, blink=0.0):
    """El Agente sin traje: cabeza color piel, pelada (sin pupilas)."""
    shaded_ball(cr, x, y, r, SKIN_A, darken(SKIN_A, 0.2), alpha, sx=sx, sy=sy)
    ellipse(cr, x - r * 0.3, y - r * 0.6, r * 0.28, r * 0.1)
    cr.set_source_rgba(1, 1, 1, 0.45 * alpha)
    cr.fill()
    eyes(cr, x, y, r, eye, look, blink=blink, alpha=alpha)
    mouth(cr, x, y, r, mth, look, alpha=alpha, open_amt=open_amt)


def agent_visor_only(cr, x, y, r, alpha=1.0, look=0.0):
    """Etapa intermedia: cabeza piel con el visor gris puesto (parece un solo ojo gris)."""
    shaded_ball(cr, x, y, r, SKIN_A, darken(SKIN_A, 0.2), alpha)
    visor(cr, x, y, r, hexc('8b919c'), alpha, look)
    mouth(cr, x, y + r * 0.12, r * 0.8, 'flat', alpha=alpha)


def tomi_alien(cr, x, y, r, eye='normal', mth='flat', look=(0, 0), alpha=1.0, antena=0.0, t=0.0, open_amt=1.0):
    """Tomi: cíclope verde con antenas. antena 0 = flojas, 1 = firmes. Ojo sin pupila."""
    for s in (-1, 1):
        droop = (1 - antena) * 0.9
        bx, by = x + s * r * 0.4, y - r * 0.85
        ang = -math.pi / 2 + s * (0.35 + droop) + math.sin(t * 3 + s) * 0.06 * (1 - antena)
        L = r * 0.75
        ex, ey = bx + math.cos(ang) * L, by + math.sin(ang) * L
        cr.move_to(bx, by)
        cr.curve_to(bx, by - L * 0.4, ex - math.cos(ang) * L * 0.3, ey, ex, ey)
        cr.set_line_width(r * 0.07)
        setc(cr, INK, alpha)
        cr.stroke()
        circle(cr, ex, ey, r * 0.13)
        fill_stroke(cr, lighten(ALIEN, 0.2), r * 0.05, alpha=alpha)
    shaded_ball(cr, x, y, r, ALIEN, darken(ALIEN, 0.25), alpha)
    lx, ly = look
    ex, ey = x + lx * r * 0.18, y - r * 0.12 + ly * r * 0.1
    if eye == 'closed':
        cr.arc(ex, ey, r * 0.2, 0.2, math.pi - 0.2)
        cr.set_line_width(r * 0.07)
        setc(cr, INK, alpha)
        cr.stroke()
    else:
        hh = {'normal': 0.26, 'surprised': 0.32, 'angry': 0.2, 'sad': 0.22}.get(eye, 0.26)
        ellipse(cr, ex, ey, r * 0.2, r * hh)
        setc(cr, INK, alpha)
        cr.fill()
        ellipse(cr, ex - r * 0.06, ey - r * hh * 0.45, r * 0.05, r * 0.06)
        cr.set_source_rgba(1, 1, 1, alpha)
        cr.fill()
        if eye in ('angry', 'sad'):
            s = 1 if eye == 'angry' else -1
            cr.move_to(ex - r * 0.3, ey - r * 0.38 - s * r * 0.08)
            cr.line_to(ex + r * 0.3, ey - r * 0.38 - s * r * 0.08)
            cr.move_to(ex - r * 0.3, ey - r * 0.38 - s * r * 0.08)
            cr.line_to(ex, ey - r * 0.38 + s * r * 0.08)
            cr.line_to(ex + r * 0.3, ey - r * 0.38 - s * r * 0.08)
            cr.new_path()
            cr.move_to(ex - r * 0.32, ey - r * 0.32 - s * r * 0.1)
            cr.line_to(ex + r * 0.32, ey - r * 0.32 + s * r * 0.1 * 0)
            cr.set_line_width(r * 0.07)
            setc(cr, INK, alpha)
            cr.stroke()
    mouth(cr, x, y + r * 0.08, r, mth, look, alpha=alpha, open_amt=open_amt)


def poof(cr, x, y, r, k):
    if not 0 < k < 1:
        return
    rr = random.Random(7)
    for i in range(10):
        a = i / 10 * 6.28
        d = r * (0.6 + 0.9 * ease_out(k))
        circle(cr, x + math.cos(a) * d, y + math.sin(a) * d, r * 0.35 * (1 - k))
        cr.set_source_rgba(0.95, 0.95, 0.95, 0.9 * (1 - k))
        cr.fill()


def hw_door(cr, x, open_amt, t, glow=1.0):
    door(cr, x, 0, 220, 400, hexc('6b3fa0'), open_amt=open_amt)
    import parte1b as p1b
    p1b.door_glow(cr, x, 0, 220, 400, glow * open_amt)


# ====================================================================== 0. TÍTULO
def s0_draw(cr, t):
    mp.title_card(cr, t, 0.0, 6.0, sub='Parte 3 · «La búsqueda del FBI»')


SCENES.append(Scene('titulo', 6.0, s0_draw, p1.s0_sound))

# ====================================================================== 1. SIN TRAJE
T_LINES = [
    (1.6, 4.0, 'AGENTE', 'Tengo que encontrar a la criatura.', ['head', '-_-']),
]
SUIT_OFF, VISOR_OFF = 6.0, 10.4
TX = 1500.0


def t_draw(cr, t):
    cam = cam_kf(t, [(0, (0.0, -190.0, 1.4)), (5.6, (0.0, -190.0, 1.5)), (12.0, (0.0, -190.0, 1.6)),
                     (14.0, (700.0, -220.0, 0.85)), (20.0, (800.0, -220.0, 0.9))])
    head_world(cr, t, cam)
    cr.save()
    cam.apply(cr)
    op = talk(t, T_LINES, 'AGENTE')
    ground_shadow(cr, 0, 2, R, 0.45)
    if t < SUIT_OFF + 0.25:
        agent_ball(cr, 0, -R, R, keyframes(t, [(4.4, 0.0), (5.0, -1.0), (5.6, 0.0)]) if t > 4.4 else 0.0, open_amt=op)
    elif t < VISOR_OFF + 0.25:
        agent_visor_only(cr, 0, -R, R, look=-0.6 if t > 8.0 else 0.0)
    else:
        lk = (1.0, -0.2) if t > 14.0 else (keyframes(t, [(VISOR_OFF, -0.5), (11.6, 0.5), (12.6, 0.0)]), 0.0)
        agent_bald(cr, 0, -R, R, 'surprised' if t > 15.0 else 'normal', 'flat', lk, blink=pulse(t, 12.8))
    # el traje tirado / el visor tirado
    if t >= SUIT_OFF + 0.25:
        k = seg(t, SUIT_OFF + 0.25, SUIT_OFF + 1.0)
        ellipse(cr, lerp(0, -260, ease(k)), -24 - math.sin(k * math.pi) * 120, 85, 30)
        fill_stroke(cr, hexc('22232b'), 5)
    if t >= VISOR_OFF + 0.25:
        k = seg(t, VISOR_OFF + 0.25, VISOR_OFF + 1.0)
        vx = lerp(0, 220, ease(k))
        cr.save()
        cr.translate(vx, -30 - math.sin(k * math.pi) * 160)
        cr.rotate(k * 4)
        rrect(cr, -60, -22, 120, 44, 18)
        fill_stroke(cr, hexc('8b919c'), 5)
        cr.restore()
    poof(cr, 0, -R, R, seg(t, SUIT_OFF - 0.2, SUIT_OFF + 0.8))
    poof(cr, 0, -R, R * 0.8, seg(t, VISOR_OFF - 0.2, VISOR_OFF + 0.7))
    # a lo lejos: cabeza verde con antenas
    if t > 12.0:
        tomi_alien(cr, TX, -80, 80, 'normal', 'flat', (-0.3, 0.0), t=t)
    cr.restore()
    say(cr, cam, t, T_LINES, 'AGENTE', 0, -2 * R - 15)
    if 15.0 <= t < 17.4:
        sx, sy = cam.to_screen(0, -2 * R - 15)
        speech(cr, sx, sy, ['eye', '?'], seg(t, 15.0, 15.2) * (1 - seg(t, 17.0, 17.4)), pulse(t, 15.0, 0.3))
    vignette(cr, 0.55)
    fade(cr, 1 - seg(t, 0, 0.6))


def t_sound(au, t0):
    au.drone(t0, 20.0, 0.08)
    au.pop(t0 + SUIT_OFF - 0.1, 0.3, 300)
    au.whoosh(t0 + SUIT_OFF, 0.6, 400, 1500, 0.2)
    au.thud(t0 + SUIT_OFF + 1.0, 0.4)
    au.pop(t0 + VISOR_OFF - 0.1, 0.3, 500)
    au.glass(t0 + VISOR_OFF + 1.0, 0.12)
    au.blip(t0 + 15.0, 1200, 0.12)
    au.note(t0 + 14.0, 57, 6.0, 'pad', 0.06)


SCENES.append(Scene('sin_traje', 20.0, t_draw, t_sound, T_LINES))

# ====================================================================== 2. EL ALIEN
A_LINES = [
    (1.0, 4.6, 'AGENTE', 'Vos. ¿Viste a una criatura blanca? Así de grande.', [['eye', '?'], ['head', 'arrow', '?']]),
    (5.4, 6.8, 'ALIEN', 'No sé…', ['...', '-_-']),
    (8.6, 10.4, 'ALIEN', 'Esperá… ¡VOS!', [['eye', '!'], ['angry', '!!']]),
]
AX, BX = -200.0, 200.0


def a_draw(cr, t):
    cam = cam_kf(t, [(0, (0.0, -190.0, 1.25)), (5.0, (0.0, -190.0, 1.3)), (7.0, (BX, -190.0, 1.8)),
                     (8.6, (BX, -190.0, 2.1)), (10.4, (0.0, -190.0, 1.3)), (13.0, (0.0, -190.0, 1.4))],
                 shake_amt=(10 if 9.0 < t < 9.8 else 0))
    head_world(cr, t, cam)
    cr.save()
    cam.apply(cr)
    op = talk(t, A_LINES, 'AGENTE')
    arms = 0.0
    ag_eye = 'normal' if t < 9.0 else 'scared'
    ground_shadow(cr, AX, 2, R, 0.45)
    agent_bald(cr, AX, -R, R, ag_eye, 'talk' if op is not None else ('o' if t > 9 else 'flat'), (1.0, 0.0),
               open_amt=op if op is not None else 1.0)
    # «así de grande»: dos manitos
    if 3.0 < t < 4.8:
        k = seg(t, 3.0, 3.4) * (1 - seg(t, 4.4, 4.8))
        for s in (-1, 1):
            circle(cr, AX + s * (R + 40 * k), -R * 1.5, 22 * k)
            fill_stroke(cr, SKIN_A, 4)
    opa = talk(t, A_LINES, 'ALIEN')
    eye = 'normal'
    look = (-1.0, 0.0)
    if 6.8 <= t < 8.6:
        eye, look = 'surprised', (-1.0, -0.2)
    if t >= 8.6:
        eye = 'angry'
    mth = 'talk' if opa is not None else ('flat' if t < 8.6 else 'angry')
    lean = -40 * ease(seg(t, 7.0, 8.4)) * (1 - seg(t, 10.4, 11.0))
    ground_shadow(cr, BX, 2, R * 0.95, 0.45)
    tomi_alien(cr, BX + lean, -R * 0.95, R * 0.95, eye, mth if mth != 'angry' else 'o', look, t=t,
               open_amt=opa if opa is not None else 1.0)
    cr.restore()
    say(cr, cam, t, A_LINES, 'AGENTE', AX, -2 * R - 15)
    say(cr, cam, t, A_LINES, 'ALIEN', BX + lean, -2 * R - 60)
    vignette(cr, 0.55)
    fade(cr, 1 - seg(t, 0, 0.5))
    # funde al recuerdo
    cr.set_source_rgba(0.9, 0.85, 0.75, seg(t, 11.6, 13.0))
    cr.paint()


def a_sound(au, t0):
    au.drone(t0, 13.0, 0.08)
    au.blip(t0 + 7.0, 900, 0.1)
    au.tension(t0 + 7.0, 1.8, 200, 0.12)
    au.hit(t0 + 9.0, 0.45, 44)
    au.sparkle(t0 + 11.4, 1.8, 0.05, 6)


SCENES.append(Scene('alien', 13.0, a_draw, a_sound, A_LINES))

# ====================================================================== 3. FLASHBACK DE TOMI
F_LINES = [
    (0.8, 4.6, 'TOMI (off)', 'Desde que Matheo desapareció, me quedé con su celu.', [['matheo_h', 'no'], ['phone', ':(']]),
    (7.6, 11.4, 'TOMI (off)', 'Vos me llevaste como testigo. Me metiste en una cápsula.', [['head', 'arrow'], ['!', ':(']]),
    (15.0, 18.4, 'TOMI (off)', 'Cuando la base tembló, la cápsula se cayó y se rompió.', [['boom'], ['broken', '!!']]),
    (21.6, 25.0, 'TOMI (off)', 'Ese líquido me hizo crecer antenas.', ['0-0', '!?']),
    (26.6, 29.8, 'TOMI (off)', 'La puerta estaba abierta… y crucé.', ['door', 'arrow']),
]
P1, P2, P3, P4 = 7.0, 14.4, 21.0, 26.0
TOMI_H = 380


def tomi_antenas(cr, x, feet, h, k, t):
    """Antenitas sobre la cabeza del Tomi humano."""
    if k <= 0:
        return
    r = h * 0.24
    hy = feet - h + r
    for s in (-1, 1):
        bx, by = x + s * r * 0.35, hy - r * 0.9
        ex, ey = bx + s * r * 0.4 * k, by - r * 0.8 * k
        cr.move_to(bx, by)
        cr.line_to(ex, ey)
        cr.set_line_width(5)
        setc(cr, INK)
        cr.stroke()
        circle(cr, ex, ey, 10 * k)
        fill_stroke(cr, ALIEN, 3)


def sepia(cr, a=0.35):
    cr.set_source_rgba(0.45, 0.32, 0.15, a)
    cr.paint()


def f_draw(cr, t):
    if t < P1:
        # Tomi solo, triste, con el celu de Matheo
        cam = Cam(0.0, -260.0, 1.2 + 0.03 * t)
        p1c.room_bg(cr, t, cam)
        cr.save()
        cam.apply(cr)
        tomi_human(cr, 0, 0, TOMI_H, face=face_tomi('sad', 'sad', (0.3, 0.5)), phone=True, arm_r=(0.9,), facing=1)
        cr.restore()
    elif t < P2:
        # el Agente se lo lleva; cápsula en la Sala 8
        cam = cam_kf(t, [(P1, (0.0, -330.0, 0.85)), (P2, (100.0, -330.0, 0.95))])
        p1c.lab_bg(cr, t, cam)
        cr.save()
        cam.apply(cr)
        inside = None
        if t > P1 + 3.2:
            def inside(c):
                tomi_human(c, 0, -80, TOMI_H, face=face_tomi('closed', 'sad'), arm_r=(0.3,), arm_l=(0.3,))
        lvl = seg(t, P1 + 3.4, P1 + 5.4)
        p1c.capsule(cr, 0, t, lvl, inside=inside)
        if t <= P1 + 3.2:
            k = ease(seg(t, P1, P1 + 3.0))
            tomi_human(cr, lerp(-900, -60, k), 0, TOMI_H, face=face_tomi('scared', 'o', (1.0, 0.0)),
                       walk=(t * 1.6) % 1 if k < 1 else 0, arm_r=(0.4,), facing=1)
            p1c.agente(cr, lerp(-1150, -300, k), 0, p1c.AG_H, arm_r=(1.3,), facing=1, walk=(t * 1.6) % 1 if k < 1 else 0)
        else:
            p1c.agente(cr, lerp(-300, -600, seg(t, P1 + 3.4, P1 + 6.0)), 0, p1c.AG_H, facing=-1,
                       walk=(t * 1.6) % 1 if t < P1 + 6.0 else 0)
        rrect(cr, 260, -720, 200, 90, 10)
        fill_stroke(cr, hexc('e8e4d8'), 5)
        text(cr, 'SALA 8', 360, -675, 40, INK)
        cr.restore()
    elif t < P3:
        # temblor: la cápsula cae y se rompe
        sh = 14 if t < P2 + 3.6 else 0
        cam = cam_kf(t, [(P2, (0.0, -330.0, 0.95)), (P3, (0.0, -300.0, 1.0))], shake_amt=sh)
        p1c.lab_bg(cr, t, cam)
        cr.save()
        cam.apply(cr)
        tip = ease(seg(t, P2 + 1.2, P2 + 2.4))
        broken = seg(t, P2 + 2.3, P2 + 2.6)
        if broken < 1:
            cr.save()
            cr.translate(150, 0)
            cr.rotate(tip * 1.45)
            cr.translate(-150, 0)

            def inside(c):
                tomi_human(c, 0, -80, TOMI_H, face=face_tomi('scared', 'o'), arm_r=(1.2,), arm_l=(1.2,))
            p1c.capsule(cr, 0, t, 1.0, broken=broken, inside=inside)
            cr.restore()
        else:
            p1c.puddle(cr, 300, 0, 380, 40)
            rr = random.Random(4)
            for i in range(14):
                x = 300 + rr.uniform(-350, 350)
                cr.move_to(x, -6)
                cr.rel_line_to(rr.uniform(10, 30), -rr.uniform(10, 30))
                cr.rel_line_to(rr.uniform(10, 30), rr.uniform(5, 25))
                cr.close_path()
                cr.set_source_rgba(0.8, 1, 0.9, 0.7)
                cr.fill()
            up = ease(seg(t, P2 + 3.6, P2 + 5.0))
            tomi_human(cr, 380, 0, TOMI_H * lerp(0.55, 1.0, up), face=face_tomi('closed' if up < 0.5 else 'sad', 'sad'),
                       arm_r=(0.4,), facing=-1)
        cr.restore()
        fl = pulse(t, P2 + 2.4, 0.35)
        if fl:
            cr.set_source_rgba(1, 1, 1, fl)
            cr.paint()
    elif t < P4:
        # le crecen antenas
        cam = Cam(380.0, -330.0, 1.6)
        p1c.lab_bg(cr, t, cam)
        cr.save()
        cam.apply(cr)
        p1c.puddle(cr, 300, 0, 380, 40)
        k = ease_out_back(seg(t, P3 + 1.0, P3 + 2.4))
        tomi_human(cr, 380, 0, TOMI_H, face=face_tomi('surprised' if t > P3 + 1.4 else 'sad', 'o', (0.0, -0.6)),
                   arm_r=(0.4,), facing=0)
        tomi_antenas(cr, 380, 0, TOMI_H, k, t)
        cr.restore()
    else:
        # cruza la «D»
        cam = cam_kf(t, [(P4, (-200.0, -330.0, 0.9)), (32.0, (-450.0, -330.0, 1.0))])
        p1c.lab_bg(cr, t, cam, door_d=1.0, door_d_draw=1.0)
        cr.save()
        cam.apply(cr)
        k = ease(seg(t, P4 + 0.4, P4 + 4.2))
        x = lerp(200, p1c.DD_X + 120, k)
        al = 1 - seg(t, P4 + 3.8, P4 + 4.4)
        tomi_human(cr, x, 0, TOMI_H, face=face_tomi('sad', 'flat', (-1.0, 0.0)), walk=(t * 1.6) % 1 if k < 1 else 0,
                   arm_r=(0.4,), facing=-1, alpha=al)
        if al > 0:
            cr.push_group()
            tomi_antenas(cr, x, 0, TOMI_H, 1.0, t)
            cr.pop_group_to_source()
            cr.paint_with_alpha(al)
        cr.restore()
    sepia(cr)
    say(cr, None, t, F_LINES, 'TOMI (off)', W * 0.5, 150)
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.8)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0.15, 0.1, 0.05, 0.7)
    cr.set_source(g)
    cr.paint()
    for cut in (P1, P2, P3, P4):
        f = pulse(t, cut, 0.3)
        if f:
            cr.set_source_rgba(0.9, 0.85, 0.75, f)
            cr.paint()
    cr.set_source_rgba(0.9, 0.85, 0.75, 1 - seg(t, 0, 0.8))
    cr.paint()
    cr.set_source_rgba(1, 1, 1, seg(t, 31.0, 32.0))
    cr.paint()


def f_sound(au, t0):
    au.note(t0, 57, 7.0, 'pad', 0.08)
    for i, n in enumerate((64, 62, 60, 62, 64, 64)):
        au.note(t0 + 0.8 + i * 1.0, n, 1.1, 'musicbox', 0.07)
    for i in range(6):
        au.step(t0 + P1 + i * 0.5, 0.12)
    au.creak(t0 + P1 + 3.2, 0.5, 0.15)
    au.whoosh(t0 + P1 + 3.4, 2.0, 200, 900, 0.1)
    au.rumble(t0 + P2, 3.6, 0.35, 0.3)
    au.glass(t0 + P2 + 2.4, 0.5)
    au.hit(t0 + P2 + 2.4, 0.4, 44)
    au.sparkle(t0 + P3 + 1.0, 1.6, 0.06, 3)
    au.boing(t0 + P3 + 1.2, 0.2, 300, 700)
    for i in range(7):
        au.step(t0 + P4 + 0.4 + i * 0.5, 0.12)
    au.whoosh(t0 + P4 + 3.8, 1.0, 300, 3000, 0.3)
    au.sparkle(t0 + 30.0, 2.0, 0.05, 2)


SCENES.append(Scene('flashback_tomi', 32.0, f_draw, f_sound, F_LINES))

# ====================================================================== 4. ¡POR TU CULPA!
C_LINES = [
    (1.2, 3.6, 'TOMI', '¡Por tu culpa soy ESTO!', [['angry', 'arrow', 'head'], ['>:(', '!!']]),
]
RESUIT = 6.4
DOORX = -900.0


def c_draw(cr, t):
    cam = cam_kf(t, [(0, (0.0, -190.0, 1.4)), (1.2, (BX, -200.0, 1.9)), (4.0, (BX, -200.0, 2.0)),
                     (5.0, (0.0, -190.0, 1.3)), (8.0, (-300.0, -200.0, 1.0)), (14.0, (-600.0, -220.0, 0.95))],
                 shake_amt=(12 if 1.2 < t < 3.0 else 0))
    head_world(cr, t, cam)
    cr.save()
    cam.apply(cr)
    hw_door(cr, DOORX, ease(seg(t, 7.4, 8.0)) * (1 - seg(t, 11.8, 12.3)), t)
    op = talk(t, C_LINES, 'TOMI')
    ant = ease_out_back(seg(t, 3.6, 4.2))
    ground_shadow(cr, BX, 2, R * 0.95, 0.45)
    tomi_alien(cr, BX, -R * 0.95 - abs(math.sin(t * 12)) * 10 * seg(t, 1.2, 1.4) * (1 - seg(t, 3.6, 3.8)),
               R * 0.95, 'angry', 'talk' if op is not None else 'flat', (-1.0, 0.0), t=t, antena=ant,
               open_amt=op if op is not None else 1.0)
    # el Agente
    ground_shadow(cr, AX if t < 8 else lerp(AX, DOORX + 110, ease(seg(t, 8.0, 11.2))), 2, R, 0.45)
    if t < 8.0:
        if t < RESUIT + 0.2:
            agent_bald(cr, AX, -R, R, 'scared', 'o', (1.0, 0.0))
        else:
            agent_ball(cr, AX, -R, R, 1.0)
        poof(cr, AX, -R, R, seg(t, RESUIT - 0.2, RESUIT + 0.8))
    else:
        x, dy, sx_, sy_ = hop(t, 8.0, 11.2, AX, DOORX + 110, 0.3, 50)
        al = 1 - seg(t, 10.8, 11.3)
        agent_ball(cr, x, -R + dy, R, -1.0, alpha=al, sx=sx_, sy=sy_)
        sweat_x = x + R * 0.8
    cr.restore()
    say(cr, cam, t, C_LINES, 'TOMI', BX, -2 * R - 60)
    if 4.4 <= t < 6.2:
        sx, sy = cam.to_screen(AX, -2 * R - 15)
        speech(cr, sx, sy, ['sweat', '0∆0'], seg(t, 4.4, 4.6) * (1 - seg(t, 5.9, 6.2)), pulse(t, 4.4, 0.3))
    vignette(cr, 0.55)
    cr.set_source_rgba(1, 1, 1, 1 - seg(t, 0, 0.5))
    cr.paint()
    fade(cr, seg(t, 13.0, 14.0))


def c_sound(au, t0):
    au.hit(t0 + 1.2, 0.5, 41)
    au.roar(t0 + 1.2, 1.6, 0.18)
    au.boing(t0 + 3.7, 0.3, 500, 1200)
    au.tension(t0 + 4.2, 2.2, 200, 0.12)
    au.pop(t0 + RESUIT - 0.1, 0.3, 300)
    au.creak(t0 + 7.4, 0.5, 0.2)
    for i in range(7):
        au.boing(t0 + 8.0 + i * 0.32, 0.12, 250, 500)
    au.whoosh(t0 + 10.9, 0.8, 300, 3000, 0.25)
    au.door_slam(t0 + 12.1, 0.5)
    au.drone(t0 + 12.0, 2.0, 0.06)


SCENES.append(Scene('por_tu_culpa', 14.0, c_draw, c_sound, C_LINES))


def main():
    args = sys.argv[1:]
    if args and args[0] == 'preview':
        for p in preview(SCENES, [float(v) for v in args[1].split(',')], args[2]):
            print(p)
        return
    if args and args[0] == 'render':
        out = args[1] if len(args) > 1 else os.path.join(HERE, '..', 'video', 'CABEZAS_parte3A.mp4')
        total, _ = render_episode(SCENES, out)
        print(f'listo: {out} ({total:.1f}s)')
        return
    acc = 0
    for sc in SCENES:
        print(f'{sc.name:14s} {acc:6.1f} -> {acc + sc.dur:6.1f}')
        acc += sc.dur


if __name__ == '__main__':
    main()
