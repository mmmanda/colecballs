"""Delineado alado (cat eye) para personajes mujer. Se dibuja encima de cball, con la misma geometría de ojos."""
import math
import cairo
from cab import INK


def cat_eye(cr, x, y, r, kind='normal', look=(0.0, 0.0), face=0.0, sx=1.0, sy=1.0):
    lx, ly = look
    ex0 = x + (face * 0.28 + lx * 0.08) * r
    ey = y - r * 0.08 + ly * r * 0.07
    sep = r * 0.3
    w, h = r * 0.19, r * 0.25
    if kind == 'wide':
        w, h = r * 0.22, r * 0.3
    cr.save()
    cr.set_source_rgb(*INK[:3])
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    for side in (-1, 1):
        ex = ex0 + side * sep
        # punto de arranque de la línea superior y esquina exterior
        if kind in ('happy', 'closed'):
            oy = ey + h * (0.2 if kind == 'happy' else 0.0)
            ox = ex + side * w
            cr.move_to(ox, oy)
            cr.line_to(ox + side * w * 1.0, oy - h * 0.7)
            cr.line_to(ox - side * w * 0.05, oy - h * 0.22)
            cr.close_path()
            cr.fill()
            continue
        if kind == 'angry':
            k = side * 0.45
            y_in, y_out = ey - h * (0.1 + k * -side * -side), None
            # línea del párpado (como en cb_eyes) reforzada
            ya = ey - h * (0.1 + k)
            yb = ey - h * (0.1 - k)
            cr.set_line_width(r * 0.1)
            cr.move_to(ex - w * 1.02, ya)
            cr.line_to(ex + w * 1.02, yb)
            cr.stroke()
            ox, oy = ex + side * w * 1.02, (yb if side > 0 else ya)
        elif kind in ('half', 'smug'):
            cut = ey - h * (0.05 if kind == 'half' else 0.15)
            cr.set_line_width(r * 0.1)
            cr.move_to(ex - w, cut)
            cr.line_to(ex + w, cut)
            cr.stroke()
            ox, oy = ex + side * w, cut
        else:
            # arco superior grueso: de la esquina interior a la exterior, por arriba del ojo
            cr.save()
            cr.translate(ex, ey)
            cr.scale(w, h)
            a0, a1 = (math.pi * 1.05, math.pi * 1.98) if side > 0 else (math.pi * 1.02, math.pi * 1.95)
            cr.arc(0, 0, 1.0, a0, a1)
            cr.restore()
            cr.set_line_width(r * 0.1)
            cr.stroke()
            ox, oy = ex + side * w * 0.98, ey - h * 0.12
        # el «ala»: triángulo hacia afuera y arriba
        cr.move_to(ox - side * w * 0.25, oy - h * 0.18)
        cr.line_to(ox + side * w * 1.15, oy - h * 0.8)
        cr.line_to(ox + side * w * 0.05, oy + h * 0.16)
        cr.close_path()
        cr.fill()
    cr.restore()
