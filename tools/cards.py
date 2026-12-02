"""Illustrations for the end-of-night cards. Same vocabulary as the house: ink contour, soft wash, no gloss."""
import json, math
from paths import ROOT, BUILD, IMG, ASSETS_JSON, out as out_path
from figure import INK, lite, dark, mix, figure

class A:
    def __init__(s, uid, w, h, bg='#EDE4CF'):
        s.uid, s.w, s.h, s.o, s.d, s.n = uid, w, h, [], [], 0
        if bg: s.o.append('<rect width="%d" height="%d" fill="%s"/>' % (w, h, bg))
    def g(s, c, t=.16, b=.14):
        s.n += 1; i = 'a%s%d' % (s.uid, s.n)
        s.d.append('<linearGradient id="%s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>' % (i, lite(c, t), dark(c, b)))
        return 'url(#%s)' % i
    def p(s, d, c, sw=1.3, op=None, grad=True, line=None):
        f = s.g(c) if grad and c != 'none' else c
        s.o.append('<path d="%s" fill="%s" stroke="%s" stroke-width="%s" stroke-linejoin="round" stroke-linecap="round"%s/>' % (d, f, line or INK, sw, ' opacity="%s"' % op if op else ''))
    def r(s, x, y, w, h, c, sw=1.3, rx=0, **k):
        s.p('M%.1f %.1f h%.1f a%.1f %.1f 0 0 1 %.1f %.1f v%.1f a%.1f %.1f 0 0 1 %.1f %.1f h%.1f a%.1f %.1f 0 0 1 %.1f %.1f v%.1f a%.1f %.1f 0 0 1 %.1f %.1f Z' % (
            x + rx, y, w - 2 * rx, rx, rx, rx, rx, h - 2 * rx, rx, rx, -rx, rx, -(w - 2 * rx), rx, rx, -rx, -rx, -(h - 2 * rx), rx, rx, rx, -rx), c, sw, **k)
    def e(s, cx, cy, rx, ry, c, sw=1.3, **k):
        s.p('M%.1f %.1f a%.1f %.1f 0 1 0 %.1f 0 a%.1f %.1f 0 1 0 %.1f 0Z' % (cx - rx, cy, rx, ry, 2 * rx, rx, ry, -2 * rx), c, sw, **k)
    def l(s, d, c=INK, sw=1.2, op=1):
        s.o.append('<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round" opacity="%s"/>' % (d, c, sw, op))
    def f(s, d, c, op=1):
        s.o.append('<path d="%s" fill="%s" opacity="%s"/>' % (d, c, op))
    def steam(s, x, y, n=3, h=34, c='#FFFFFF', op=.7):
        for i in range(n):
            xx = x + (i - (n - 1) / 2) * 9
            s.l('M%.1f %.1f q-6 -%.1f 0 -%.1f t0 -%.1f' % (xx, y, h * .3, h * .3, h * .4), c, 2.4, op)
    def svg(s, extra=''):
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" preserveAspectRatio="xMidYMid slice"><defs>%s</defs>%s%s</svg>' % (s.w, s.h, ''.join(s.d), ''.join(s.o), extra))

def back_fig(a, cx, cy, cloth, hair, scale=1.0, bow=0, legs='#3A332C', skin='#E9CDB0', bun=False, grey=False, long=False, pack=None):
    """Seen from behind. bow=1: hips stay put, the back tips forward, so the shoulders drop and the head ducks down between them."""
    k = scale
    def X(x): return cx + x * k
    def Y(y): return cy + y * k
    a.f('M%.1f %.1f a%.1f %.1f 0 1 0 %.1f 0 a%.1f %.1f 0 1 0 %.1f 0Z' % (X(-14), Y(58), 14 * k, 3.2 * k, 28 * k, 14 * k, 3.2 * k, -28 * k), '#3A2E22', .2)
    for sd in (-1, 1):
        a.p('M%.1f %.1f L%.1f %.1f L%.1f %.1f L%.1f %.1f Z' % (X(sd * 1), Y(30), X(sd * 9.5), Y(30), X(sd * 9.8), Y(56), X(sd * 1.6), Y(56)), legs, 1.1)
        a.e(X(sd * 5.6), Y(57.5), 4 * k, 2.2 * k, skin, 1)
    sh = 11 if bow else 0                    # how far the shoulders drop
    top = Y(0 + sh)
    # long hair hangs behind the back, drawn first so the arms sit in front of it
    if long:
        a.p('M%.1f %.1f Q%.1f %.1f %.1f %.1f Q%.1f %.1f %.1f %.1f Z' % (X(-6.4), Y(-12 + sh * .5), X(-9), Y(8 + sh), X(-3), Y(21 + sh * .4), X(3), Y(24 + sh * .4), X(6.4), Y(-12 + sh * .5)), hair, 1.1)
    # the back
    a.p('M%.1f %.1f Q%.1f %.1f %.1f %.1f L%.1f %.1f Q%.1f %.1f %.1f %.1f Q%.1f %.1f %.1f %.1f Z' % (
        X(-10), top + 1.5 * k, X(-12.5), Y(12 + sh * .4), X(-11), Y(31), X(11), Y(31), X(12.5), Y(12 + sh * .4), X(10), top + 1.5 * k, X(0), top - 3 * k, X(-10), top + 1.5 * k), cloth, 1.2)
    a.l('M%.1f %.1f Q%.1f %.1f %.1f %.1f' % (X(0), top + 2 * k, X(-1), Y(16 + sh * .3), X(0), Y(30)), dark(cloth, .5), .9, .5)
    if pack:                                  # a backpack: you are leaving
        a.p('M%.1f %.1f Q%.1f %.1f %.1f %.1f L%.1f %.1f Q%.1f %.1f %.1f %.1f Z' % (X(-8.5), Y(6 + sh), X(-9.5), Y(12 + sh), X(-8), Y(26), X(8), Y(26), X(9.5), Y(12 + sh), X(8.5), Y(6 + sh)), pack, 1.3)
        a.l('M%.1f %.1f H%.1f' % (X(-6), Y(16 + sh), X(6)), dark(pack, .5), 1, .8)
    # arms: from the shoulder down; when bowing the forearms swing forward, so they look shorter
    ah = 24 - (6 if bow else 0)
    for sd in (-1, 1):
        a.p('M%.1f %.1f Q%.1f %.1f %.1f %.1f L%.1f %.1f Q%.1f %.1f %.1f %.1f Z' % (X(sd * 10), top + 2 * k, X(sd * 15), Y(12 + sh * .4), X(sd * 12.4), Y(4 + ah), X(sd * 8.2), Y(4 + ah), X(sd * 10.4), Y(12 + sh * .4), X(sd * 7.2), top + 4 * k), lite(cloth, .06), 1)
        a.e(X(sd * 10.4), Y(6 + ah), 3.2 * k, 3 * k, skin, 1)
    # head
    if bow:
        hy = Y(-2 + sh)
        a.e(X(0), hy, 8.2 * k, 7.4 * k, hair, 1.2)
        if bun: a.e(X(0), hy - 7.2 * k, 3.6 * k, 3 * k, hair, 1)
        a.l('M%.1f %.1f Q%.1f %.1f %.1f %.1f' % (X(-3.4), hy - 4.6 * k, X(-4.6), hy - 1 * k, X(-4), hy + 3 * k), lite(hair, .4), .7, .7)
    else:
        a.p('M%.1f %.1f L%.1f %.1f L%.1f %.1f Z' % (X(-2.6), Y(-4), X(2.6), Y(-4), X(2), Y(-9)), skin, .8)
        a.e(X(0), Y(-14), 7.6 * k, 8.6 * k, hair, 1.2)
        if bun: a.e(X(0), Y(-25), 3.8 * k, 3.2 * k, hair, 1)
        a.l('M%.1f %.1f Q%.1f %.1f %.1f %.1f' % (X(-3), Y(-20), X(-5), Y(-14), X(-4), Y(-8)), lite(hair, .4), .7, .7)

def dog(a, x, y, s=1.0, flip=False, wag=True):
    """Vàng: a yellow village dog, ink contour, floppy ear. Local origin is the ground under his belly; faces right unless flip."""
    f = -1 if flip else 1
    def X(v): return x + f * v * s
    def Y(v): return y + v * s
    gold, deep = '#D9A55A', '#A9742F'
    a.f('M%.1f %.1f a%.1f %.1f 0 1 0 %.1f 0 a%.1f %.1f 0 1 0 %.1f 0Z' % (X(-27), Y(0), 27 * s, 4 * s, 54 * s * f, 27 * s, 4 * s, -54 * s * f), '#2A1E14', .25)
    if wag: a.o.append('<g class="tail">')
    a.l('M%.1f %.1f Q%.1f %.1f %.1f %.1f' % (X(-20), Y(-24), X(-34), Y(-26), X(-33), Y(-42)), INK, 7.2 * s ** .5)
    a.l('M%.1f %.1f Q%.1f %.1f %.1f %.1f' % (X(-20), Y(-24), X(-34), Y(-26), X(-33), Y(-42)), gold, 4.4 * s ** .5)
    if wag: a.o.append('</g>')
    for lx in (-15, -8, 10, 17):
        a.p('M%.1f %.1f h%.1f v%.1f h%.1f Z' % (X(lx), Y(-16), 5.2 * s * f, 16 * s, -5.2 * s * f), deep if lx in (-8, 10) else gold, 1)
    a.e(X(0), Y(-21), 24 * s, 12 * s, gold, 1.3)
    a.e(X(3), Y(-14), 15 * s, 6 * s, lite(gold, .35), 0, line='none', op=.8)
    a.e(X(24), Y(-32), 11 * s, 10 * s, gold, 1.3)                       # head
    a.e(X(34), Y(-28), 8.6 * s, 5.8 * s, lite(gold, .3), 1.2)           # snout
    a.e(X(41), Y(-30), 2.4 * s, 2 * s, '#2A211A', .5, grad=False)       # nose
    a.p('M%.1f %.1f q%.1f %.1f %.1f %.1f q%.1f %.1f %.1f %.1f Z' % (X(21), Y(-40), -9 * s * f, 6 * s, -6 * s * f, 15 * s, 8 * s * f, -1 * s, 9 * s * f, -12 * s), deep, 1.1)  # ear
    a.e(X(29), Y(-35), 1.7 * s, 1.7 * s, '#2A211A', .5, grad=False)     # eye
    a.p('M%.1f %.1f q%.1f %.1f %.1f %.1f q%.1f %.1f %.1f %.1f Z' % (X(35), Y(-23), 1 * s * f, 6 * s, 4 * s * f, 6 * s, 3 * s * f, -1 * s, 3.5 * s * f, -6 * s), '#E58C8C', .9)  # tongue

def side_fig(a, gx, gy, cloth, hair, k=1.0, bow=0.0, legs='#3A332C', skin='#E9CDB0', bun=False, long=False, pack=None, strap=False):
    """A person in profile, facing right, feet at (gx, gy). bow is the bend at the hip in degrees: the hips stay,
    the back tips forward, the head and joined hands go with it. Limbs are drawn as ink-edged strokes so the anatomy stays simple."""
    th = math.radians(bow)
    hx, hy = gx, gy - 50 * k
    def B(u, v):
        return (hx + (u * math.cos(th) + v * math.sin(th)) * k, hy - (v * math.cos(th) - u * math.sin(th)) * k)
    def seg(pts, c, w, ink=1.3):
        d = 'M' + ' L'.join('%.1f %.1f' % p for p in pts)
        a.l(d, INK, w * k + 2 * ink); a.l(d, c, w * k)
    a.f('M%.1f %.1f a%.1f %.1f 0 1 0 %.1f 0 a%.1f %.1f 0 1 0 %.1f 0Z' % (gx - 20 * k, gy, 20 * k, 3.6 * k, 40 * k, 20 * k, 3.6 * k, -40 * k), '#2A1E14', .28)
    # legs, the far one a little darker
    seg([(hx - 2.4 * k, hy), (gx - 3.8 * k, gy - 4 * k)], dark(legs, .25), 9.5)
    seg([(hx + 1.8 * k, hy), (gx + 2.6 * k, gy - 4 * k)], legs, 9.8)
    for ox, c in ((-3.8, '#CFC6B4'), (2.6, '#EDE4CF')):
        a.e(gx + (ox + 4.4) * k, gy - 1.8 * k, 7 * k, 3.1 * k, c, 1.2)
    # long hair or a bun hangs/sits behind; draw hair before the back so the torso overlaps it
    if long:
        seg([B(-3.4, 47), B(-6.8, 36), B(-7.4, 20)], hair, 6.2, 1.1)
    if pack:
        seg([B(-10.6, 32), B(-10.6, 10)], pack, 11.5)
        a.l('M%.1f %.1f L%.1f %.1f' % (*B(-10.6, 22), *B(-10.2, 22)), dark(pack, .45), 1.2, .8)
    # torso
    seg([B(0, 3), B(0, 31)], cloth, 16.5)
    a.l('M%.1f %.1f L%.1f %.1f' % (*B(-3.4, 28), *B(-2.6, 8)), dark(cloth, .5), .9, .5)
    if strap:
        a.l('M%.1f %.1f L%.1f %.1f' % (*B(-1.6, 33), *B(2.4, 6)), dark('#6E8AA6', .55), 1.5, .9)
    # neck + head
    seg([B(0.6, 31), B(1.4, 38)], skin, 5.2, 1.0)
    cx, cy = B(1.6, 46.6)
    hxy = B(-2.4, 48.6)
    a.e(hxy[0], hxy[1], 8.8 * k, 8.4 * k, hair, 1.2)
    a.e(cx + 0.9 * k, cy, 7 * k, 7.9 * k, skin, 1.2, rot=None) if False else a.e(*B(3.0, 46.4), 7 * k, 7.7 * k, skin, 1.2)
    nose = [B(9.2, 47.0), B(12.2, 44.8), B(9.0, 43.8)]
    a.l('M%.1f %.1f L%.1f %.1f L%.1f %.1f' % (*nose[0], *nose[1], *nose[2]), INK, 1.0, .85)
    ex, ey = B(6.2, 49.0)
    a.e(ex, ey, 0.95 * k, 0.95 * k, '#2A211A', 0, grad=False, line='none')
    a.l('M%.1f %.1f L%.1f %.1f' % (*B(5.0, 51.2), *B(8.0, 51.0)), INK, .8, .7)
    a.l('M%.1f %.1f L%.1f %.1f' % (*B(7.4, 41.6), *B(9.4, 41.8)), '#8A4A3A', .9, .8)
    a.e(*B(-0.2, 45.0), 1.3 * k, 1.9 * k, skin, .8)                              # ear
    if bun: a.e(*B(-4.4, 58.0), 4.2 * k, 3.7 * k, hair, 1.1)
    # arm: shoulder -> elbow -> hand. Joined hands in front when bowing, hanging when upright.
    if bow > 8:
        sh, el, hd = B(0, 31.5), B(4.2, 17), B(12.8, 22.5)
    else:
        sh, el, hd = B(0, 31.5), B(1.2, 17), B(2.4, 3.6)
    seg([sh, el, hd], lite(cloth, .08), 6.6, 1.1)
    a.e(hd[0], hd[1], 3.3 * k, 3.3 * k, skin, 1.1)

def midnight():
    a = A('m', 640, 250, bg='#2A211A')
    a.r(0, 0, 640, 250, '#4A3A2F', 0, grad=True, line='none')
    a.p('M0 156 H640 V250 H0Z', '#7A5A42', 0, line='none')
    a.f('M0 0 H640 V156 H0Z', '#6B3A30', .55)
    # the altar on the far wall, seen from the side of the room
    ax = 478
    a.r(ax, 40, 150, 70, '#A85449', 1.6, 3); a.l('M%d 56 q12 -8 24 0 t24 0 t24 0 t24 0 t24 0 t24 0' % (ax + 8), '#C9A55E', 1.4, .9)
    a.r(ax, 104, 150, 20, '#7A3A30', 1.4, 2)
    for x, c in ((ax + 22, '#E6B85C'), (ax + 48, '#A8B79C'), (ax + 100, '#D08A5C'), (ax + 128, '#E6B85C')):
        a.e(x, 82, 12, 10, c, 1.2)
    a.e(ax + 75, 70, 16, 13, '#E2CB92', 1.2); a.e(ax + 75, 66, 6, 4.6, '#A6C4B0', 1)
    for x in (ax + 8, ax + 142):
        a.r(x - 3, 48, 6, 30, '#E7D9B0', 1)
        a.p('M%d 40 q5 -12 0 -22 q-5 10 0 22Z' % x, '#F5C04C', .9)
        a.e(x, 36, 11, 11, '#F5C04C', 0, op=.14, grad=False)
    for x in (ax + 62, ax + 75, ax + 88):
        a.l('M%d 58 V32' % x, '#6B4A32', 1.6)
        a.l('M%d 32 q6 -14 -2 -26' % x, '#D8CBB0', 1.8, .45)
    for x, y in ((40, 40), (96, 72), (300, 30), (400, 70), (180, 22)):
        for i in range(8):
            t = i * math.pi / 4
            a.l('M%.1f %.1f l%.1f %.1f' % (x + math.cos(t) * 5, y + math.sin(t) * 5, math.cos(t) * 8, math.sin(t) * 8), '#F5C04C' if i % 2 else '#E2765A', 1.6, .8)
    # the family bows toward the altar; each one a little differently
    fam = [(150, 238, '#BF4530', '#1E1C16', 1.12, 52, dict(bun=True)),
           (212, 232, '#8C8470', '#B5B0A6', 1.04, 62, {}),
           (272, 240, '#5F7186', '#9A968E', 1.08, 58, {}),
           (334, 234, '#86905C', '#1E1C16', 1.14, 50, {}),
           (396, 240, '#B8873F', '#241F1A', 1.08, 56, {}),
           (452, 242, '#E0C878', '#1E1C16', .74, 48, {})]
    for x, y, c, h, k, bw, kw in sorted(fam, key=lambda f: f[1]):
        side_fig(a, x, y, c, h, k, bow=bw, **kw)
    # you: upright, a little apart, a backpack on, long hair, still standing
    side_fig(a, 62, 244, '#6E8AA6', '#241F1A', 1.12, bow=0, long=True, pack='#B8873F', strap=True)
    return a.svg()

def card_frame(a):
    pass

def edge():
    a = A('e', 240, 190)
    a.f('M0 0 H240 V190 H0Z', '#F3E3B8', .5)
    # doorway, light inside
    a.r(70, 18, 100, 140, '#F5C04C', 1.6, 2)
    a.f('M70 18 H170 V158 H70Z', '#F7D98A', .55)
    a.p('M170 18 L214 30 V170 L170 158Z', '#8A6A4A', 1.5)             # open door leaf
    a.l('M170 54 L214 62 M170 120 L214 130', '#4A3A2A', .8, .5)
    a.e(206, 98, 2.4, 2.4, '#C9A55E', 1)
    a.p('M20 158 H220 V176 H20Z', '#B8A27C', 1.4)                      # step
    a.p('M60 158 L180 158 L196 190 L44 190Z', '#F7D98A', 0, op=.5, grad=False, line='none')   # light on the ground
    a.e(120, 100, 32, 52, '#F7D98A', 0, op=.35, grad=False, line='none')
    # you: a small silhouette outside on the step, suitcase beside
    a.p('M34 160 q-3 -30 3 -44 q8 -10 16 0 q6 14 3 44Z', '#6E8AA6', 1.3)
    a.e(45, 106, 7, 8, '#241F1A', 1.2)
    a.r(66, 138, 14, 22, '#46505A', 1.2, 2); a.l('M73 138 V124', '#46505A', 1.4)
    return a.svg()

def khach():
    a = A('k', 240, 190)
    a.f('M0 0 H240 V190 H0Z', '#EFE0BC', .55)
    a.p('M0 140 H240 V190 H0Z', '#C9B28A', 0, line='none')
    # a chair pushed in, a table, one cup, one envelope: correct and untouched
    a.r(40, 60, 70, 12, '#B5906A', 1.4, 3); a.r(46, 72, 8, 70, '#8A6A4A', 1.2); a.r(96, 72, 8, 70, '#8A6A4A', 1.2)
    a.r(48, 20, 54, 40, '#B5906A', 1.4, 3); a.l('M58 26 v28 M75 26 v28 M92 26 v28', '#8A6A4A', 1, .6)
    a.r(120, 82, 100, 10, '#8A6A4A', 1.4, 2); a.r(128, 92, 8, 50, '#6B4A32', 1.2); a.r(204, 92, 8, 50, '#6B4A32', 1.2)
    a.e(160, 80, 18, 4.4, '#EDE4CF', 1.2)
    a.p('M146 52 q0 28 14 28 q14 0 14 -28Z', '#F0E7D2', 1.3); a.e(160, 52, 14, 3.6, '#7A6A46', 1)
    a.steam(160, 48, 2, 22, '#FFFFFF', .8)
    a.r(190, 66, 24, 14, '#C4665A', 1.2); a.l('M190 66 l12 8 l12 -8', '#7A2E24', .9); a.e(202, 74, 2, 2, '#C9A55E', .8)
    a.p('M20 150 q10 -16 36 -10 q6 10 -4 16 q-20 6 -32 -6Z', '#C98FA0', 1.2)   # guest slippers
    return a.svg()

def bep():
    a = A('b', 240, 190)
    a.f('M0 0 H240 V190 H0Z', '#E9C9A6', .55)
    a.r(20, 120, 200, 56, '#5A4A3E', 1.6, 3)
    a.e(100, 118, 54, 14, '#7A6A5C', 1.4)
    a.p('M52 118 q0 -52 48 -52 q48 0 48 52Z', '#9BAABC', 1.6); a.e(100, 66, 48, 9, '#7E93A8', 1.4); a.e(100, 66, 40, 6, '#E8D9A8', 1)
    a.l('M60 90 q40 8 80 0', '#6A7A8C', 1, .6)
    a.steam(100, 58, 3, 40, '#FFFFFF', .85)
    a.l('M150 58 L186 22', '#4A3A2A', 3.2); a.e(190, 18, 9, 6, '#9BAABC', 1.3)
    a.p('M170 150 q0 18 20 18 q20 0 20 -18Z', '#F0E7D2', 1.4); a.e(190, 150, 20, 5, '#F6EFDC', 1.2); a.e(190, 149, 15, 3, '#EFE4C6', 0.8)
    a.l('M172 142 L212 124 M176 146 L216 132', '#B8996A', 2.2)
    return a.svg()

def imlang():
    a = A('i', 240, 190)
    a.f('M0 0 H240 V190 H0Z', '#D8CBB0', .55)
    a.r(0, 128, 240, 62, '#8A6A4A', 0, line='none')
    a.l('M0 128 H240', INK, 1.4)
    for x in (78, 148):
        a.p('M%d 70 q-2 52 4 56 h32 q6 -4 4 -56Z' % (x - 18), '#E4B65E', 1.4)
        a.f('M%d 82 q0 40 2 42 h28 q2 -2 0 -42Z' % (x - 14), '#FFF3D0', .35)
        a.e(x, 70, 20, 4, '#F4D28A', 1.1)
        a.steam(x, 62, 2, 36, '#FFFFFF', .75)
    a.p('M20 132 q40 -6 60 0 L74 142 q-26 4 -54 -2Z', '#EDE4CF', 0, line='none', op=.0)
    # incense burned down, a long curl of ash
    a.r(196, 100, 4, 28, '#6B4A32', 1); a.l('M198 100 q-10 -10 -2 -20 q-8 -10 0 -22', '#CFC6B4', 3, .5)
    a.l('M198 100 q14 -6 20 4', '#8F887A', 2.6, .8)
    a.e(198, 130, 12, 3, '#CDBB92', 1)
    return a.svg()

def du():
    a = A('d', 240, 190)
    a.f('M0 0 H240 V190 H0Z', '#F3E3B8', .5)
    a.e(120, 112, 92, 62, '#B5906A', 1.6)
    a.e(120, 112, 80, 52, '#C9A37A', 0.9)
    # a full bowl
    a.p('M76 92 q0 44 44 44 q44 0 44 -44Z', '#F0E7D2', 1.6); a.e(120, 92, 44, 11, '#F6EFDC', 1.4)
    a.p('M80 90 q40 -34 80 0 q-40 12 -80 0Z', '#FFFFFF', 1.2)
    a.l('M92 84 q28 -14 56 0', '#D8CBB0', 1, .8)
    a.p('M106 136 h28 l-3 8 h-22Z', '#E6D8B0', 1.2)
    a.l('M20 92 L206 70 M20 98 L206 78', '#7A5A3A', 3)   # chopsticks laid across the bowl, as you do when you have finished
    a.l('M20 92 L40 90', '#C4665A', 3)
    a.steam(120, 72, 3, 38, '#FFFFFF', .7)
    for x, c in ((34, '#A8B79C'), (206, '#D08A5C')):
        a.e(x, 128, 18, 9, '#EDE4CF', 1.2); a.e(x, 126, 13, 6, c, 1)
    return a.svg()

def _lane(a, with_taxi=True):
    a.f('M0 0 H640 V250 H0Z', '#46382E', 1)
    a.f('M0 0 H640 V140 H0Z', '#7A6872', .6)
    a.f('M0 96 H640 V250 H0Z', '#3C3128', 1)

def _taxi(a, x, y, s=1.0):
    a.p('M%.0f %.0f q%.0f %.0f %.0f %.0f h%.0f q%.0f 0 %.0f %.0f v%.0f h%.0f Z' % (x, y, 4 * s, -34 * s, 30 * s, -34 * s, 62 * s, 22 * s, 30 * s, 34 * s, 18 * s, -122 * s), '#E6C25C', 1.5)
    a.p('M%.0f %.0f h%.0f l%.0f %.0f h%.0f Z' % (x + 16 * s, y - 30 * s, 56 * s, 8 * s, 22 * s, -76 * s), '#9BAABC', 1.1)
    for dx in (10, 134):
        a.e(x + dx * s, y + 18 * s, 14 * s, 14 * s, '#2A2420', 1.4)
    a.e(x - 4 * s, y - 4 * s, 6 * s, 6 * s, '#FFF3B0', 0, grad=False, line='none'); a.e(x - 4 * s, y - 4 * s, 28 * s, 22 * s, '#FFF3B0', 0, op=.18, grad=False, line='none')

def leave(with_dog=False):
    """Before the gift: the bag was packed before you even arrived."""
    a = A('v', 640, 250, bg='#2A211A')
    a.f('M0 0 H640 V250 H0Z', '#4A3A2F', 1)
    a.f('M0 168 H640 V250 H0Z', '#7A5A42', 1)
    # the open door, dawn, taxi at the gate
    a.r(430, 26, 170, 150, '#7A6872', 2.2, 2)
    a.f('M436 120 H594 V172 H436Z', '#3C3128', 1)
    _taxi(a, 470, 150, .62)
    a.r(424, 20, 8, 160, '#8A6A4A', 1.4); a.r(598, 20, 8, 160, '#8A6A4A', 1.4); a.r(424, 18, 182, 10, '#8A6A4A', 1.4)
    a.e(515, 46, 11, 14, '#C23A2B', 1.3); a.l('M515 28 v4', INK, 1.4)             # lantern
    # a clock on the wall: it is early
    a.e(300, 66, 30, 30, '#EDE4CF', 1.8); a.l('M300 66 V46', INK, 2.4); a.l('M300 66 L314 74', INK, 2.4); a.e(300, 66, 2.4, 2.4, INK, .5, grad=False)
    for t in range(12):
        ang = t * math.pi / 6; a.l('M%.1f %.1f l%.1f %.1f' % (300 + math.sin(ang) * 25, 66 - math.cos(ang) * 25, math.sin(ang) * 3, -math.cos(ang) * 3), INK, 1, .7)
    a.o.append('<text x="300" y="116" text-anchor="middle" font-family="DM Mono, monospace" font-size="15" fill="#EDE4CF" opacity=".85">05:40</text>')
    # the suitcase, packed, handle up, with its tag
    a.e(150, 192, 66, 8, '#2A1E14', 0, op=.3, grad=False, line='none')
    a.r(96, 86, 104, 104, '#4E6E8E', 1.8, 8); a.l('M148 86 V190', dark('#4E6E8E', .4), 1.4, .6); a.l('M104 112 H192 M104 164 H192', dark('#4E6E8E', .4), 1.2, .5)
    a.l('M130 86 V60 H170 V86', INK, 4.2); a.l('M130 86 V60 H170 V86', '#C9A55E', 2)
    a.e(112, 194, 7, 7, '#2A2420', 1.2); a.e(188, 194, 7, 7, '#2A2420', 1.2)
    a.p('M196 120 l16 -4 l6 18 l-16 4Z', '#EDE4CF', 1.2); a.l('M196 120 q-10 -2 -8 8', INK, 1)
    # the backpack, with red envelopes poking out of the top pocket
    a.r(218, 112, 56, 78, '#B8873F', 1.7, 10); a.r(226, 148, 40, 30, dark('#B8873F', .2), 1.2, 5)
    a.p('M232 112 l4 -20 l10 2 l-2 18Z', '#C23A2B', 1.2); a.p('M248 112 l4 -24 l10 3 l-3 21Z', '#D24A39', 1.2)
    # a boarding pass on the stool
    a.r(306, 148, 88, 8, '#8A6A4A', 1.4, 2); a.l('M316 156 V190 M384 156 V190', '#6A4A32', 3)
    a.p('M312 118 l64 -8 l8 38 l-64 8Z', '#F6F0E2', 1.4)
    a.l('M322 128 l30 -4 M324 138 l24 -3', '#9A8A6E', 1.4); a.o.append('<text x="354" y="140" font-family="DM Mono, monospace" font-size="9" fill="#5A4A3A" transform="rotate(-7 354 140)">08:15</text>')
    a.f('M366 122 l8 -1 l1 5 l-8 1Z', '#C23A2B')
    if with_dog:
        dog(a, 392, 232, 1.0, flip=False)
    return a.svg()

def morning(with_dog=False):
    """She holds out a banana-leaf parcel to you. Seen from where you stand: the taxi is behind her."""
    a = A('o', 640, 250, bg='#2A211A')
    _lane(a)
    # gate with its arch, the taxi waiting beyond, lights on
    a.r(470, 70, 12, 120, '#8A6A4A', 1.4); a.r(596, 70, 12, 120, '#8A6A4A', 1.4); a.p('M464 74 q75 -36 150 0 v9 q-75 -30 -150 0Z', '#A85449', 1.4)
    _taxi(a, 490, 196, .78)
    a.e(300, 246, 70, 6, '#1E1610', 0, op=.35, grad=False, line='none')
    # Mẹ, in the doorway, in her cardigan
    a.o.append(figure(300, 148, dict(scale=3.0, hair='#1E1C16', cloth='#BF4530', style='bun-high', deco='plain', prop=None, legs='#2E2A26',
                                    hands=((-9.0, 13.5), (9.0, 13.5))), 'mg'))
    # the parcel: bánh chưng, tied with lạt, held in both hands
    a.p('M262 186 L342 174 L354 218 L274 230Z', '#6F8A58', 1.8); a.p('M342 174 L354 218 L364 213 L352 170Z', '#55703F', 1.5)
    a.l('M284 183 L292 228 M320 178 L328 223', '#E7D9B0', 2.2); a.l('M266 208 L350 195', '#E7D9B0', 2.2, .85)
    a.e(266, 216, 10, 8, '#EBCFB2', 1.4); a.e(352, 200, 10, 8, '#EBCFB2', 1.4)
    # your suitcase handle, at the edge of the frame
    a.r(0, 168, 64, 82, '#4E6E8E', 1.8, 6); a.l('M30 168 V150 H58', INK, 4); a.l('M30 168 V150 H58', '#C9A55E', 2)
    if with_dog:
        dog(a, 170, 244, 1.0, flip=False)
    return a.svg()

def bowl():
    a = A('l', 240, 190, bg=None)
    a.p('M52 98 q0 56 68 56 q68 0 68 -56Z', '#F0E7D2', 1.8); a.e(120, 98, 68, 16, '#F6EFDC', 1.6); a.e(120, 98, 58, 11, '#2A211A', 0)
    a.f('M62 98 q58 -52 116 0 q-58 20 -116 0Z', '#FFFFFF', 1)
    a.p('M92 154 h56 l-4 12 h-48Z', '#E6D8B0', 1.4)
    a.l('M30 120 L212 70 M36 130 L218 84', '#C9A55E', 3.4)
    a.steam(120, 68, 3, 48, '#EDE4CF', .85)
    return a.svg()

out = dict(midnight=midnight(), edge=edge(), khach=khach(), bep=bep(), imlang=imlang(), du=du(), morning=morning(), morningDog=morning(True), leave=leave(), leaveDog=leave(True), bowl=bowl())
d = A('dg', 80, 60, bg=None); dog(d, 40, 56, 1.0); out['dog'] = d.svg()
open(out_path('cards.js'), 'w', encoding='utf-8').write('const ART = ' + json.dumps(out, ensure_ascii=False) + ';\n')
print({k: len(v) for k, v in out.items()})
