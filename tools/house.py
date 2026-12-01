"""Top-down brush-painted Tết house for the playable prototype.
Emits two full SVG layers of the same geometry (warm/patterned and cold/flat) with the
NPCs baked into both, plus a separate player sprite."""
import json, math, random
from paths import ROOT, BUILD, IMG, ASSETS_JSON, out as out_path
from brush import *

W, H = 1040, 760

SILK_GROUND = '#EDE4CF'

# Tranh lụa: pigment soaks into the cloth, so nothing is fully opaque and the silk shows through.
WARM = dict(
    ground=SILK_GROUND, line='#9C8A6E', ink='#4A4034', gold='#C9A55E', goldInk='#A8873F',
    lacquer='#C4665A', brocade='#A85449', terracotta='#C98A68', ochre='#D9B46E',
    celadon='#A8B79C', leaf='#9BA77E', leafDeep='#6E7A52', cinnabar='#B05B3E',
    lantern='#D08A5C', skin='#E8CDAE', silk='#E2CB92', ochreSilk='#D3B98C',
    slate='#9BAABC', water='#7E93A8', hair='#4A423A', paper='#E0D8C0', jade='#A6C4B0',
    kitchen='#C08C72', peach='#E2A8B4', wood='#B5906A', woodDeep='#8A6A4A', cream='#F6EFDC')

def _mix(hexa, hexb, t):
    a = [int(hexa[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(hexb[i:i + 2], 16) for i in (1, 3, 5)]
    return '#%02X%02X%02X' % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))

# Where you are not attending, the pigment has not gone on at all: raw silk, with a ghost of
# what is there. Inattention is not a filter over the house — it is the house unpainted.
COLD = {k: (SILK_GROUND if k == 'ground' else _mix(v, '#E6DDC6', 0.52)) for k, v in WARM.items()}
COLD['ink'] = _mix(WARM['ink'], '#E6DDC6', 0.38)
COLD['line'] = _mix(WARM['line'], '#E6DDC6', 0.44)

# ---- rooms: name, x, y, w, h, floor-colour key, pattern key, label
ROOMS = [
    ('buong',  60,  40, 290, 360, 'celadon',   'plank', 'Buồng'),
    ('khach',  350, 40, 350, 360, 'ochreSilk', 'check', 'Phòng khách'),
    ('bep',    700, 40, 280, 360, 'kitchen',   'brick', 'Bếp'),
    ('hien',   60, 400, 920, 100, 'paper',     'loz',   'Hiên'),
    ('san',    40, 500, 960, 240, 'ochreSilk', 'enc',   'Sân'),
]
# walkable rectangles, including the door gaps that bridge rooms to the veranda
WALK = [(70, 50, 270, 345), (360, 50, 330, 345), (710, 50, 260, 345),
        (160, 378, 90, 32), (480, 378, 100, 32), (820, 378, 90, 32),
        (70, 403, 900, 95), (50, 492, 940, 242)]

# furniture you cannot walk through (x, y, w, h)
BLOCK = [(82, 84, 154, 100), (248, 48, 92, 50), (68, 248, 50, 88), (266, 336, 70, 48),
         (642, 148, 52, 128), (364, 260, 38, 116), (370, 148, 26, 98), (436, 52, 176, 70), (518, 234, 84, 68),
         (726, 68, 154, 68), (926, 50, 48, 238), (712, 332, 52, 52),
         (908, 596, 44, 98), (62, 660, 68, 62), (774, 442, 130, 38)]

NPCS = [
    dict(id='ba',   x=190, y=176, hair='#B5B0A6', cloth='#8C8470', scale=1.55, style='bun-low',  prop=None,   stoop=1, old=True, deco='buttons', glasses=1, beads=1, legs='#3A2E28',
         hands=((-7.6, 12.2), (7.6, 12.2))),
    dict(id='ong',  x=452, y=176, hair='#9A968E', cloth='#5F7186', scale=1.6,  style='short',    prop='cup',  stoop=1, old=True, deco='polo', glasses=1, legs='#4A4640',
         hands=((-8.6, 12.4), (6.4, 7.6))),
    dict(id='cau',  x=648, y=312, hair='#1E1C16', cloth='#86905C', scale=1.75, style='short',    prop='glass', deco='stripe', legs='#4A4A52',
         hands=((-6.0, 6.8), (8.6, 12.6))),
    dict(id='me',   x=786, y=212, hair='#1E1C16', cloth='#BF4530', scale=1.6,  style='bun-high', prop='ladle', deco='apron', legs='#2E2A26',
         hands=((-8.6, 12.6), (7.4, 8.0))),
    dict(id='di',   x=922, y=302, hair='#241F1A', cloth='#B8873F', scale=1.58, style='bob',      prop='tray', deco='print', legs='#3A302A',
         hands=((-9.0, 11.0), (9.0, 11.0))),
    dict(id='linh', x=285, y=452, hair='#1E1C16', cloth='#E0C878', scale=1.6,  style='long',     prop='phone', deco='plain', legs='#5F7B96',
         hands=((-8.6, 12.6), (5.2, 3.4))),
    dict(id='na',   x=660, y=620, hair='#1E1C16', cloth='#C4512D', scale=1.05, style='child',    prop='envelope', deco='print', legs='#3A3030',
         hands=((-8.0, 12.2), (8.0, 12.2))),
]
ALTAR = dict(x=525, y=92)
PLAYER = dict(x=520, y=690)

def P(d, fill, flt=None, op=None, rule=None):
    return '<path d="%s" fill="%s"%s%s%s/>' % (
        d, fill, ' fill-rule="evenodd"' if rule else '',
        ' filter="url(#%s)"' % flt if flt else '', ' opacity="%s"' % op if op else '')


def tiles(rng):
    """Floor patterns: encaustic cement tile, lozenge tile, planks, checker, small square tiles."""
    I = '#4A4034'
    petals = ''.join('<ellipse cx="0" cy="-10" rx="4" ry="9" transform="rotate(%d)" fill="#C4665A" stroke="%s" stroke-width=".8"/>' % (i * 45, I) for i in range(8))
    leaves = ''.join('<ellipse cx="%d" cy="%d" rx="3.2" ry="7.5" transform="rotate(%d %d %d)" fill="#7F9A7C" stroke="%s" stroke-width=".7"/>' % (x, y, r, x, y, I)
                     for x, y, r in ((36, 3, 0), (36, 69, 0), (3, 36, 90), (69, 36, 90)))
    corners = ''.join('<circle cx="%d" cy="%d" r="17" fill="#D9B46E" stroke="#B05B3E" stroke-width="3.4"/><circle cx="%d" cy="%d" r="8" fill="#F1E6C8" stroke="%s" stroke-width=".8"/>' % (x, y, x, y, I)
                      for x, y in ((0, 0), (72, 0), (0, 72), (72, 72)))
    out = ('<pattern id="pEnc" width="72" height="72" patternUnits="userSpaceOnUse">'
           '<rect width="72" height="72" fill="#F3E8CC"/>' + corners + leaves +
           '<g transform="translate(36 36)">' + petals + '<circle r="5.4" fill="#C9A55E" stroke="%s" stroke-width=".9"/><circle r="2" fill="#B05B3E"/></g>' % I +
           '<rect x=".5" y=".5" width="71" height="71" fill="none" stroke="%s" stroke-width="1.1" opacity=".7"/></pattern>' % I)
    out += ('<pattern id="pLoz" width="30" height="30" patternUnits="userSpaceOnUse"><rect width="30" height="30" fill="#EFE4C6"/>'
            '<path d="M15 2 L28 15 L15 28 L2 15Z" fill="#D7A878" stroke="%s" stroke-width=".8"/><path d="M15 8 L22 15 L15 22 L8 15Z" fill="#F3E8CC" stroke="%s" stroke-width=".6"/>'
            '<circle cx="15" cy="15" r="1.6" fill="#B05B3E"/><rect x=".4" y=".4" width="29.2" height="29.2" fill="none" stroke="%s" stroke-width=".9" opacity=".6"/></pattern>' % (I, I, I))
    out += ('<pattern id="pPlank" width="120" height="48" patternUnits="userSpaceOnUse">'
            '<rect width="120" height="24" fill="#D6C095"/><rect y="24" width="120" height="24" fill="#CDB588"/>'
            '<path d="M0 .5H120M0 24.5H120M0 47.5H120M46 0V24M96 24V48" stroke="%s" stroke-width="1" opacity=".65" fill="none"/>'
            '<path d="M6 8 Q30 5 60 9 T112 8M8 15 Q40 17 70 14 T116 16M4 32 Q30 29 58 33 T108 32M10 40 Q44 42 74 39 T118 41" stroke="#8A6A4A" stroke-width=".7" opacity=".5" fill="none"/></pattern>' % I)
    out += ('<pattern id="pCheck" width="64" height="64" patternUnits="userSpaceOnUse"><rect width="64" height="64" fill="#F0E4C4"/>'
            '<rect width="32" height="32" fill="#D9B98A"/><rect x="32" y="32" width="32" height="32" fill="#D9B98A"/>'
            '<path d="M16 6 L26 16 L16 26 L6 16Z" fill="#F0E4C4" stroke="%s" stroke-width=".7"/><path d="M48 38 L58 48 L48 58 L38 48Z" fill="#F0E4C4" stroke="%s" stroke-width=".7"/>'
            '<path d="M32 0V64M0 32H64" stroke="%s" stroke-width="1" opacity=".55"/><rect x=".5" y=".5" width="63" height="63" fill="none" stroke="%s" stroke-width="1" opacity=".55"/></pattern>' % (I, I, I, I))
    out += ('<pattern id="pBrick" width="36" height="36" patternUnits="userSpaceOnUse"><rect width="36" height="36" fill="#CF8E6E"/>'
            '<rect x="1" y="1" width="16" height="16" fill="#C98062"/><rect x="19" y="19" width="16" height="16" fill="#C98062"/>'
            '<path d="M0 18H36M18 0V36" stroke="%s" stroke-width="1.6" opacity=".5"/><path d="M0 .5H36M.5 0V36" stroke="%s" stroke-width="1.1" opacity=".5"/></pattern>' % (I, I))
    return out


from figure import figure, INK, mix, lite, dark


def person(cx, cy, cfg, pal, rng, cold=False):
    return figure(cx, cy, cfg, 'n%d' % (abs(hash((round(cx), round(cy)))) % 9999))


def build(cold, dia='nam'):
    pal = WARM
    rng = random.Random(777)
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">' % (W, H, W, H)]
    def F(id, fq, oc, seed, sc, blur):
        r = ('<filter id="%s" filterUnits="userSpaceOnUse" x="-40" y="-40" width="%d" height="%d">'
             '<feTurbulence type="fractalNoise" baseFrequency="%s" numOctaves="%d" seed="%d" result="t"/>'
             '<feDisplacementMap in="SourceGraphic" in2="t" scale="%s" xChannelSelector="R" yChannelSelector="G"%s/>'
             % (id, W + 80, H + 80, fq, oc, seed, sc, ' result="d"' if blur else ''))
        if blur: r += '<feGaussianBlur in="d" stdDeviation="%s"/>' % blur
        return r + '</filter>'
    fl = ''.join([F('hw', .013, 3, 4, 5, .8), F('hm', .03, 3, 9, 2.4, .5), F('hf', .07, 2, 13, 1.1, 0),
                  F('hw_l', .013, 3, 4, 5, 0), F('hm_l', .03, 3, 9, 2.4, 0), F('hf_l', .07, 2, 13, 1.1, 0)])
    gr = ''.join('<linearGradient id="g_%s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>'
                 % (k, lite(v, .16), dark(v, .12)) for k, v in WARM.items())
    gr += '<linearGradient id="g_wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E6DAB9"/><stop offset="1" stop-color="#CDBB92"/></linearGradient>'
    s.append('<defs>' + fl + gr + tiles(rng) +
             '<pattern id="weave" width="3" height="3" patternUnits="userSpaceOnUse">'
             '<rect width="3" height="1" fill="#A08E6E" opacity="0.11"/>'
             '<rect width="1" height="3" fill="#A08E6E" opacity="0.08"/></pattern>'
             '</defs>')
    s.append('<rect width="%d" height="%d" fill="%s"/>' % (W, H, SILK_GROUND))
    s.append('<g style="mix-blend-mode:multiply" opacity="0.95">')
    s.append('<rect width="%d" height="%d" fill="%s"/>' % (W, H, pal['ground']))

    # floors
    for name, x, y, w, h, key, pat, label in ROOMS:
        s.append(P(swatch(x, y, w, h, rng, 2.6, 10), pal[key], 'hw'))
        pid = dict(enc='pEnc', loz='pLoz', plank='pPlank', check='pCheck', brick='pBrick')[pat]
        s.append('<path d="%s" fill="url(#%s)" opacity="%s"/>' % (swatch(x, y, w, h, rng, 2.2, 12), pid, {'enc': '.34', 'loz': '.5', 'plank': '.5', 'check': '.36', 'brick': '.42'}[pat]))

    def cover(d, key, flt='hm', op=None):
        s.append(P(d, pal[key], flt, op))

    # ---- props: opaque bodies with an ink contour; `depth` adds the visible side face
    def prop(d, key, flt='hm', op=None, ln=None, depth=0):
        solid = op is None or op >= 0.85
        if depth:
            sd = mix(pal[key], '#2A1E14', .38)
            s.append('<g transform="translate(0 %s)"><path d="%s" fill="%s" filter="url(#%s)"/>'
                     '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round" filter="url(#%s_l)"/></g>'
                     % (depth, d, sd, flt, d, INK, {'hw': 1.0, 'hm': .85, 'hf': .65}[flt], flt))
        s.append('<path d="%s" fill="%s"%s filter="url(#%s)"%s/>' % (d, 'url(#g_%s)' % key if solid else pal[key], ' fill-rule="evenodd"' if False else '', flt, ' opacity="%s"' % op if op else ''))
        if solid and ln is not False:
            s.append('<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round" stroke-opacity=".85" filter="url(#%s_l)"/>' % (d, INK, {'hw': 1.0, 'hm': .85, 'hf': .65}[flt], flt))

    def rect(x, y, w, h):
        return 'M%.1f %.1f h%.1f v%.1f h%.1f Z' % (x, y, w, h, -w)

    bl = 'peach' if dia == 'bac' else 'ochre'

    def grain(x, y, w, h, key='woodDeep', op=0.45, n=4, vert=False):
        """A few crisp grain lines, kept inside the board."""
        for i in range(n):
            t = (i + 1) / (n + 1)
            if vert:
                xx = x + w * t
                d = 'M%.1f %.1f q%.1f %.1f 0 %.1f' % (xx, y + 5, rng.uniform(-1.8, 1.8), h * 0.5, h - 12)
            else:
                yy = y + h * t
                d = 'M%.1f %.1f q%.1f %.1f %.1f 0' % (x + 5, yy, w * 0.5, rng.uniform(-1.8, 1.8), w - 12)
            s.append('<path d="%s" fill="none" stroke="%s" stroke-width=".8" stroke-linecap="round" opacity=".55"/>' % (d, pal[key]))

    # floor coverings go down first so furniture sits on them
    cover(swatch(478, 212, 168, 128, rng, 3, 9), 'brocade', 'hw', 0.6)             # rug under the tea table
    cover(swatch(488, 222, 148, 108, rng, 2.4, 8), 'gold', 'hf', 0.18)
    for x0, x1 in ((160, 250), (480, 580), (820, 910)):                            # doormats
        cover(swatch(x0 + 8, 410, x1 - x0 - 16, 18, rng, 2, 4), 'lacquer', 'hm', 0.75)
    # slanting window light
    for x0, y0, x1, y1, ww in ((120, 56, 205, 190, 24), (430, 160, 380, 330, 18), (760, 150, 820, 300, 20)):
        cover(ribbon([(x0, y0), (x1, y1)], ww, rng, a=0.05, b=0.95, flat=True), 'paper', 'hw', 0.07)

    s.append('</g>')   # end of the multiply wash: everything from here is opaque

    # walls: plaster with an ink contour; horizontal walls show their south face
    def hwall(x0, x1, y, face=True):
        s.append('<path d="%s" fill="url(#g_wall)" stroke="%s" stroke-width="1.1" filter="url(#hf_l)"/>' % (rect(x0, y - 5, x1 - x0, 10), INK))
        if face:
            s.append('<path d="%s" fill="#BBA97F" stroke="%s" stroke-width="1" filter="url(#hf_l)"/>' % (rect(x0, y + 5, x1 - x0, 9), INK))
            s.append('<path d="M%.1f %.1f H%.1f" stroke="#8A6A4A" stroke-width="1.6" opacity=".55"/>' % (x0 + 1, y + 11.5, x1 - 1))
    def vwall(x, y0, y1):
        s.append('<path d="%s" fill="url(#g_wall)" stroke="%s" stroke-width="1.1" filter="url(#hf_l)"/>' % (rect(x - 5, y0 - 5, 10, y1 - y0 + 10), INK))
    for x0, x1, y in ((60, 980, 40), (60, 160, 400), (250, 480, 400), (580, 820, 400), (910, 980, 400)):
        hwall(x0, x1, y)
    for x in (60, 980, 350, 700):
        vwall(x, 40, 400)
    for px in (160, 250, 480, 580, 820, 910):      # door posts
        s.append('<path d="%s" fill="url(#g_woodDeep)" stroke="%s" stroke-width="1"/>' % (rect(px - 3.5, 392, 7, 22), INK))

    # chiếu: woven sleeping mat in the bedroom, and a mat in the courtyard
    for mx0, my0, mw, mh, nl in ((150, 246, 150, 118, 7), (360, 560, 220, 150, 9)):
        prop(swatch(mx0, my0, mw, mh, rng, 2.4, 7), 'cream', 'hw')
        for i in range(1, nl):
            yy = my0 + 6 + i * (mh - 12) / nl
            s.append('<path d="M%.1f %.1f H%.1f" stroke="#B89B66" stroke-width="1.1" opacity=".75"/>' % (mx0 + 6, yy, mx0 + mw - 6))
        for i in range(0, nl, 2):
            yy = my0 + 6 + i * (mh - 12) / nl
            s.append('<path d="M%.1f %.1f H%.1f" stroke="#C4665A" stroke-width="1.6" opacity=".55"/>' % (mx0 + 10, yy + (mh - 12) / nl / 2, mx0 + mw - 10))

    # bàn thờ: altar table, red cloth with gold wave, five-fruit tray, incense, two candles
    ax, ay = ALTAR['x'], ALTAR['y']
    prop(swatch(ax - 95, ay - 40, 190, 70, rng, 3, 9), 'brocade', 'hw', depth=9)
    if not cold:
        s.append('<g style="--pk:%s" opacity=".55"><path d="%s" fill="url(#pWave)"/></g>' % (pal['gold'], swatch(ax - 95, ay - 40, 190, 76, rng, 2, 10)))
    for i, (dx, rx) in enumerate(((-30, 15), (0, 17), (30, 15), (-15, 11), (15, 11))):
        prop(blob(ax + dx, ay + (6 if i > 2 else -4), rx, rx * 0.8, rng, wob=0.16, n=8), ['ochre', 'jade', 'lantern', 'gold', 'leaf'][i], 'hf')
    prop(ribbon([(ax - 70, ay + 16), (ax - 70, ay - 22)], 4, rng, a=0.05, b=0.9, flat=True), 'gold', 'hf')
    prop(ribbon([(ax + 70, ay + 16), (ax + 70, ay - 22)], 4, rng, a=0.05, b=0.9, flat=True), 'gold', 'hf')
    prop(blob(ax, ay + 30, 14, 7, rng, wob=0.2, n=7), 'ochreSilk', 'hf')

    # TV on the left wall of the front room, Paris By Night playing to nobody
    prop(swatch(372, 150, 20, 92, rng, 2, 5), 'hair', 'hm')
    prop(swatch(376, 158, 11, 76, rng, 2, 4), 'slate', 'hf', 0.75)
    # tea table and stools
    prop(blob(560, 266, 44, 34, rng, wob=0.1, n=9), 'ochreSilk', 'hm', depth=7)
    prop(blob(560, 268, 13, 11, rng, wob=0.18, n=7), 'jade', 'hf')
    for sx, sy in ((508, 250), (612, 250), (560, 318)):
        prop(blob(sx, sy, 17, 14, rng, wob=0.14, n=8), 'lacquer', 'hf', depth=5)
    # bed in the back room
    prop(swatch(84, 86, 150, 90, rng, 3, 8), 'water', 'hw', depth=9)
    prop(swatch(92, 94, 60, 80, rng, 2, 7), 'paper', 'hm', 0.85)
    # kitchen: stove, two pots of bánh tét, a low table
    prop(swatch(728, 70, 150, 58, rng, 3, 8), 'hair', 'hw', depth=8)
    for px, pr in ((766, 26), (836, 21)):
        prop(blob(px, 100, pr, pr * 0.8, rng, wob=0.1, n=9), 'slate', 'hm', depth=8)
        prop(blob(px, 98, pr * 0.6, pr * 0.5, rng, wob=0.2, n=7), 'paper', 'hf', 0.5)
    prop(blob(880, 194, 48, 32, rng, wob=0.1, n=9), 'ochreSilk', 'hm', depth=7)
    if dia == 'bac':  # bánh chưng: square, tied with lạt
        for i in range(2):
            prop(swatch(848 + i * 36, 178, 30, 30, rng, 2, 5), 'leaf', 'hm')
            prop(ribbon([(848 + i * 36, 193), (878 + i * 36, 193)], 2.4, rng, a=0.05, b=0.95, flat=True), 'ochreSilk', 'hf')
            prop(ribbon([(863 + i * 36, 178), (863 + i * 36, 208)], 2.4, rng, a=0.05, b=0.95, flat=True), 'ochreSilk', 'hf')
    else:  # bánh tét: cylinders wrapped in leaf
        for i in range(3):
            prop(ribbon([(856 + i * 22, 182), (856 + i * 22, 212)], 17, rng, a=0.12, b=0.88, wob=0.1), 'leaf', 'hm')
    # cây mai in the courtyard
    prop(ribbon([(176, 690), (182, 640), (176, 600)], 13, rng, a=0.04, b=0.9, wob=0.2), 'leafDeep', 'hm')
    prop(blob(178, 582, 62, 50, rng, wob=0.14, n=11), 'leaf', 'hw')
    bl = 'peach' if dia == 'bac' else 'ochre'
    for i in range(22):
        a2 = rng.uniform(0, 6.283); rr = rng.uniform(0, 1) ** 0.5
        prop(blob(178 + 58 * rr * math.cos(a2), 582 + 46 * rr * math.sin(a2), 7, 6.4, rng, wob=0.25, n=6), bl, 'hf', 0.95)
    # plastic stools and a mat in the courtyard
    for sx, sy in ((760, 556), (828, 596), (712, 622), (806, 666)):
        prop(blob(sx, sy, 19, 15, rng, wob=0.14, n=8), 'lacquer', 'hf', depth=6)
        prop(blob(sx, sy, 12, 11, rng, wob=0.1, n=8), 'cinnabar', 'hf', 0.75)
        for k in range(3):   # the slotted seat of a plastic stool
            a3 = k * 2.09 + 0.6
            prop(ribbon([(sx + 7 * math.cos(a3) - 3, sy + 7 * math.sin(a3)), (sx + 7 * math.cos(a3) + 3, sy + 7 * math.sin(a3))], 2.2, rng, a=0.1, b=0.9, flat=True), 'hair', 'hf', 0.7)
    # shoes at the threshold
    for i in range(5):
        prop(blob(430 + i * 34, 478, 13, 8, rng, wob=0.2, n=7), ['hair', 'water', 'cinnabar', 'hair', 'slate'][i], 'hf', 0.9)


    # ================= furniture, room by room =================
    # --- buồng (bedroom): wardrobe, dressing table with mirror, chest
    prop(swatch(250, 56, 88, 40, rng, 3, 7), 'woodDeep', 'hw', depth=6)
    prop(ribbon([(294, 52), (294, 94)], 2.6, rng, a=0.05, b=0.95, flat=True), 'hair', 'hf', 0.7)
    for hx in (284, 304):
        prop(blob(hx, 74, 2.6, 2.6, rng, wob=0.1, n=6), 'gold', 'hf')
    grain(254, 54, 80, 38, n=3)
    prop(swatch(70, 250, 46, 80, rng, 2.6, 6), 'wood', 'hw', depth=5)
    grain(72, 252, 42, 80, vert=True, n=3)
    prop(blob(84, 272, 11, 16, rng, wob=0.08, n=9), 'slate', 'hm', 0.85)
    prop(blob(138, 292, 14, 13, rng, wob=0.14, n=8), 'lacquer', 'hf')
    prop(swatch(268, 338, 66, 38, rng, 2.6, 6), 'wood', 'hw', depth=6)
    grain(270, 340, 62, 40, n=3)
    prop(blob(301, 360, 3.4, 3.4, rng, wob=0.1, n=6), 'gold', 'hf')

    # --- phòng khách (front room): sofa, glass cabinet, vase of blossom, standing fan
    prop(swatch(644, 150, 48, 120, rng, 3, 7), 'wood', 'hw', depth=6)
    prop(swatch(660, 156, 28, 112, rng, 2.4, 6), 'lacquer', 'hm', 0.9)
    for yy in (180, 212, 244):
        prop(blob(670, yy, 9, 11, rng, wob=0.1, n=8), 'brocade', 'hf', 0.75)
    grain(646, 152, 10, 120, vert=True, n=2)
    prop(swatch(366, 262, 34, 108, rng, 2.6, 6), 'woodDeep', 'hw', depth=5)
    prop(ribbon([(375, 268), (375, 368)], 2, rng, a=0.04, b=0.96, flat=True), 'slate', 'hf', 0.5)
    for ty in (286, 320, 354):
        prop(blob(388, ty, 4.2, 4.2, rng, wob=0.12, n=6), 'gold', 'hf')
    prop(blob(388, 90, 12, 12, rng, wob=0.1, n=8), 'cinnabar', 'hm')
    for k in range(7):
        a2 = k * 0.9 + 0.3
        ex, ey = 388 + 30 * math.cos(a2), 90 + 30 * math.sin(a2)
        prop(ribbon([(388, 90), ((388 + ex) / 2 + 3, (90 + ey) / 2), (ex, ey)], 3.2, rng, a=0.05, b=0.95, wob=0.2), 'woodDeep', 'hm')
        for t in (0.55, 1.0):
            prop(blob(388 + (ex - 388) * t, 90 + (ey - 90) * t, 6.4, 6, rng, wob=0.25, n=6), bl, 'hf', 0.96)
    prop(blob(438, 352, 17, 17, rng, wob=0.05, n=10), 'slate', 'hm', 0.55)
    for k in range(4):
        a2 = k * 1.5708 + 0.4
        prop(ribbon([(438, 352), (438 + 14 * math.cos(a2), 352 + 14 * math.sin(a2))], 9, rng, a=0.05, b=0.9, wob=0.15), 'paper', 'hf', 0.7)

    # --- bếp (kitchen): counter + sink, shelf of bowls, water jar, firewood, bamboo trays
    prop(swatch(928, 56, 42, 226, rng, 3, 7), 'wood', 'hw', depth=6)
    grain(930, 54, 38, 228, vert=True, n=4)
    prop(swatch(934, 80, 30, 54, rng, 2.4, 6), 'slate', 'hm', 0.9)
    prop(blob(949, 76, 3.4, 3.4, rng, wob=0.1, n=6), 'gold', 'hf')
    prop(blob(949, 176, 13, 12, rng, wob=0.08, n=9), 'paper', 'hm')
    prop(blob(949, 176, 6, 5, rng, wob=0.15, n=7), 'terracotta', 'hf', 0.8)
    prop(swatch(934, 212, 28, 42, rng, 2, 5), 'ochreSilk', 'hm')
    prop(ribbon([(948, 218), (948, 250)], 2, rng, a=0.05, b=0.9, flat=True), 'hair', 'hf', 0.6)
    prop(swatch(886, 56, 34, 56, rng, 2.4, 6), 'woodDeep', 'hw', depth=5)
    for by in (66, 84, 102):
        prop(blob(903, by, 11, 7.5, rng, wob=0.1, n=8), 'paper', 'hf')
        prop(blob(903, by, 6, 4, rng, wob=0.15, n=7), 'ochreSilk', 'hf', 0.7)
    prop(blob(738, 356, 26, 24, rng, wob=0.05, n=10), 'cinnabar', 'hm', depth=7)
    prop(blob(738, 358, 17, 17, rng, wob=0.08, n=9), 'woodDeep', 'hf', 0.85)
    for i in range(5):
        prop(ribbon([(712, 152 + i * 9), (752, 152 + i * 9 + rng.uniform(-2, 2))], 8, rng, a=0.05, b=0.95, wob=0.1), 'woodDeep', 'hf')
        prop(blob(713, 152 + i * 9, 4, 4, rng, wob=0.12, n=6), 'wood', 'hf')
    for tx, ty in ((776, 322), (836, 340)):
        prop(blob(tx, ty, 27, 24, rng, wob=0.05, n=10), 'ochreSilk', 'hm', depth=6)
        prop(blob(tx, ty, 21, 20, rng, wob=0.08, n=10), 'cream', 'hf', 0.55)
        for k in range(7):
            a2 = k * 0.9
            prop(blob(tx + 11 * math.cos(a2), ty + 10 * math.sin(a2), 4.6, 4, rng, wob=0.2, n=6), 'lantern', 'hf', 0.85)

    # --- hiên (veranda): hammock, bench, kumquat trees, lantern string
    prop(ribbon([(82, 448), (146, 470), (212, 448)], 22, rng, a=0.04, b=0.96, wob=0.12), 'cream', 'hm', 0.9)
    prop(ribbon([(84, 447), (146, 462), (210, 447)], 3, rng, a=0.04, b=0.96, wob=0.1), 'hair', 'hf', 0.45)
    for hx in (80, 214):
        prop(blob(hx, 446, 4.5, 4.5, rng, wob=0.1, n=6), 'hair', 'hf')
    prop(swatch(776, 444, 126, 30, rng, 2.6, 6), 'wood', 'hw', depth=6)
    grain(778, 446, 122, 30, n=3)
    for cx, cy in ((626, 442), (952, 452), (402, 446)):
        prop(blob(cx, cy, 15, 12, rng, wob=0.06, n=9), 'cinnabar', 'hm', depth=6)
        prop(blob(cx, cy - 2, 25, 22, rng, wob=0.12, n=11), 'leaf', 'hw')
        prop(blob(cx, cy - 2, 12, 10, rng, wob=0.2, n=8), 'leafDeep', 'hf', 0.7)
        for k in range(13):
            a2 = rng.uniform(0, 6.283); rr = rng.uniform(0.3, 1) ** 0.5
            prop(blob(cx + 21 * rr * math.cos(a2), cy - 2 + 18 * rr * math.sin(a2), 4.4, 4.2, rng, wob=0.2, n=6), 'lantern', 'hf', 0.95)
    for x in range(88, 980, 64):
        if any(a <= x <= b for a, b in ((150, 260), (470, 590), (810, 920))):
            continue
        prop(blob(x, 416, 6.5, 8.5, rng, wob=0.12, n=7), 'lantern', 'hf')
        prop(ribbon([(x, 424), (x, 432)], 2, rng, a=0.05, b=0.95, flat=True), 'gold', 'hf', 0.9)

    # --- sân (courtyard): stepping stones, water tank, motorbike, marigold pots, firecracker paper
    for i in range(8):
        prop(blob(520 + rng.uniform(-7, 7), 514 + i * 25, 16, 10, rng, wob=0.18, n=8), 'paper', 'hf', 0.33)
    prop(blob(96, 686, 34, 28, rng, wob=0.05, n=10), 'water', 'hw', depth=10)
    prop(blob(96, 690, 26, 22, rng, wob=0.06, n=10), 'slate', 'hm', 0.7)
    prop(blob(96, 690, 8, 7, rng, wob=0.15, n=7), 'paper', 'hf', 0.5)
    mx, my = 930, 645
    prop(blob(mx, my - 42, 9, 16, rng, wob=0.08, n=8), 'hair', 'hm')
    prop(blob(mx, my + 42, 9, 16, rng, wob=0.08, n=8), 'hair', 'hm')
    prop(ribbon([(mx, my - 38), (mx, my), (mx, my + 38)], 18, rng, a=0.04, b=0.96, wob=0.1), 'slate', 'hm')
    prop(ribbon([(mx, my - 2), (mx, my + 26)], 14, rng, a=0.04, b=0.96, wob=0.08), 'lacquer', 'hm')
    prop(ribbon([(mx - 22, my - 30), (mx + 22, my - 30)], 4, rng, a=0.04, b=0.96, flat=True), 'hair', 'hf')
    prop(blob(mx, my - 46, 5, 4, rng, wob=0.1, n=6), 'gold', 'hf')
    for x in range(250, 800, 46):
        prop(blob(x, 716, 8, 7, rng, wob=0.1, n=7), 'cinnabar', 'hm')
        for k in range(4):
            a2 = k * 1.6 + rng.uniform(0, 1)
            prop(blob(x + 9 * math.cos(a2), 710 + 6 * math.sin(a2), 6, 5.4, rng, wob=0.25, n=6), 'ochre', 'hf', 0.95)
    for _ in range(46):
        px, py = rng.uniform(300, 760), rng.uniform(520, 700)
        prop(ribbon([(px, py), (px + rng.uniform(-8, 8), py + rng.uniform(-4, 4))], 2.4, rng, a=0.1, b=0.9, flat=True), 'lantern', 'hf', 0.8)


    # ---- small things that make the rooms lived in
    # bedroom: a stack of books with an alarm clock on the chest, family photographs on the wall
    for i, (bw, key) in enumerate(((30, 'jade'), (27, 'lacquer'), (29, 'ochre'), (24, 'slate'))):
        prop(rect(276 + (i % 2) * 2, 360 - i * 5.6, bw, 5.6), key, 'hf')
    prop(blob(292, 336, 6.4, 6, rng, wob=0.04, n=10), 'terracotta', 'hf')
    prop(blob(292, 336, 4.3, 4, rng, wob=0.04, n=10), 'cream', 'hf')
    s.append('<path d="M292 336 V333 M292 336 L294.2 337" stroke="%s" stroke-width=".8" fill="none"/>' % INK)
    for fx, fw in ((108, 16), (130, 20), (156, 14)):
        prop(rect(fx, 58, fw, 20), 'woodDeep', 'hf')
        prop(rect(fx + 2.2, 60.2, fw - 4.4, 15.6), 'cream', 'hf', ln=False)
        prop(blob(fx + fw / 2, 66, 2.4, 2.8, rng, wob=0.05, n=7), 'hair', 'hf', ln=False)
        prop(rect(fx + fw / 2 - 4, 70, 8, 5), 'hair', 'hf', ln=False)
    # front room: the calendar from the bank, a wall clock
    prop(rect(646, 56, 22, 30), 'lacquer', 'hf')
    prop(rect(649, 66, 16, 17), 'cream', 'hf', ln=False)
    for gy in (70, 74, 78):
        s.append('<path d="M651 %d H663" stroke="%s" stroke-width=".7" opacity=".7"/>' % (gy, INK))
    prop(blob(380, 60, 9, 9, rng, wob=0.03, n=12), 'woodDeep', 'hf')
    prop(blob(380, 60, 6.6, 6.6, rng, wob=0.03, n=12), 'cream', 'hf', ln=False)
    s.append('<path d="M380 60 V54.6 M380 60 L384.4 62" stroke="%s" stroke-width=".9" fill="none"/>' % INK)
    # altar: the portrait behind the fruit
    prop(rect(ax - 11, ay - 38, 22, 26), 'hair', 'hf')
    prop(rect(ax - 8.6, ay - 35.6, 17.2, 21.2), 'paper', 'hf', ln=False)
    prop(blob(ax, ay - 28, 3.6, 4.2, rng, wob=0.05, n=8), 'skin', 'hf', ln=False)
    prop(rect(ax - 6, ay - 23, 12, 8), 'hair', 'hf', ln=False)
    # kitchen: a pair of chopsticks and a bowl of nước chấm on the low table
    prop(blob(906, 188, 8, 6, rng, wob=0.05, n=9), 'cream', 'hf', depth=3)
    prop(blob(906, 187, 4.6, 3, rng, wob=0.05, n=8), 'cinnabar', 'hf', 0.8)
    s.append('<path d="M850 204 L872 200 M850 207 L872 203" stroke="%s" stroke-width="1.3" stroke-linecap="round"/>' % pal['woodDeep'])

    for n in NPCS:
        s.append(person(n['x'], n['y'], n, pal, random.Random(sum(map(ord, n['id'])) * 97), cold))
    s.append('<rect width="%d" height="%d" fill="url(#weave)"/>' % (W, H))
    return ''.join(s) + '</svg>'


player_svg = figure(0, 0, dict(hair='#241F1A', cloth='#6E8AA6', scale=1.6, style='bob', deco='strap', legs='#3E3A36', prop='case',
                                 hands=((-8.6, 12.6), (8.8, 12.4))), 'pl')
layers = {}
for d in ('bac', 'trung', 'nam'):
    layers[d] = dict(warm=build(False, d))
out = dict(layers=layers,
           player='<svg xmlns="http://www.w3.org/2000/svg" viewBox="-40 -46 80 100" width="80" height="100">' + player_svg + '</svg>',
           walk=WALK, block=BLOCK, npcs=[{k: n[k] for k in ('id', 'x', 'y')} for n in NPCS],
           altar=ALTAR, start=PLAYER, rooms=[dict(id=r[0], x=r[1], y=r[2], w=r[3], h=r[4], label=r[7]) for r in ROOMS],
           W=W, H=H)
open(ASSETS_JSON, 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False))
slim = {k: out[k] for k in ('player', 'walk', 'block', 'npcs', 'altar', 'start', 'rooms', 'W', 'H')}
open(out_path('assets.js'), 'w', encoding='utf-8').write('// Generated by tools/house.py - do not edit by hand.\nconst ASSETS = ' + json.dumps(slim, ensure_ascii=False) + ';\n')
print('layers', {d: len(v['warm']) for d, v in layers.items()}, 'player', len(out['player']))
