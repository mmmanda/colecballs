"""Miniaturas de CABEZAS (Partes 1, 2 y 3). 1280x720 (se dibuja en 1920x1080 y se escala)."""
import math, os, sys
import cairo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cab import *
from engine import Cam, W, H
import parte1 as p1
import parte1c as p1c
from parte2a import agent_ball, exe_drain
from parte3a import tomi_alien, agent_bald

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'miniaturas')


def glow(cr, x, y, r, col, a=0.6):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], a)
    g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    cr.set_source(g)
    cr.paint()


def title(cr, big, small, col_small):
    text(cr, 'CABEZAS', 330, 100, 100, hexc('ff3b47'), outline=INK)
    for k, ln in enumerate(big.split('\n')):
        cr.save()
        text(cr, ln, W * 0.5, H - 120 + k * 130 - (len(big.split('\n')) - 1) * 130, 150, WHITE, outline=INK)
        cr.restore()
    rrect(cr, W - 430, 50, 380, 90, 24)
    fill_stroke(cr, col_small, 6)
    text(cr, small, W - 240, 95, 52, WHITE, outline=INK)


def vign(cr, a=0.6):
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0, a)
    cr.set_source(g)
    cr.paint()


def save(surf, name):
    os.makedirs(OUT, exist_ok=True)
    small = cairo.ImageSurface(cairo.FORMAT_RGB24, 1280, 720)
    c = cairo.Context(small)
    c.scale(1280 / W, 720 / H)
    c.set_source_surface(surf)
    c.get_source().set_filter(cairo.FILTER_BEST)
    c.paint()
    path = os.path.join(OUT, name)
    small.write_to_png(path)
    print(path)


def mini1():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    cr = cairo.Context(s)
    cam = Cam(0.0, -260.0, 1.0)
    p1.head_world(cr, 3.0, cam)
    cr.set_source_rgba(0.5, 0.0, 0.05, 0.45)
    cr.paint()
    glow(cr, W * 0.5, H * 0.45, 520, (1, 0.1, 0.15), 0.7)
    matheo_head(cr, W * 0.27, H * 0.43, 230, 'surprised', 'scream', (0.6, 0.0))
    exe_head(cr, W * 0.74, H * 0.41, 250, 'grin', (-0.6, 0.0), aura=0.8)
    gem(cr, W * 0.5, H * 0.36, 100, 'red', t=0.3)
    vign(cr)
    title(cr, '¡¿QUIÉN ES ÉL?!', 'PARTE 1', hexc('d01a26'))
    save(s, 'CABEZAS_parte1.png')


def mini2():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    cr = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, W, 0)
    g.add_color_stop_rgb(0, 0.95, 0.78, 0.35)
    g.add_color_stop_rgb(0.5, 0.45, 0.3, 0.12)
    g.add_color_stop_rgb(1, 0.08, 0.06, 0.14)
    cr.set_source(g)
    cr.paint()
    glow(cr, W * 0.24, H * 0.32, 300, (1, 0.3, 0.05), 0.6)
    # izquierda: el otro Matheo humano, ojos ardiendo
    face = face_matheo_h('angry', 'scream', 0.0, (0.0, 0.0), 0.9)
    cr.save()
    cr.translate(W * 0.24, H * 0.86)
    cr.scale(1.45, 1.45)
    human(cr, 0, 0, 470, skin=SKIN, shirt=BLUE, pants=hexc('254a9c'), face=face, shirt_deco=deco_M, arm_r=(2.4,), arm_l=(0.6,))
    gem(cr, 140, -500, 50, 'red', t=0.2)
    cr.restore()
    # derecha: OR, el «pedazo» que quedó
    or_head(cr, W * 0.75, H * 0.42, 230, 'sad', (-0.7, 0.1), glow=0.8)
    text(cr, '=', W * 0.5, H * 0.4, 200, WHITE, outline=INK)
    vign(cr, 0.5)
    title(cr, '¿ÉL ERA YO?', 'PARTE 2', hexc('2f6fe0'))
    save(s, 'CABEZAS_parte2.png')


def mini3():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    cr = cairo.Context(s)
    cam = Cam(0.0, -300.0, 1.0)
    p1.head_world(cr, 5.0, cam)
    cr.set_source_rgba(0.05, 0.25, 0.1, 0.35)
    cr.paint()
    glow(cr, W * 0.7, H * 0.5, 600, (0.3, 1, 0.4), 0.45)
    agent_bald(cr, W * 0.27, H * 0.43, 220, 'scared', 'o', (1.0, 0.0))
    for side in (-1, 1):   # gotitas de sudor
        ellipse(cr, W * 0.27 + side * 250, H * 0.27, 18, 30)
        fill_stroke(cr, hexc('8fd8ff'), 4)
    tomi_alien(cr, W * 0.72, H * 0.45, 230, 'angry', 'o', (-1.0, 0.0), antena=1.0)
    vign(cr, 0.55)
    title(cr, '¡POR TU CULPA!', 'PARTE 3', hexc('2fae3c'))
    save(s, 'CABEZAS_parte3.png')


if __name__ == '__main__':
    mini1()
    mini2()
    mini3()
