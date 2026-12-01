"""Two small brush-painted blossoms for the region cards: hoa đào (pink, north) and hoa mai (yellow, centre/south)."""
import math, random, json
from paths import ROOT, BUILD, IMG, ASSETS_JSON, out as out_path
from brush import *

def P(d, fill, flt=None, op=None):
    return '<path d="%s" fill="%s"%s%s/>' % (d, fill, ' filter="url(#%s)"' % flt if flt else '', ' opacity="%s"' % op if op else '')

def flower(kind):
    rng = random.Random({'dao': 41, 'mai': 43, 'mai_nam': 47}[kind])
    pet, deep, ctr = {
        'dao':     ('#E79AAE', '#C4607A', '#F3D27A'),   # hoa đào, pink
        'mai':     ('#D9A32A', '#A87516', '#6E3312'),   # hoàng mai Huế, deep gold, restrained
        'mai_nam': ('#F2C734', '#C98F10', '#7A3B16')    # mai vàng, bright, loaded with blossom
    }[kind]
    uid = kind
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 84" width="120" height="84" role="img" aria-label="%s">' %
         ('Peach blossom, hoa đào' if kind == 'dao' else 'Apricot blossom, hoa mai')]
    s.append('<defs><filter id="m%s" x="-10%%" y="-10%%" width="120%%" height="120%%"><feTurbulence type="fractalNoise" baseFrequency="0.05" numOctaves="3" seed="6" result="t"/>'
             '<feDisplacementMap in="SourceGraphic" in2="t" scale="3" xChannelSelector="R" yChannelSelector="G"/></filter>'
             '<filter id="f%s" x="-10%%" y="-10%%" width="120%%" height="120%%"><feTurbulence type="fractalNoise" baseFrequency="0.09" numOctaves="2" seed="11" result="t"/>'
             '<feDisplacementMap in="SourceGraphic" in2="t" scale="1.6" xChannelSelector="R" yChannelSelector="G"/></filter></defs>' % (uid, uid))
    M, F = 'm' + uid, 'f' + uid
    # the branch
    s.append(P(ribbon([(6, 70), (34, 54), (62, 52), (96, 30), (114, 14)], 4.6, rng, a=0.02, b=0.98, wob=0.15, w1=1.4), '#4F2E1B', M))
    s.append(P(ribbon([(44, 53), (52, 36), (60, 24)], 2.6, rng, a=0.05, b=0.95, wob=0.2, w1=1.0), '#4F2E1B', M))
    # leaves (mai carries them; đào blooms before it leafs, so just two buds' worth)
    if kind != 'dao':
        for x, y, a in ((66, 54, -25), (84, 42, -50), (28, 58, 20), (104, 24, -60)):
            s.append(P(leaf(x, y, a, 16, 6, rng)[0], '#86905C', F, 0.95))
    # blossoms: five petals each
    spots = {
        'dao':     ((60, 24, 15, 0.2), (96, 30, 14, 1.0), (38, 52, 13, 0.6), (80, 56, 11, 0.1), (22, 62, 9, 0.9)),
        'mai':     ((58, 22, 14, 0.4), (92, 30, 15, 0.1), (36, 50, 12, 0.8)),
        'mai_nam': ((56, 20, 14, 0.4), (90, 28, 15, 0.1), (34, 48, 13, 0.8), (72, 50, 12, 0.5), (18, 62, 10, 0.2), (104, 46, 10, 0.7))
    }[kind]
    for cx, cy, r, ph in spots:
        for k in range(5):
            a = ph + k * 6.2832 / 5
            px, py = cx + r * 0.58 * math.cos(a), cy + r * 0.58 * math.sin(a)
            rx, ry = (r * 0.52, r * 0.46) if kind == 'dao' else (r * 0.56, r * 0.5)
            s.append(P(blob(px, py, rx, ry, rng, rot=math.degrees(a), wob=0.12, n=9), pet, M))
        for k in range(5):
            a = ph + k * 6.2832 / 5 + 0.6
            s.append(P(ribbon([(cx, cy), (cx + r * 0.55 * math.cos(a), cy + r * 0.55 * math.sin(a))], 1.6, rng, a=0.05, b=0.9), deep, F, 0.55))
        s.append(P(blob(cx, cy, r * 0.2, r * 0.2, rng, wob=0.2, n=7), ctr, F))
        if kind != 'dao':   # red-brown calyx ring behind the yellow, a mai signature
            s.append(P(loop([(cx + r * 0.3 * math.cos(t), cy + r * 0.3 * math.sin(t)) for t in (0, 1.26, 2.51, 3.77, 5.03)], 1.5, rng), '#8C3517', F, 0.7))
    # a bud or two
    buds = {'dao': ((106, 22), (14, 66)), 'mai': ((104, 18), (24, 62), (68, 40)), 'mai_nam': ((110, 24),)}[kind]
    for bx, by in buds:
        s.append(P(blob(bx, by, 4.2, 5.2, rng, wob=0.15, n=8), deep if kind == 'dao' else '#8C3517', M))
    # southern homes hang small red envelopes and tokens on the mai branch
    if kind == 'mai_nam':
        # a plain shape, no displacement: at this size the brush filter eats it
        for hx, top, bot in ((40, 53.5, 66), (59, 52.5, 70)):
            s.append('<path d="M%.1f %.1f L%.1f %.1f" stroke="#9E2C18" stroke-width="1.1" fill="none"/>' % (hx, top, hx, bot))
            s.append('<rect x="%.1f" y="%.1f" width="9" height="12" rx="1.4" fill="#C4301C"/>' % (hx - 4.5, bot))
            s.append('<rect x="%.1f" y="%.1f" width="9" height="2.1" fill="#F0CE63"/>' % (hx - 4.5, bot + 4.6))
            s.append('<circle cx="%.1f" cy="%.1f" r="1.5" fill="#F6E0A0"/>' % (hx, bot + 5.6))
    return ''.join(s) + '</svg>'

out = {k: flower(k) for k in ('dao', 'mai', 'mai_nam')}
open(out_path('flowers.js'), 'w', encoding='utf-8').write('const FLOWER = ' + json.dumps(out, ensure_ascii=False) + ';\n')
from playwright.sync_api import sync_playwright
import shutil, os
_c = next((p for p in ('/usr/bin/google-chrome','/usr/bin/chromium','/usr/bin/chromium-browser') if shutil.which(p)), None)
LAUNCH = dict(args=['--no-sandbox'], **({'executable_path': _c} if _c else {}))
with sync_playwright() as pw:
    b = pw.chromium.launch(**LAUNCH)
    pg = b.new_page(viewport={'width': 820, 'height': 230}, device_scale_factor=2)
    pg.set_content('<body style="margin:0;background:#2B221C;display:flex;gap:16px;padding:24px">' +
                   ''.join(v.replace('width="120" height="84"', 'width="240" height="168"') for v in out.values()) + '</body>')
    pg.wait_for_timeout(500); pg.screenshot(path=os.path.join(BUILD,'flowers.png')); b.close()
print('ok', {k: len(v) for k, v in out.items()})
