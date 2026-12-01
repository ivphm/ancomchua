"""Frontal, outlined figures for the house: the same silk-painting vocabulary as the Vietnamese
gongbi tradition — fine ink contour, soft wash, a face, hands, folds in the cloth."""
import math
from brush import bez, cr

INK = '#4A4034'


def _rgb(h): return [int(h[i:i + 2], 16) for i in (1, 3, 5)]
def _hex(c): return '#%02X%02X%02X' % tuple(max(0, min(255, round(v))) for v in c)
def mix(a, b, t):
    A, B = _rgb(a), _rgb(b)
    return _hex([A[i] + (B[i] - A[i]) * t for i in range(3)])
def lite(h, t=0.18): return mix(h, '#FFFFFF', t)
def dark(h, t=0.25): return mix(h, '#2A1E14', t)


def ell(cx, cy, rx, ry):
    return 'M%.2f %.2f a%.2f %.2f 0 1 0 %.2f 0 a%.2f %.2f 0 1 0 %.2f 0Z' % (cx - rx, cy, rx, ry, 2 * rx, rx, ry, -2 * rx)


def band(pts, w0, w1=None):
    """A limb: constant-ish width ribbon along pts, deterministic and smooth."""
    w1 = w0 if w1 is None else w1
    c = cr(pts, False, 7)
    n = len(c); L = []; R = []
    for i, (x, y) in enumerate(c):
        j0, j1 = max(i - 1, 0), min(i + 1, n - 1)
        dx, dy = c[j1][0] - c[j0][0], c[j1][1] - c[j0][1]
        l = math.hypot(dx, dy) or 1
        nx, ny = -dy / l, dx / l
        w = (w0 + (w1 - w0) * i / (n - 1)) / 2
        L.append((x + nx * w, y + ny * w)); R.append((x - nx * w, y - ny * w))
    pp = L + R[::-1]
    return 'M' + 'L'.join('%.2f %.2f' % p for p in pp) + 'Z'


SKIN = '#EBCFB2'; SKIN_D = '#D9B28F'; LIP = '#C4665A'


class Fig:
    def __init__(self, uid):
        self.uid = uid; self.out = []; self.defs = []; self.n = 0

    def grad(self, c, top=0.16, bot=0.14, horiz=False):
        self.n += 1
        gid = 'g%s_%d' % (self.uid, self.n)
        self.defs.append('<linearGradient id="%s" x1="0" y1="0" x2="%d" y2="%d"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>'
                         % (gid, 1 if horiz else 0, 0 if horiz else 1, lite(c, top), dark(c, bot)))
        return 'url(#%s)' % gid

    def sh(self, d, fill, sw=0.62, op=None, line=None, grad=True, extra=''):
        f = self.grad(fill) if grad and fill not in (None, 'none') else (fill or 'none')
        self.out.append('<path d="%s" fill="%s" stroke="%s" stroke-width="%.2f" stroke-linejoin="round" stroke-linecap="round"%s%s/>'
                        % (d, f, line or INK, sw, ' opacity="%s"' % op if op else '', extra))

    def ln(self, d, col=INK, sw=0.5, op=0.9):
        self.out.append('<path d="%s" fill="none" stroke="%s" stroke-width="%.2f" stroke-linecap="round" stroke-linejoin="round" opacity="%s"/>' % (d, col, sw, op))

    def fillonly(self, d, fill, op=1):
        self.out.append('<path d="%s" fill="%s" opacity="%s"/>' % (d, fill, op))


def figure(cx, cy, cfg, uid='f'):
    s = cfg.get('scale', 1.6)
    st = cfg.get('style', 'bob')
    deco = cfg.get('deco', 'plain')
    old = cfg.get('old', False)
    child = st == 'child'
    cloth = cfg['cloth']; hair = cfg['hair']
    legs = cfg.get('legs', '#3E3A36')
    F = Fig(uid)
    k = 0.9 if (cfg.get('stoop') or child) else 1.0     # shoulders narrower for elders / children
    hl = lite(hair, .35)

    # ground shadow
    F.fillonly(ell(0.8, 30.6, 12.5, 3.0), '#3A2E22', 0.2)

    # long hair behind the shoulders
    if st == 'long':
        F.sh(bez([(-6.6, -17), (-9.6, -8), (-10.2, 6), (-8.4, 13.5), (-4.5, 13), (-4.4, 0), (-5.2, -9)], True), hair, 0.5)
        F.sh(bez([(6.6, -17), (9.6, -8), (10.2, 6), (8.4, 13.5), (4.5, 13), (4.4, 0), (5.2, -9)], True), hair, 0.5)

    # trousers + feet
    flare = 1.3 if old else 1.0
    for sd in (-1, 1):
        F.sh(bez([(sd * 0.3, 10.5), (sd * 9.6, 10.5), (sd * 9.8 * flare, 20), (sd * 9.6 * flare, 28.2), (sd * 1.3, 28.2), (sd * 1.1, 18)], True), legs, 0.6)
        F.ln('M%.2f 13 Q%.2f 21 %.2f 27.6' % (sd * 5.6, sd * 6.2, sd * 5.4), dark(legs, .4), 0.4, 0.45)
        F.sh(ell(sd * 5.4, 29.4, 3.6, 1.8), cfg.get('shoe', SKIN), 0.5)

    # neck
    F.sh(bez([(-2.5, -9.4), (-2.6, -5.5), (-1.5, -3.8), (1.5, -3.8), (2.6, -5.5), (2.5, -9.4)], True), SKIN, 0.5)
    F.fillonly(ell(0, -6.8, 2.2, 1.6), SKIN_D, 0.35)

    # torso
    tor = bez([(-3.8, -6.4), (-9.2, -5), (-11.2 * k, -2.6), (-10.7 * k, 4), (-10.9 * k, 11), (-10.2 * k, 12.7),
               (-5, 13.4), (0, 13.7), (5, 13.4), (10.2 * k, 12.7), (10.9 * k, 11), (10.7 * k, 4), (11.2 * k, -2.6), (9.2, -5), (3.8, -6.4), (0, -5.4)], True)
    F.sh(tor, cloth, 0.7)
    F.fillonly(bez([(-10.7 * k, 4), (-10.9 * k, 11), (-6, 13.2), (-5.4, 4)], True), dark(cloth, .5), 0.13)   # form shadow on the left
    # neckline
    if deco in ('buttons', 'polo', 'plain', 'stripe', 'apron', 'print', 'strap'):
        F.sh('M-3.7 -6.3 L0 -1.9 L3.7 -6.3 Q0 -4.8 -3.7 -6.3Z', SKIN, 0.45, grad=False)
        F.ln('M-3.7 -6.3 L0 -1.9 L3.7 -6.3', dark(cloth, .5), 0.5, 0.8)
    if deco in ('buttons', 'polo'):
        F.ln('M0 -1.9 L0 12.9', dark(cloth, .55), 0.45, 0.8)
        for y in (1.2, 4.6, 8.0, 11.4):
            F.sh(ell(0, y, 0.62, 0.62), '#E7D9B0', 0.3, grad=False)
    if deco == 'buttons':
        F.sh('M-8 1 h4.4 v4.6 h-4.4Z', cloth, 0.38, grad=False); F.ln('M-8 2.4 h4.4', dark(cloth, .5), 0.3, 0.6)
    if deco == 'polo':
        F.sh('M-3.7 -6.3 L-6.4 -3.6 L-1.2 -1.2 L0 -1.9Z', '#EDE6D2', 0.4, grad=False)
        F.sh('M3.7 -6.3 L6.4 -3.6 L1.2 -1.2 L0 -1.9Z', '#EDE6D2', 0.4, grad=False)
    if deco == 'stripe':
        for y in (3, 6.4, 9.8):
            F.ln('M-10.2 %.1f Q0 %.1f 10.2 %.1f' % (y, y + 1.2, y), lite(cloth, .5), 0.7, 0.55)
    if deco == 'print':
        import random
        r = random.Random(7)
        for _ in range(16):
            x, y = r.uniform(-8.6, 8.6), r.uniform(-1.5, 12)
            F.fillonly(ell(x, y, 0.95, 0.85), lite(cloth, .6), 0.7); F.fillonly(ell(x, y, 0.3, 0.3), '#C9A55E', 0.9)
    if deco == 'strap':        # the backpack straps of someone who has just flown in
        for sd in (-1, 1):
            F.sh(band([(sd * 5.4, -6), (sd * 6.2, 2), (sd * 5.8, 12)], 2.8), '#46505A', 0.5)
        F.ln('M-5.6 5.4 L5.6 5.4', '#46505A', 0.9, 0.9)
    if deco == 'apron':
        F.sh(bez([(-5.2, -0.2), (5.2, -0.2), (7.3, 13.2), (-7.3, 13.2)], True), '#EFE6CC', 0.55)
        for sd in (-1, 1):
            F.ln('M%.1f 0 L%.1f -5.2' % (sd * 4.9, sd * 4.0), INK, 0.4, 0.7)
        F.sh('M-3 7 h6 v4.4 h-6Z', '#E0D2B0', 0.35, grad=False)
    # soft fold lines
    fo = dark(cloth, .5)
    F.ln('M-7 7 Q-6 10.5 -7.6 12.9', fo, 0.45, 0.5)
    F.ln('M7.6 6.4 Q6 10 7.4 12.9', fo, 0.45, 0.5)
    F.ln('M-3 9 Q-2.2 11.4 -3.4 13.2', fo, 0.4, 0.4)
    F.ln('M-6.8 -3 Q-4 -2 -2 -4', fo, 0.4, 0.4)
    F.ln('M6.8 -3 Q4 -2 2 -4', fo, 0.4, 0.4)

    # arms + hands
    hands = cfg.get('hands', ((-8.6, 12.6), (8.6, 12.6)))
    for sd, (hx, hy) in zip((-1, 1), hands):
        sx, sy = sd * 9.6 * k, -3.0
        ex, ey = (sx + hx) / 2 + sd * 2.4, (sy + hy) / 2 + 1.2
        F.sh(band([(sx, sy), (ex, ey), (hx, hy - 2.2)], 4.4, 3.7), cloth, 0.6)
        F.ln('M%.2f %.2f Q%.2f %.2f %.2f %.2f' % (sx + sd * -1.5, sy + 3, ex - sd * 1.4, ey, hx - sd * 0.8, hy - 4), fo, 0.4, 0.45)
        F.sh(bez([(hx - 2.0, hy - 1.8), (hx + 2.0, hy - 1.8), (hx + 2.3, hy + 1.6), (hx, hy + 3.1), (hx - 2.3, hy + 1.6)], True), SKIN, 0.5)
        for i in (-1, 0, 1):
            F.ln('M%.2f %.2f l%.2f 1.2' % (hx + i * 0.8, hy + 1.9, i * 0.2), SKIN_D, 0.3, 0.8)
    if cfg.get('beads'):                      # a prayer-bead bracelet at the left wrist
        hx, hy = hands[1]
        for i in range(6):
            a = i / 5 * math.pi
            F.sh(ell(hx + 2.4 * math.cos(a) * 0.9, hy - 1.7 + 0.9 * math.sin(a), 0.62, 0.62), '#C98FA0', 0.25, grad=False)

    # held things
    pr = cfg.get('prop')
    (lx, ly), (rx, ry) = hands
    if pr == 'cup':
        F.sh(bez([(rx - 2.4, ry - 3.4), (rx + 2.4, ry - 3.4), (rx + 1.8, ry + 1.4), (rx - 1.8, ry + 1.4)], True), '#F0E7D2', 0.45)
        F.sh(ell(rx, ry - 3.3, 2.4, 0.8), '#7A6A46', 0.35, grad=False)
    elif pr == 'glass':
        F.sh(bez([(lx - 1.6, ly - 5), (lx + 1.6, ly - 5), (lx + 1.3, ly + 1.2), (lx - 1.3, ly + 1.2)], True), '#E4B65E', 0.42)
        F.fillonly(bez([(lx - 1.2, ly - 3.2), (lx + 1.2, ly - 3.2), (lx + 1.0, ly + 1), (lx - 1.0, ly + 1)], True), '#FFF3D0', 0.5)
    elif pr == 'ladle':
        F.ln('M%.2f %.2f L%.2f %.2f' % (rx, ry, rx + 3.4, ry - 11), '#4A3A2A', 0.9, 1)
        F.sh(ell(rx + 3.8, ry - 12.4, 2.2, 1.5), '#9BAABC', 0.5)
    elif pr == 'tray':
        F.sh(bez([(-10, 11), (10, 11), (11, 14.6), (-11, 14.6)], True), '#B8996A', 0.6)
        for i, c in enumerate(('#E6B85C', '#A8B79C', '#E6B85C')):
            F.sh(bez([(-6.4 + i * 6 - 1.4, 7), (-6.4 + i * 6 + 1.4, 7), (-6.4 + i * 6 + 1.2, 11), (-6.4 + i * 6 - 1.2, 11)], True), c, 0.42)
    elif pr == 'phone':
        F.sh('M%.2f %.2f h3.2 v5.4 h-3.2Z' % (rx - 5.8, ry - 8.2), '#2E2A26', 0.45, grad=False)
        F.fillonly('M%.2f %.2f h2.2 v4.2 h-2.2Z' % (rx - 5.3, ry - 7.7), '#9BC1D6', 0.95)
    elif pr == 'envelope':
        F.sh('M%.2f %.2f h5 v3.5 h-5Z' % (rx - 3.4, ry - 3.4), '#C4665A', 0.45, grad=False)
        F.ln('M%.2f %.2f l2.5 1.9 l2.5 -1.9' % (rx - 3.4, ry - 3.4), '#7A2E24', 0.35, 0.8)
        F.sh(ell(rx - 0.9, ry - 1.6, 0.7, 0.7), '#C9A55E', 0.25, grad=False)
    elif pr == 'case':       # the player carries a small roll-aboard handle
        F.ln('M%.2f %.2f L%.2f %.2f' % (rx, ry, rx + 1.4, ry - 7), '#46505A', 0.9, 1)

    # head
    hx0, hy0 = 0.0, -13.6
    for sd in (-1, 1):                                    # ears
        F.sh(ell(sd * 6.5, -12.6, 1.2, 1.9), SKIN, 0.45)
    F.sh(bez([(0, -21), (5.3, -19.2), (6.6, -13.4), (5.3, -8.8), (2.7, -6.2), (0, -5.8), (-2.7, -6.2), (-5.3, -8.8), (-6.6, -13.4), (-5.3, -19.2)], True), SKIN, 0.62)
    # face
    br = dark(hair, .2) if not old else '#8A857C'
    for sd in (-1, 1):
        F.ln('M%.2f -15.2 Q%.2f -16.1 %.2f -15.4' % (sd * 1.4, sd * 2.9, sd * 4.5), br, 0.55, 0.9)
        F.ln('M%.2f -13.1 Q%.2f -12.0 %.2f -13.1' % (sd * 1.5, sd * 2.9, sd * 4.3), INK, 0.62, 1)       # lowered eyelids
        F.ln('M%.2f -13.2 l%.2f -0.5' % (sd * 4.3, sd * 0.5), INK, 0.4, 0.9)
        F.fillonly(ell(sd * 3.9, -10.4, 1.8, 1.2), '#E59A88', 0.3 if not child else 0.5)
    F.ln('M0 -12.2 Q0.9 -10.4 -0.2 -9.8', SKIN_D, 0.5, 1)
    F.sh('M-1.9 -8.6 Q0 -7.7 1.9 -8.6 Q0 -9.5 -1.9 -8.6Z', LIP, 0.3, grad=False)
    if old:
        for y in (-18.0, -17.0):
            F.ln('M-3.6 %.1f Q0 %.1f 3.6 %.1f' % (y, y - 0.5, y), SKIN_D, 0.3, 0.6)
        F.ln('M-2.6 -10.8 Q-3.7 -9 -2.9 -7.4', SKIN_D, 0.3, 0.55)
        F.ln('M2.6 -10.8 Q3.7 -9 2.9 -7.4', SKIN_D, 0.3, 0.55)
        for x, y in ((-4.5, -17.4), (4.8, -16.2), (-3.9, -9.6)):
            F.fillonly(ell(x, y, 0.35, 0.35), '#A98660', 0.6)
    if cfg.get('glasses'):
        for sd in (-1, 1):
            F.ln(ell(sd * 2.95, -13.0, 1.9, 1.5), INK, 0.4, 0.85)
        F.ln('M-1.1 -13.2 Q0 -13.8 1.1 -13.2', INK, 0.4, 0.85)
        F.ln('M-4.9 -13 L-6.4 -12.8', INK, 0.35, 0.8); F.ln('M4.9 -13 L6.4 -12.8', INK, 0.35, 0.8)

    # hair
    cap_in = [(5.8, -14.8), (3.6, -17.7), (0.2, -18.8), (-3.4, -17.7), (-5.8, -14.8)]
    cap_out = [(-6.9, -12.4), (-6.8, -17.8), (-3.4, -22.0), (0.0, -22.6), (3.4, -22.0), (6.8, -17.8), (6.9, -12.4)]
    if st in ('short',):
        cap_in = [(5.9, -15.2), (3.5, -17.9), (0, -18.3), (-3.5, -17.9), (-5.9, -15.2)]
    if st == 'child':
        cap_in = [(5.8, -15.4), (3.0, -17.6), (-1.0, -18.0), (-3.6, -17.4), (-5.8, -15.4)]
    hairp = bez(cap_out + cap_in, True)
    if st == 'bun-high':
        F.sh(ell(0, -25.4, 3.5, 2.9), hair, 0.5); F.ln('M-2.4 -23.4 Q0 -22.7 2.4 -23.4', INK, 0.4, 0.7)
    if st == 'bun-low' and cfg.get('bunback'):
        pass
    F.sh(hairp, hair, 0.55)
    if st in ('bob', 'bun-low', 'bun-high'):
        ext = 6.2 if st == 'bob' else 2.4
        for sd in (-1, 1):
            F.sh(bez([(sd * 6.9, -13.6), (sd * 7.4, -9.0 + (0 if st == 'bob' else -2.5)), (sd * (7.0 if st == 'bob' else 6.4), -5.8 + (0 if st == 'bob' else -3.5)), (sd * 5.4, -7.0 + (0 if st == 'bob' else -3.5)), (sd * 5.8, -11.6)], True), hair, 0.5)
    if st == 'long':
        for sd in (-1, 1):
            F.sh(bez([(sd * 6.9, -13.6), (sd * 8.2, -4), (sd * 8.6, 6.5), (sd * 6.4, 7.5), (sd * 5.9, -2), (sd * 5.7, -11.6)], True), hair, 0.5)
    if st == 'child':
        for sd in (-1, 1):
            F.sh(ell(sd * 8.4, -14.8, 2.7, 3.4), hair, 0.5)
            F.sh(ell(sd * 7.0, -17.4, 1.1, 1.1), '#C4665A', 0.3, grad=False)
    F.ln('M-2.4 -21 Q-4.6 -18.4 -5.4 -15.2', hl, 0.35, 0.75)
    F.ln('M1.4 -21.6 Q3.6 -19.6 4.6 -16.6', hl, 0.35, 0.75)
    F.ln('M0.2 -22.3 L0.1 -18.9', hl, 0.3, 0.6)
    if cfg.get('headband') or st == 'child':
        pass

    body = ''.join(F.out)
    return ('<g transform="translate(%.1f %.1f) scale(%.3f)"><defs>%s</defs>%s</g>' % (cx, cy, s, ''.join(F.defs), body))
