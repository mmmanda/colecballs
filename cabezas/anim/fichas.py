"""Genera las fichas de diseño de personajes (1920x1080 cada una)."""
import math, os, sys
import cairo
sys.path.insert(0, os.path.dirname(__file__))
from cab import *

OUT = os.path.join(os.path.dirname(__file__), '..', 'diseno')
REF = os.path.join(os.path.dirname(__file__), '..', 'referencias', 'frames')
os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080


def card(name, subtitle, ref_list, notes, draw, fname, palette):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(surf)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.13, 0.12, 0.19)
    g.add_color_stop_rgb(1, 0.07, 0.07, 0.1)
    cr.set_source(g)
    cr.paint()
    # panel de dibujo
    rrect(cr, 380, 150, 1500, 700, 30)
    cr.set_source_rgba(1, 1, 1, 0.05)
    cr.fill()
    text(cr, 'CABEZAS', 60, 80, 34, hexc('ff4b55'), align='left')
    text(cr, '· Diseño de personajes', 250, 80, 26, hexc('9a98ad'), align='left', weight='normal')
    text(cr, name, 60, 135, 44, WHITE, align='left')
    ext = text(cr, subtitle, 60 + 0, 135, 1, WHITE, align='left')  # medir no hace falta
    text(cr, subtitle, 1880, 80, 24, hexc('c9c7d9'), align='right', weight='normal')
    # referencias originales
    text(cr, 'Original', 60, 185, 22, hexc('ffcf4a'), align='left')
    y = 200
    for rf in ref_list:
        p = os.path.join(REF, rf)
        img = cairo.ImageSurface.create_from_png(p)
        sc = 290 / img.get_width()
        hh = img.get_height() * sc
        if y + hh > 860:
            break
        cr.save()
        cr.translate(60, y)
        cr.scale(sc, sc)
        cr.set_source_surface(img, 0, 0)
        cr.get_source().set_filter(cairo.FILTER_NEAREST)
        cr.paint()
        cr.restore()
        rrect(cr, 60, y, 290, hh, 4)
        cr.set_line_width(2)
        cr.set_source_rgba(1, 1, 1, 0.2)
        cr.stroke()
        y += hh + 14
    # dibujo nuevo
    cr.save()
    draw(cr)
    cr.restore()
    # paleta
    px = 380
    for nm, c in palette:
        rrect(cr, px, 875, 46, 46, 10)
        fill_stroke(cr, c, 3)
        text(cr, nm, px + 56, 905, 18, hexc('c9c7d9'), align='left', weight='normal')
        px += 56 + len(nm) * 10 + 34
    # notas
    yy = 960
    for ln in notes:
        text(cr, ln, 380, yy, 22, hexc('e8e6f2'), align='left', weight='normal')
        yy += 32
    surf.write_to_png(os.path.join(OUT, fname))


def label(cr, s, x, y):
    text(cr, s, x, y, 22, hexc('ffcf4a'))


# ------------------------------------------------------------------ MATHEO
def d_matheo(cr):
    ground_shadow(cr, 540, 470, 110)
    matheo_head(cr, 540, 360, 110, 'normal', 'sad', look=(0.1, 0))
    label(cr, 'Normal', 540, 520)
    ground_shadow(cr, 820, 470, 110)
    matheo_head(cr, 820, 360, 110, 'scared', 'scream', sweating=True)
    label(cr, 'Asustado / gritando', 820, 520)
    ground_shadow(cr, 1100, 470, 110)
    matheo_head(cr, 1100, 360, 110, 'angry', 'scream', anger=0.9, open_amt=0.8)
    label(cr, 'Enojado (se pone rojo)', 1100, 520)
    ground_shadow(cr, 1380, 470, 110)
    matheo_head(cr, 1380, 360, 110, 'angry', 'sad', look=(-0.3, 0), bumped=True)
    label(cr, 'Con chichón', 1380, 520)
    # humano
    matheo_human(cr, 1680, 800, 430, face=face_matheo_h('normal', 'smile'), arm_r=(0.5,), phone=True)
    label(cr, 'Humano (prólogo)', 1680, 840)
    matheo_head(cr, 700, 700, 80, 'surprised', 'o', look=(0.3, 0))
    matheo_head(cr, 920, 700, 80, 'happy', 'smile')
    matheo_head(cr, 1140, 700, 80, 'closed', 'scream', open_amt=0.5)
    matheo_head(cr, 1360, 700, 80, 'irritated', 'wavy', which='both')
    label(cr, 'Sorpresa · Alegría · Desmayado · Ojo irritado', 1030, 830)


card('MATHEO', 'Protagonista · 10 años', ['r01.png', 'r00.png', 'r03.png'],
     ['Blanco puro (no color piel): es el único que llegó «incompleto», sin su rabia.',
      'Ojos negros redondeados con brillo; boca roja fina. Al enojarse se tiñe de rojo desde abajo.'],
     d_matheo, '01_matheo.png',
     [('Blanco', WHITE), ('Contorno', INK), ('Boca', MOUTH), ('Remera', BLUE), ('Piel (humano)', SKIN)])


# ------------------------------------------------------------------ OR / EXE
def d_or(cr):
    ground_shadow(cr, 560, 520, 130)
    or_head(cr, 560, 390, 130, 'smirk', look=(0.25, 0), arm=(760, 300), glow=1)
    gem(cr, 790, 270, 55, 'green', t=0.3)
    label(cr, 'OR con la Gema Verde', 600, 580)
    ground_shadow(cr, 1000, 520, 110)
    or_head(cr, 1000, 410, 110, 'scream', look=(-0.3, 0), glow=0.3, open_amt=0.8)
    label(cr, 'Asustado («¡Chau!»)', 1000, 580)
    # Exe
    ground_shadow(cr, 1310, 520, 120)
    exe_head(cr, 1310, 400, 120, 'grin', look=(0.1, 0), aura=1, arm=(1470, 300))
    label(cr, 'EXE (visible)', 1330, 580)
    ground_shadow(cr, 1650, 520, 110, alpha=0.15)
    exe_head(cr, 1650, 410, 110, 'smirk', look=(-0.2, 0), invisible=1, arm=(1520, 300))
    label(cr, 'EXE invisible', 1650, 580)
    # transformación
    for i, t in enumerate((0.0, 0.33, 0.66, 1.0)):
        x = 640 + i * 230
        if t < 0.5:
            or_head(cr, x, 730, 70, 'scream' if t else 'smirk', glow=t * 2)
            cr.save()
            circle(cr, x, 730, 70)
            cr.clip()
            cr.set_source_rgba(0.9, 0.1, 0.15, t * 1.6)
            cr.paint()
            cr.restore()
        else:
            exe_head(cr, x, 730, 70, 'grin' if t == 1 else 'scream', aura=t)
        if i < 3:
            text(cr, '→', x + 115, 742, 40, hexc('ff4b55'))
    label(cr, 'Transformación: OR → EXE', 985, 835)


card('OR → EXE', 'La rabia de Matheo, separada de él', ['r05.png', 'r07.png', 'r09.png'],
     ['OR: igual a Matheo pero con ojos rojos puntiagudos, grietas rojas y un brazo con mano.',
      'EXE: rojo entero, ojos negros afilados. Invisible a voluntad (se ve salmón y apagado).'],
     d_or, '02_or_exe.png',
     [('Ojo OR', RED), ('Exe', RED), ('Exe sombra', RED_SH), ('Invisible', SALMON), ('Ojo inv.', GREY)])


# ------------------------------------------------------------------ ABUELA
def d_abuela(cr):
    abuela_human(cr, 540, 800, 470, face=face_abuela_h('open', open_amt=0.8), arm_l=(0.9,), arm_r=(0.5,))
    label(cr, 'Humana', 540, 840)
    ground_shadow(cr, 860, 520, 115)
    abuela_head(cr, 860, 400, 115, 'scream', clothes='raw', open_amt=0.7)
    label(cr, 'Recién llegada', 860, 590)
    ground_shadow(cr, 1160, 520, 115)
    abuela_head(cr, 1160, 400, 115, 'smile', clothes='color')
    label(cr, 'Ropa azul y marrón', 1160, 590)
    abuela_head(cr, 1460, 400, 115, 'sad', clothes='color', alpha=0.45)
    label(cr, 'Borrándose', 1460, 590)
    abuela_head(cr, 1700, 400, 115, 'sad', parts=('pupil', 'mouth'))
    # borrado progresivo
    for i, parts in enumerate((('ball', 'eyes', 'mouth', 'hair'), ('eyes', 'mouth', 'hair'), ('eye1', 'mouth'), ('pupil', 'mouth'))):
        abuela_head(cr, 900 + i * 200, 740, 70, 'sad', clothes='color', parts=parts)
    label(cr, 'Secuencia de desaparición', 1200, 835)


card('LA ABUELA', '«Abu» · la abuela de Matheo', ['r10.png', 'r11.png', 'r12.png'],
     ['Ojos marrones con contorno marcado y anteojos finos de señora. Pelo negro con rodetes.',
      'Al llegar, su ropa se vuelve bandas blancas y negras; después, azul y marrón.'],
     d_abuela, '03_abuela.png',
     [('Piel', SKIN), ('Pelo', HAIR), ('Ojos', EYE_BROWN), ('Camisa', BLUE), ('Pantalón', BROWN)])


# ------------------------------------------------------------------ TOMI y RAMIRO
def d_tomi(cr):
    tomi_human(cr, 560, 800, 400, face=face_tomi('normal', 'smile'), arm_r=(0.6,), phone=True, facing=1)
    label(cr, 'Tomi (prólogo)', 560, 840)
    tomi_human(cr, 820, 800, 400, face=face_tomi('happy', 'open'), arm_r=(2.6,), arm_l=(0.3,), facing=1)
    label(cr, '«¡Porfiii!»', 820, 840)
    ramiro_human(cr, 1120, 800, 520, face=face_ramiro('normal', 'smile'), arm_r=(0.3,), facing=1)
    label(cr, 'Ramiro', 1120, 840)
    ramiro_human(cr, 1400, 800, 520, face=face_ramiro('bang', 'sad'), arm_l=(2.5,), arm_r=(2.5,), facing=-1)
    label(cr, 'Asustado (ojos «!»)', 1400, 840)
    # taxi
    x0, y0, k = 1560, 560, 0.62
    cr.save()
    cr.translate(x0, y0)
    cr.scale(k, k)
    rrect(cr, 0, -120, 480, 140, 50)
    fill_stroke(cr, GOLD, 6)
    rrect(cr, 70, -210, 300, 110, 45)
    fill_stroke(cr, GOLD, 6)
    rrect(cr, 100, -190, 110, 80, 18)
    fill_stroke(cr, hexc('9fe3ff'), 4)
    rrect(cr, 230, -190, 110, 80, 18)
    fill_stroke(cr, hexc('9fe3ff'), 4)
    cr.save()
    rrect(cr, 230, -190, 110, 80, 18)
    cr.clip()
    shaded_ball(cr, 285, -120, 40, hexc('e9b98f'), hexc('c98f62'))
    eyes(cr, 285, -120, 40, 'happy')
    mouth(cr, 285, -120, 40, 'open')
    cr.restore()
    rrect(cr, 190, -240, 70, 30, 6)
    fill_stroke(cr, WHITE, 4)
    text(cr, 'TAXI', 225, -217, 18, INK)
    for wx in (100, 380):
        circle(cr, wx, 20, 45)
        fill_stroke(cr, hexc('3a3a44'), 6)
        circle(cr, wx, 20, 18)
        fill_stroke(cr, GREY, 4)
    cr.restore()
    label(cr, 'El taxi de Ramiro', 1710, 640)


card('TOMI y RAMIRO', 'El primo · El vecino', ['r17.png', 'r14.png', 'r16.png'],
     ['TOMI (primo): solo en el prólogo; le pide el celu a Matheo. Volverá más adelante.',
      'RAMIRO (vecino, nombre provisional): vuelve en taxi a casa y la ola lo deja atrapado en el Laberinto.'],
     d_tomi, '04_tomi_ramiro.png',
     [('Tomi', hexc('eebd93')), ('Ramiro', hexc('e9b98f')), ('Campera', BLACK), ('Taxi', GOLD)])


# ------------------------------------------------------------------ AGENTE
def d_agente(cr):
    agente(cr, 640, 820, 560, arm_r=(0.5,), arm_l=(0.2,))
    label(cr, 'Con casco', 640, 850)
    agente(cr, 1000, 820, 560, arm_r=(0.9,), arm_l=(0.15,), cup=True)
    label(cr, 'De guardia (con café)', 1000, 850)
    # esponja
    cr.set_line_width(5)
    setc(cr, INK)
    cr.move_to(1420, 160)
    cr.line_to(1420, 360)
    cr.stroke()
    rrect(cr, 1350, 360, 140, 90, 16)
    fill_stroke(cr, hexc('ffe14a'), 6)
    rrect(cr, 1350, 420, 140, 30, 10)
    fill_stroke(cr, hexc('39c95a'), 5)
    for i in range(5):
        circle(cr, 1375 + i * 22, 385 + (i % 2) * 14, 6)
        cr.set_source_rgba(0.85, 0.7, 0.1, 1)
        cr.fill()
    label(cr, 'La esponja del techo', 1420, 500)
    door(cr, 1600, 800, 200, 330, hexc('6c7280'))
    rrect(cr, 1640, 410, 120, 50, 8)
    fill_stroke(cr, GOLD, 4)
    text(cr, '⚠', 1700, 450, 40, INK)
    label(cr, 'Puerta Área 51', 1700, 850)


card('EL AGENTE', 'Agente del Área 51', ['r18.png', 'r19.png'],
     ['Traje negro y casco gris con visor. Es el mismo que atrapa a Matheo y luego vigila la cápsula.',
      'Personaje cómico: siempre tranquilo, con un café en la mano.'],
     d_agente, '05_agente.png',
     [('Traje', BLACK), ('Casco', hexc('8b919c')), ('Placa', GOLD)])


# ------------------------------------------------------------------ OBJETOS
def d_obj(cr):
    gem(cr, 520, 330, 80, 'green', t=0.2)
    label(cr, 'Gema Verde (cáscara)', 520, 470)
    gem(cr, 820, 330, 80, 'red', t=0.5)
    label(cr, 'Gema Roja', 820, 470)
    star(cr, 1100, 330, 100, rot=0.2)
    label(cr, 'Estrella (antes del tsunami)', 1100, 470)
    door(cr, 1300, 500, 170, 300, BROWN, '62\nP20', font_size=44)
    label(cr, 'Puerta 62 P20', 1385, 540)
    door(cr, 1560, 500, 170, 300, hexc('7a3fb0'), 'D', font_size=80)
    label(cr, 'Puerta D', 1645, 540)
    # Laberinto (mini)
    cr.save()
    rrect(cr, 440, 590, 1360, 230, 20)
    cr.clip()
    g = cairo.LinearGradient(0, 590, 0, 820)
    g.add_color_stop_rgb(0, 0.35, 0.2, 0.6)
    g.add_color_stop_rgb(1, 0.18, 0.08, 0.32)
    cr.set_source(g)
    cr.paint()
    import random
    rnd = random.Random(5)
    for i in range(14):
        dx = 450 + i * 100 + rnd.randint(-10, 10)
        hh = rnd.randint(120, 190)
        door(cr, dx, 810, 70, hh, mix(BROWN, hexc('5b2b8a'), rnd.random() * 0.6),
             f'{rnd.randint(1, 99)}\n{rnd.choice("PABCX")}{rnd.randint(1, 40)}', font_size=16)
    cr.restore()
    label(cr, 'El Laberinto (zona morada llena de puertas)', 1120, 860)


card('OBJETOS Y LUGARES', 'Gemas, puertas y el Laberinto', ['r05.png'],
     ['La Gema Verde es una cáscara que guarda la Roja. La Roja abre portales y se vuelve estrella.',
      'Cada puerta del Laberinto lleva a un lugar del mundo humano: 62 P20 es la casa de Matheo.'],
     d_obj, '06_objetos.png',
     [('Gema verde', GEM_G), ('Gema roja', GEM_R), ('Laberinto', hexc('5b2b8a')), ('Puerta', BROWN)])
print('ok')
