"""Close-up vignettes: the same person, seen from your side of the table, neck down.
Faces stay out of frame. What you get instead is hands, an object, and something moving."""
import math, random, json
from paths import ROOT, BUILD, IMG, ASSETS_JSON, out as out_path
from brush import *

SK='#E8CDAE'; WOOD='#B5906A'; WD='#8A6A4A'
def P(d, fill, flt=None, op=None, cls=None, extra=''):
    s = '<path d="%s" fill="%s"%s%s%s/>' % (d, fill, ' filter="url(#%s)"' % flt if flt else '', ' opacity="%s"' % op if op else '', extra)
    return '<g class="%s">%s</g>' % (cls, s) if cls else s
def G(inner, cls, style=''):
    return '<g class="%s"%s>%s</g>' % (cls, ' style="%s"' % style if style else '', inner)

def darker(h, k=0.78):
    r, g, b = int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)
    return '#%02X%02X%02X' % (int(r * k), int(g * k), int(b * k))

def fig(rng, cloth, hands=((186, 132), (294, 132)), skip=()):
    s = P(bez([(118, -8), (96, 34), (108, 92), (168, 122), (240, 128), (312, 122), (372, 92), (384, 34), (362, -8)], True), cloth, 'vm')
    s += P(blob(240, -2, 26, 18, rng, wob=0.06, n=9), SK, 'vm')                        # neck, cut by the frame
    s += P(ribbon([(208, 5), (240, 26), (272, 5)], 5, rng, a=0.05, b=0.95, wob=0.15), darker(cloth, .6), 'vf', 0.55)
    arms = ''
    for side, (hx, hy) in zip((-1, 1), hands):
        if side in skip: continue
        sx = 240 + side * 118
        arms += P(ribbon([(sx, 30), (sx + side * 6, 90), (hx, hy - 8)], 34, rng, a=0.05, b=0.95, wob=0.1), darker(cloth, .86), 'vm')
        arms += P(ribbon([(sx, 34), (hx, hy - 12)], 2.4, rng, a=0.05, b=0.8), darker(cloth, .55), 'vf', 0.4)
    return s, arms

def hands(rng, hs):
    return ''.join(P(blob(x, y, 15, 12, rng, wob=0.1, n=9), SK, 'vm') for x, y in hs)

def svg(inner, bg):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 170" preserveAspectRatio="xMidYMid slice" role="img" aria-hidden="true">'
            '<defs><filter id="vm" filterUnits="userSpaceOnUse" x="-40" y="-40" width="560" height="250"><feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="3" seed="9" result="t"/>'
            '<feDisplacementMap in="SourceGraphic" in2="t" scale="4" xChannelSelector="R" yChannelSelector="G"/></filter>'
            '<filter id="vf" filterUnits="userSpaceOnUse" x="-40" y="-40" width="560" height="250"><feTurbulence type="fractalNoise" baseFrequency="0.08" numOctaves="2" seed="13" result="t"/>'
            '<feDisplacementMap in="SourceGraphic" in2="t" scale="2" xChannelSelector="R" yChannelSelector="G"/></filter>'
            '<pattern id="wv" width="3" height="3" patternUnits="userSpaceOnUse">'
            '<rect width="3" height="1" fill="#A08E6E" opacity="0.1"/>'
            '<rect width="1" height="3" fill="#A08E6E" opacity="0.07"/></pattern></defs>'
            '<rect width="480" height="170" fill="#EDE4CF"/>'
            '<g style="mix-blend-mode:multiply" opacity="0.88">'
            '<rect width="480" height="170" fill="%s" opacity="0.5"/>' % bg + inner +
            '</g><rect width="480" height="170" fill="url(#wv)"/></svg>')

def table(rng, key):
    return P(swatch(-10, 138, 500, 44, rng, 3, 8), key, 'vm')

out = {}
# ---- Mẹ: stirring
r = random.Random(1); t, a = fig(r, '#C4665A')
o = t + a + table(r, WD)
o += P(swatch(188, 84, 104, 58, r, 2.4, 7), '#9BAABC', 'vm') + P(blob(240, 86, 52, 10, r, wob=0.06, n=9), '#7E93A8', 'vm') + P(blob(240, 86, 44, 6, r, wob=0.1, n=8), '#C08C72', 'vf', 0.9)
for i, x in enumerate((214, 242, 268)):
    o += G(P(ribbon([(x, 80), (x - 5, 60), (x + 4, 38)], 7, r, a=0.05, b=0.95, wob=0.3), '#F6F0E2', 'vf', 0.45), 'steam', 'animation-delay:%.1fs' % (i * 0.9))
o += G(P(ribbon([(302, 136), (274, 106), (250, 88)], 4.4, r, a=0.05, b=0.95, flat=True), '#4A423A', 'vf') + P(blob(300, 134, 15, 12, r, wob=0.1, n=9), SK, 'vm'), 'stir')
o += hands(r, [(186, 132)])
out['me'] = svg(o, '#C08C72')

# ---- Bà: holding out an envelope
r = random.Random(2); t, a = fig(r, '#9BAABC', hands=((186, 134), (292, 118)))
o = t + a + table(r, '#7E93A8')
o += G(P(swatch(268, 70, 44, 66, r, 2, 5), '#C4665A', 'vm') + P(blob(290, 88, 7, 7, r, wob=0.12, n=7), '#C9A55E', 'vf') +
       P(ribbon([(272, 102), (308, 102)], 2, r, a=0.05, b=0.95, flat=True), '#C9A55E', 'vf', 0.8) + P(blob(292, 126, 21, 17, r, wob=0.1, n=9), SK, 'vm'), 'offer')
o += hands(r, [(186, 134)])
out['ba'] = svg(o, '#92A084')

# ---- Ông: pouring tea
r = random.Random(3); t, a = fig(r, '#7E93A8', hands=((160, 134), (330, 112)))
o = t + a + table(r, WD)
o += P(blob(214, 128, 20, 10, r, wob=0.06, n=9), '#F0E8D4', 'vm') + P(blob(214, 126, 14, 5, r, wob=0.1, n=8), '#C9A86E', 'vf', 0.85)
o += G(P(blob(300, 94, 32, 26, r, wob=0.06, n=10), '#B05B3E', 'vm') + P(blob(300, 72, 12, 6, r, wob=0.1, n=8), '#8A6A4A', 'vm') +
       P(ribbon([(272, 100), (254, 96), (246, 104)], 7, r, a=0.05, b=0.9, wob=0.1, w1=3), '#B05B3E', 'vm') + P(blob(330, 108, 14, 11, r, wob=0.1, n=9), SK, 'vm'), 'tilt')
o += '<path class="pour" d="M246 106 Q232 112 216 122" fill="none" stroke="#E0B45F" stroke-width="3.2" stroke-linecap="round" stroke-dasharray="6 5"/>'
for i, x in enumerate((206, 218)):
    o += G(P(ribbon([(x, 120), (x - 3, 104), (x + 3, 90)], 6, r, a=0.05, b=0.95, wob=0.3), '#F6F0E2', 'vf', 0.4), 'steam', 'animation-delay:%.1fs' % (i * 1.1))
o += hands(r, [(160, 134)])
out['ong'] = svg(o, '#C9A86E')

# ---- Dì: wrapping bánh
r = random.Random(4); t, a = fig(r, '#C9A86E', hands=((206, 126), (286, 126)))
o = t + a + table(r, WD)
o += P(swatch(160, 96, 160, 48, r, 3, 8), '#9BA77E', 'vm') + P(ribbon([(184, 120), (298, 120)], 34, r, a=0.04, b=0.96, wob=0.08), '#6E7A52', 'vm')
for i, x in enumerate((206, 240, 274)):
    o += G(P(ribbon([(x, 100), (x, 140)], 3, r, a=0.05, b=0.95, flat=True), '#E2CB92', 'vf', 0.95), 'tie', 'animation-delay:%.1fs' % (i * 0.4))
o += G(hands(r, [(206, 126), (286, 126)]), 'press')
out['di'] = svg(o, '#C08C72')

# ---- Cậu: glass raised
r = random.Random(5); t, a = fig(r, '#9BA77E', hands=((186, 134), (340, 62)), skip=(1,))
o = t + a + table(r, WD)
o += P(ribbon([(366, 36), (390, 72), (350, 74)], 32, r, a=0.05, b=0.95, wob=0.1), darker('#9BA77E', .86), 'vm')
o += G(P(swatch(326, 34, 26, 58, r, 2, 5), '#D9B46E', 'vm') + P(blob(339, 34, 15, 7, r, wob=0.12, n=8), '#F6F0E2', 'vm') + P(blob(340, 90, 15, 12, r, wob=0.1, n=9), SK, 'vm'), 'cheers')
o += P(swatch(246, 108, 28, 34, r, 2, 5), '#D9B46E', 'vm', 0.9) + hands(r, [(186, 134)])
out['cau'] = svg(o, '#C9A86E')

# ---- Linh: phone
r = random.Random(6); t, a = fig(r, '#E2CB92', hands=((216, 124), (264, 124)))
o = t + a + table(r, '#C9A86E')
o += P(swatch(216, 64, 48, 76, r, 2, 6), '#4A423A', 'vm') + G(P(swatch(221, 70, 38, 64, r, 2, 4), '#9BAABC', 'vf'), 'glow')
for i, x in enumerate((230, 240, 250)):
    o += G(P(blob(x, 118, 3.2, 3.2, r, wob=0.1, n=6), '#F6F0E2', 'vf'), 'dot', 'animation-delay:%.1fs' % (i * 0.25))
o += P(swatch(228, 82, 24, 6, r, 1, 2), '#F6F0E2', 'vf', 0.6) + P(swatch(228, 94, 18, 6, r, 1, 2), '#F6F0E2', 'vf', 0.45)
o += hands(r, [(216, 124), (264, 124)])
out['linh'] = svg(o, '#F0E8D4')

# ---- Bé: open palm
r = random.Random(7); t, a = fig(r, '#D08A5C', hands=((186, 134), (300, 96)))
o = t + a + table(r, '#F0E8D4')
o += G(P(blob(304, 96, 28, 22, r, wob=0.1, n=9), SK, 'vm') + P(blob(284, 84, 8, 13, r, rot=-40, wob=0.12, n=8), SK, 'vm') +
       P(ribbon([(292, 98), (318, 92)], 2, r, a=0.05, b=0.9), '#C4967A', 'vf', 0.5), 'wiggle')
o += hands(r, [(186, 134)])
out['na'] = svg(o, '#C9A86E')

# ---- Bàn thờ: incense
r = random.Random(8)
o = table(r, '#C4665A') + P(blob(240, 134, 46, 14, r, wob=0.08, n=9), '#B05B3E', 'vm') + P(blob(240, 130, 36, 8, r, wob=0.12, n=9), '#F0E8D4', 'vf', 0.8)
for i, (x, h) in enumerate(((222, 58), (242, 48), (262, 62))):
    o += P(ribbon([(x, 128), (x, h)], 3.4, r, a=0.05, b=0.95, flat=True), WOOD, 'vf')
    o += G(P(blob(x, h - 2, 3.6, 3.6, r, wob=0.12, n=6), '#D08A5C', 'vf'), 'glow', 'animation-delay:%.1fs' % (i * 0.5))
    o += G(P(ribbon([(x, h - 6), (x - 8, h - 30), (x + 6, h - 54)], 6, r, a=0.05, b=0.95, wob=0.35), '#F6F0E2', 'vf', 0.4), 'steam', 'animation-delay:%.1fs' % (i * 0.8))
for cx in (110, 370):
    o += P(swatch(cx - 9, 96, 18, 44, r, 1.6, 4), '#F6F0E2', 'vm') + G(P(blob(cx, 90, 6, 10, r, wob=0.15, n=7), '#D9B46E', 'vf'), 'flicker')
out['altar'] = svg(o, '#A85449')

open(out_path('vig.js'), 'w', encoding='utf-8').write('const VIG = ' + json.dumps(out, ensure_ascii=False) + ';\n')
from playwright.sync_api import sync_playwright
import shutil, os
_c = next((p for p in ('/usr/bin/google-chrome','/usr/bin/chromium','/usr/bin/chromium-browser') if shutil.which(p)), None)
LAUNCH = dict(args=['--no-sandbox'], **({'executable_path': _c} if _c else {}))
with sync_playwright() as pw:
    b = pw.chromium.launch(**LAUNCH)
    pg = b.new_page(viewport={'width': 1500, 'height': 700}, device_scale_factor=1)
    pg.set_content('<body style="margin:0;background:#2B221C;display:grid;grid-template-columns:repeat(4,360px);gap:10px;padding:10px">' +
                   ''.join('<div style="width:360px;height:128px">%s</div>' % v.replace('<svg ', '<svg width="360" height="128" ') for v in out.values()) + '</body>')
    pg.wait_for_timeout(600); pg.screenshot(path=os.path.join(BUILD,'vig.png')); b.close()
print({k: len(v) // 1024 for k, v in out.items()})
