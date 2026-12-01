"""Hand-painted shape toolkit. Every shape is a smooth, slightly irregular curve; no ruler lines.
All functions return SVG path data (or SVG strings) and take a seeded random.Random for repeatability."""
import math, random


class Noise:
    """Smooth 1-D value noise on t in [0,1]; periodic=True wraps so tiles stay seamless."""
    def __init__(s, rng, n=10, periodic=False):
        base = [rng.uniform(-1, 1) for _ in range(n)]
        s.n = n
        s.periodic = periodic
        s.v = base + base[:3] if periodic else base + [rng.uniform(-1, 1) for _ in range(3)]

    def __call__(s, t):
        if s.periodic:
            t = t % 1.0
            x = t * s.n
        else:
            x = min(max(t, 0), 1) * s.n
        i = int(x)
        f = x - i
        f = f * f * (3 - 2 * f)
        return s.v[i] * (1 - f) + s.v[i + 1] * f


def cr(pts, closed=False, per=8):
    """Catmull-Rom spline through pts, returned as a dense point list."""
    n = len(pts)
    out = []
    segs = n if closed else n - 1
    for i in range(segs):
        if closed:
            p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        else:
            p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]
        for s in range(per):
            t = s / per
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                                    + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3) for k in (0, 1)))
    if not closed:
        out.append(tuple(pts[-1]))
    return out


def dense(pts, step=2.2, closed=False):
    """Spline through pts with about `step` px between samples."""
    L = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    segs = max(len(pts) - 1, 1)
    per = max(3, int(math.ceil(L / segs / step)))
    return cr(pts, closed, per)


def bez(pts, closed=True):
    """Smooth cubic-Bezier path through pts."""
    n = len(pts)
    d = 'M%.1f %.1f' % tuple(pts[0])
    segs = n if closed else n - 1
    for i in range(segs):
        p0 = pts[(i - 1) % n] if closed or i > 0 else pts[0]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if closed or i + 2 < n else pts[-1]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += 'C%.1f %.1f %.1f %.1f %.1f %.1f' % (c1 + c2 + tuple(p2))
    return d + ('Z' if closed else '')


def shape(pts, rng, j=2.0):
    """A closed organic shape through rough control points, each nudged by up to j px."""
    return bez([(x + rng.uniform(-j, j), y + rng.uniform(-j, j)) for x, y in pts], True)


def blob(cx, cy, rx, ry, rng, rot=0, wob=0.1, n=10):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    pts = []
    for i in range(n):
        th = 2 * math.pi * i / n + rng.uniform(-0.12, 0.12)
        r = 1 + rng.uniform(-wob, wob)
        x, y = rx * r * math.cos(th), ry * r * math.sin(th)
        pts.append((cx + x * c - y * s, cy + x * s + y * c))
    return bez(pts, True)


def ribbon(pts, w, rng, a=0.1, b=0.55, wob=0.25, edge=0.3, tip=0.0, flat=False, w1=None):
    """A brush stroke along pts: round start, long taper, wobbling width and edge.
    a = fraction of the stroke used to swell from the start; b = where the taper begins."""
    c = dense(pts) if len(pts) < 14 else list(pts)
    N = len(c)
    nz = Noise(rng, 8)
    e1, e2 = Noise(rng, 28), Noise(rng, 28)
    L, R = [], []
    for i, (x, y) in enumerate(c):
        t = i / (N - 1)
        j0, j1 = max(i - 1, 0), min(i + 1, N - 1)
        dx, dy = c[j1][0] - c[j0][0], c[j1][1] - c[j0][1]
        l = math.hypot(dx, dy) or 1
        nx, ny = -dy / l, dx / l
        ramp = (1 - (1 - min(1, t / a)) ** 2) if a > 0 else 1
        tail = (1 - (max(0, (t - b) / (1 - b))) ** 1.6) if b < 1 else 1
        prof = 1 if flat else max(ramp * tail, tip)
        lin = 1 if w1 is None else (1 + (w1 / w - 1) * t)
        ww = max(w * lin * prof * (1 + wob * nz(t)) * 0.5, 0)
        L.append((x + nx * (ww + edge * e1(t) * min(1, prof * 3)), y + ny * (ww + edge * e1(t) * min(1, prof * 3))))
        R.append((x - nx * (ww + edge * e2(t) * min(1, prof * 3)), y - ny * (ww + edge * e2(t) * min(1, prof * 3))))
    P = L + R[::-1]
    return 'M' + 'L'.join('%.1f %.1f' % p for p in P) + 'Z'


def bristle(pts, w, n, rng, a=0.05, b=0.6, spread=1.0):
    """A dry-brush stroke: n separate hair-thin strokes side by side, each starting and stopping at its own point."""
    c = dense(pts)
    N = len(c)
    nrm = []
    for i in range(N):
        j0, j1 = max(i - 1, 0), min(i + 1, N - 1)
        dx, dy = c[j1][0] - c[j0][0], c[j1][1] - c[j0][1]
        l = math.hypot(dx, dy) or 1
        nrm.append((-dy / l, dx / l))
    out = []
    for j in range(n):
        off = ((j / max(n - 1, 1)) - 0.5) * w * spread + rng.uniform(-0.3, 0.3) * w / n
        s, e = rng.uniform(0, 0.18), rng.uniform(0.68, 1.0)
        i0, i1 = int(s * (N - 1)), int(e * (N - 1))
        if i1 - i0 < 4:
            continue
        sub = [(c[i][0] + nrm[i][0] * off, c[i][1] + nrm[i][1] * off) for i in range(i0, i1 + 1)]
        out.append(ribbon(sub, w / n * rng.uniform(0.8, 1.7), rng, a=a, b=b, edge=0.12, wob=0.5))
    return ''.join(out)


def loop(pts, w, rng, wob=0.4, edge=0.25):
    """A hand-drawn closed ring (even-odd path) through pts, with a width that swells and thins."""
    c = cr(pts, True, 12)
    N = len(c)
    nz = Noise(rng, 9, periodic=True)
    e1, e2 = Noise(rng, 22, periodic=True), Noise(rng, 22, periodic=True)
    O, I = [], []
    for i in range(N):
        p, q = c[(i - 1) % N], c[(i + 1) % N]
        dx, dy = q[0] - p[0], q[1] - p[1]
        l = math.hypot(dx, dy) or 1
        nx, ny = -dy / l, dx / l
        t = i / N
        ww = w * (1 + wob * nz(t)) / 2
        x, y = c[i]
        O.append((x + nx * (ww + edge * e1(t)), y + ny * (ww + edge * e1(t))))
        I.append((x - nx * (ww + edge * e2(t)), y - ny * (ww + edge * e2(t))))
    return ('M' + 'L'.join('%.1f %.1f' % p for p in O) + 'Z' + 'M' + 'L'.join('%.1f %.1f' % p for p in I[::-1]) + 'Z')


def arc_stroke(cx, cy, r0, r1, a0, a1, w, rng, jit=0.8, a=0.07, b=0.65, wob=0.35):
    """One brush sweep around a centre; radius drifts from r0 to r1, like a ring painted in a single turn."""
    n = 9
    pts = []
    for i in range(n):
        t = i / (n - 1)
        th = math.radians(a0 + (a1 - a0) * t)
        r = r0 + (r1 - r0) * t + rng.uniform(-jit, jit)
        pts.append((cx + r * math.cos(th), cy + r * math.sin(th)))
    return ribbon(pts, w, rng, a=a, b=b, wob=wob, edge=0.2)


def leaf(x0, y0, ang, length, wid, rng, bulge=0.5):
    """A leaf outline from base to tip. Returns (path, centreline points, half-width fn)."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    ts = [0, 0.22, 0.5, 0.78, 1.0]
    hw = [0.0, 0.72, 1.0, 0.66, 0.0]
    sway = rng.uniform(-0.08, 0.08) * length
    cen, left, right = [], [], []
    for t, h in zip(ts, hw):
        d = t * length
        off = sway * math.sin(math.pi * t)
        px, py = x0 + ca * d - sa * off, y0 + sa * d + ca * off
        cen.append((px, py))
        hhalf = h * wid / 2 * (1 + rng.uniform(-0.1, 0.1)) * (1 if t not in (0, 1) else 0)
        left.append((px - sa * hhalf, py + ca * hhalf))
        right.append((px + sa * hhalf, py - ca * hhalf))
    path = bez(left + right[::-1][1:-1], True)
    return path, cen


def spiral(cx, cy, r, turns, rot, rng, w=1.6):
    pts = []
    n = int(turns * 9) + 2
    for i in range(n):
        t = i / (n - 1)
        th = math.radians(rot + 360 * turns * t)
        rr = r * (1 - 0.82 * t) + rng.uniform(-0.4, 0.4)
        pts.append((cx + rr * math.cos(th), cy + rr * math.sin(th)))
    return ribbon(pts, w, rng, a=0.1, b=0.6, wob=0.4, edge=0.12)


def swatch(x, y, w, h, rng, j=3.0, inset=7):
    """A painted block: a rectangle-ish region with soft corners and an uneven edge."""
    pts = [(x + inset, y + inset), (x + w * 0.5, y + rng.uniform(-1, 2)), (x + w - inset, y + inset),
           (x + w + rng.uniform(-2, 1), y + h * 0.5), (x + w - inset, y + h - inset), (x + w * 0.5, y + h + rng.uniform(-2, 1)),
           (x + inset, y + h - inset), (x + rng.uniform(-1, 2), y + h * 0.5)]
    return shape(pts, rng, j)


def defs(p, seed=3, W=240, H=300):
    """Texture filters for one illustration. p is a unique id prefix.
    w: broad wet wash (wobbly edge + soft mottle); m: smaller wash; f: fine hand wobble for linework;
    s: sponge dabs; d: dry-brush streaks."""
    box = 'filterUnits="userSpaceOnUse" x="-30" y="-30" width="%d" height="%d"' % (W + 60, H + 60)
    mot = '0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.32 0 0 0 0.84'
    return (
        '<defs>'
        '<filter id="%(p)sw" %(box)s><feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="3" seed="%(s)d" result="wp"/>'
        '<feDisplacementMap in="SourceGraphic" in2="wp" scale="11" xChannelSelector="R" yChannelSelector="G" result="d1"/>'
        '<feTurbulence type="fractalNoise" baseFrequency="0.09" numOctaves="2" seed="%(s2)d" result="wp2"/>'
        '<feDisplacementMap in="d1" in2="wp2" scale="3" xChannelSelector="G" yChannelSelector="R" result="d2"/>'
        '<feTurbulence type="fractalNoise" baseFrequency="0.05 0.035" numOctaves="3" seed="%(s3)d" result="mn"/>'
        '<feColorMatrix in="mn" type="matrix" values="%(mot)s" result="ma"/>'
        '<feComposite in="d2" in2="ma" operator="in"/></filter>'
        '<filter id="%(p)sm" %(box)s><feTurbulence type="fractalNoise" baseFrequency="0.03" numOctaves="3" seed="%(s)d" result="wp"/>'
        '<feDisplacementMap in="SourceGraphic" in2="wp" scale="5" xChannelSelector="R" yChannelSelector="G" result="d1"/>'
        '<feTurbulence type="fractalNoise" baseFrequency="0.11" numOctaves="2" seed="%(s2)d" result="wp2"/>'
        '<feDisplacementMap in="d1" in2="wp2" scale="1.8" xChannelSelector="G" yChannelSelector="R" result="d2"/>'
        '<feTurbulence type="fractalNoise" baseFrequency="0.06" numOctaves="3" seed="%(s3)d" result="mn"/>'
        '<feColorMatrix in="mn" type="matrix" values="%(mot)s" result="ma"/>'
        '<feComposite in="d2" in2="ma" operator="in"/></filter>'
        '<filter id="%(p)sf" %(box)s><feTurbulence type="fractalNoise" baseFrequency="0.07" numOctaves="2" seed="%(s2)d" result="wp"/>'
        '<feDisplacementMap in="SourceGraphic" in2="wp" scale="2.2" xChannelSelector="R" yChannelSelector="G"/></filter>'
        '<filter id="%(p)ss" %(box)s><feTurbulence type="fractalNoise" baseFrequency="0.3" numOctaves="3" seed="%(s3)d" result="n"/>'
        '<feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  6 0 0 0 -2.95" result="a"/>'
        '<feTurbulence type="fractalNoise" baseFrequency="0.04" numOctaves="2" seed="%(s)d" result="wp"/>'
        '<feDisplacementMap in="SourceGraphic" in2="wp" scale="6" xChannelSelector="R" yChannelSelector="G" result="d"/>'
        '<feComposite in="d" in2="a" operator="in"/></filter>'
        '<filter id="%(p)sd" %(box)s><feTurbulence type="fractalNoise" baseFrequency="0.012 0.6" numOctaves="2" seed="%(s2)d" result="n"/>'
        '<feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  3.4 0 0 0 -1.2" result="a"/>'
        '<feComposite in="SourceGraphic" in2="a" operator="in"/></filter>'
        '</defs>' % dict(p=p, box=box, s=seed, s2=seed + 7, s3=seed + 13, mot=mot))


def wave_row(W, y0, amp, period, w, rng, ph=0.0):
    """A hand-painted wavy line that repeats seamlessly every W px (everything is periodic in x)."""
    nd, nw = Noise(rng, 6, True), Noise(rng, 7, True)
    xs = [i * 1.6 - 8 for i in range(int((W + 16) / 1.6) + 1)]
    cen = [(x, y0 + amp * math.sin(2 * math.pi * x / period + ph) + 1.3 * nd(x / W)) for x in xs]
    L, R = [], []
    for i, (x, y) in enumerate(cen):
        p, q = cen[max(i - 1, 0)], cen[min(i + 1, len(cen) - 1)]
        dx, dy = q[0] - p[0], q[1] - p[1]
        l = math.hypot(dx, dy) or 1
        nx, ny = -dy / l, dx / l
        ww = w * (1 + 0.4 * nw(x / W)) / 2
        L.append((x + nx * ww, y + ny * ww))
        R.append((x - nx * ww, y - ny * ww))
    P = L + R[::-1]
    return 'M' + 'L'.join('%.1f %.1f' % p for p in P) + 'Z'


def mask_svg(w, h, parts):
    """parts: list of (path data, fill-rule). Black on transparent, ready to use as a CSS mask."""
    body = ''.join("<path fill-rule='%s' d='%s'/>" % (rule, d) for d, rule in parts)
    return "<svg xmlns='http://www.w3.org/2000/svg' width='%d' height='%d' viewBox='0 0 %d %d'>%s</svg>" % (w, h, w, h, body)


def pattern_masks():
    import random as _r
    out = {}
    r = _r.Random(2)
    out['wave'] = mask_svg(96, 24, [(wave_row(96, 5.5, 2.6, 48, 1.7, r, 0.0), 'nonzero'),
                                    (wave_row(96, 13, 2.8, 48, 2.2, r, 0.7), 'nonzero'),
                                    (wave_row(96, 20, 2.6, 48, 1.6, r, 1.4), 'nonzero')])
    r = _r.Random(4)
    loz = loop([(24 + r.uniform(-1, 1), 6 + r.uniform(-1, 1)), (42 + r.uniform(-1, 1), 24 + r.uniform(-1, 1)),
                (24 + r.uniform(-1, 1), 42 + r.uniform(-1, 1)), (6 + r.uniform(-1, 1), 24 + r.uniform(-1, 1))], 3.4, r)
    dab = lambda cx, cy, rx, ry, sd: blob(cx, cy, rx, ry, _r.Random(sd), wob=0.18, n=7)
    out['tile'] = mask_svg(48, 48, [(loz, 'evenodd'), (dab(24, 24, 3.2, 2.8, 9), 'nonzero')] +
                           [(dab(x, y, 4.2, 3.8, 5), 'nonzero') for x, y in ((0, 0), (48, 0), (0, 48), (48, 48))])
    r = _r.Random(6)
    out['bowl'] = mask_svg(60, 60, [(arc_stroke(30, 30, 25.5, 22.5, -78, 262, 3.8, r), 'nonzero'),
                                    (arc_stroke(30, 30, 15, 12.8, 36, 372, 3.0, r), 'nonzero'),
                                    (blob(30, 30, 3.6, 3.2, r, wob=0.2, n=7), 'nonzero')])
    r = _r.Random(8)
    petals = []
    for cx, cy in ((16, 9), (16, 23), (9, 16), (23, 16)):
        pts = [(cx + 6 * math.cos(math.radians(a)) + r.uniform(-0.8, 0.8), cy + 6 * math.sin(math.radians(a)) + r.uniform(-0.8, 0.8)) for a in range(0, 360, 60)]
        petals.append((loop(pts, 1.9, r), 'evenodd'))
    out['quat'] = mask_svg(32, 32, petals)
    return out
