"""Miniatura de «El Nuevo Mundo» (1280x720, se dibuja en 1920x1080)."""
import math, os, sys
import cairo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mundo as M
from mundo import W, H, cball, FLAGS, tierra, top_hat, draw_world
from nm4 import FINAL_OWNER
from cab import hexc, text, INK, WHITE
from engine import Cam

LANG = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in ('EN', 'PT') else None
s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
cr = cairo.Context(s)
draw_world(cr, Cam(200.0, 60.0, 0.5), owner=FINAL_OWNER)
cr.set_source_rgba(0.02, 0.03, 0.1, 0.45)
cr.paint()
g = cairo.RadialGradient(W * 0.33, H * 0.55, 0, W * 0.33, H * 0.55, 520)
g.add_color_stop_rgba(0, 0, 1, 0.8, 0.55)
g.add_color_stop_rgba(1, 0, 1, 0.8, 0)
cr.set_source(g)
cr.paint()
# México gigante, enojado, atrás a la derecha
cball(cr, W * 0.78, H * 0.52, 330, FLAGS['MÉXICO'], 'wide', (-1.0, 0.2), -0.4)
# MM Manda con la galera y la varita
x, y, r = W * 0.33, H * 0.58, 230
cball(cr, x, y, r, FLAGS['MM MANDA'], 'smug', (1.0, -0.2), 0.3)
top_hat(cr, x + 10, y - r * 1.15, r * 0.85, rot=-0.15)
x0, y0 = x + r * 0.85, y - r * 0.1
x1, y1 = x0 + r * 0.9, y0 - r * 0.9
cr.move_to(x0, y0); cr.line_to(x1, y1)
cr.set_line_cap(1); cr.set_line_width(26); cr.set_source_rgb(0.08, 0.08, 0.1); cr.stroke()
cr.arc(x1, y1, 16, 0, math.tau); cr.set_source_rgb(1, 1, 1); cr.fill()
for k in range(9):
    a = k / 9 * math.tau
    text(cr, '✦', x1 + math.cos(a) * 90, y1 + math.sin(a) * 90, 60, hexc('00f0c0'), outline=INK)
# la Tierra sin galera, preocupada, arriba a la izquierda
tierra(cr, 150, 170, 110, 'wide', (1.0, 0.4), hat=False)
text(cr, '?!', 300, 90, 110, hexc('ffd23a'), outline=INK)
# título
text(cr, 'COUNTRYBALLS MANDÍSTICO', W * 0.5, 70, 64, hexc('00f0c0'), outline=INK)
text(cr, 'ABRACADABRA!' if LANG else '¡ABRACADABRA!', W * 0.5, H - 110, 150, WHITE, outline=INK)
if LANG:
    text(cr, {'EN': 'THE NEW WORLD', 'PT': 'O NOVO MUNDO'}[LANG], W * 0.5, 150, 56, hexc('ffd23a'), outline=INK)
ALT = len(sys.argv) > 1 and sys.argv[1] == 'A'
LANG = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in ('EN', 'PT') else None
if ALT:
    from cab import rrect, fill_stroke
    cr.save(); cr.translate(W - 340, 190); cr.rotate(0.12)
    rrect(cr, -250, -55, 500, 110, 22); fill_stroke(cr, hexc('e8262f'), 7)
    text(cr, 'VERSIÓN ALTERNATIVA', 0, 0, 44, WHITE, outline=INK)
    cr.restore()
    for (n, bx, by, word) in (('ALEMANIA', 110, 470, 'Nein!'), ('INGLATERRA', 110, 700, 'Oi!'), ('EE. UU.', 1810, 760, 'Yawn…')):
        cball(cr, bx, by, 80, FLAGS[n], 'smug' if n != 'ALEMANIA' else 'angry', (0.5 if bx < W / 2 else -0.5, 0), 0)
        tx = bx + (150 if bx < W / 2 else -150)
        rrect(cr, tx - 95, by - 150, 190, 70, 30); fill_stroke(cr, WHITE, 5)
        text(cr, word, tx, by - 115, 40, INK)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'miniaturas')
os.makedirs(out, exist_ok=True)
small = cairo.ImageSurface(cairo.FORMAT_RGB24, 1280, 720)
c = cairo.Context(small)
c.scale(1280 / W, 720 / H)
c.set_source_surface(s)
c.get_source().set_filter(cairo.FILTER_BEST)
c.paint()
small.write_to_png(os.path.join(out, 'EL_NUEVO_MUNDO_A.png' if ALT else (f'EL_NUEVO_MUNDO_{LANG}.png' if LANG else 'EL_NUEVO_MUNDO.png')))
