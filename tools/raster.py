import json, os
from playwright.sync_api import sync_playwright
from PIL import Image
from paths import BUILD, IMG, ASSETS_JSON
import shutil
_c = next((p for p in ('/usr/bin/google-chrome','/usr/bin/chromium','/usr/bin/chromium-browser') if shutil.which(p)), None)
LAUNCH = dict(args=['--no-sandbox'], **({'executable_path': _c} if _c else {}))
a=json.load(open(ASSETS_JSON,encoding='utf-8'))

with sync_playwright() as pw:
    b=pw.chromium.launch(**LAUNCH)
    for d,v in a['layers'].items():
        for k in ('warm',):
            f=os.path.join(BUILD,'r_%s_%s.html'%(d,k))
            open(f,'w',encoding='utf-8').write('<!doctype html><meta charset="utf-8"><body style="margin:0">'
                '<div style="width:1040px;height:760px">'+v[k]+'</div></body>')
            pg=b.new_page(viewport={'width':1040,'height':760},device_scale_factor=2)
            pg.goto('file://'+os.path.abspath(f)); pg.wait_for_timeout(1700)
            out=os.path.join(IMG,'%s_%s.png'%(d,k))
            pg.screenshot(path=out); pg.close()
            im=Image.open(out).convert('RGB').quantize(colors=192,method=Image.MEDIANCUT,dither=Image.FLOYDSTEINBERG)
            im.save(out,optimize=True)
    b.close()
tot=0
for f in sorted(os.listdir(IMG)):
    sz=os.path.getsize(os.path.join(IMG,f)); tot+=sz; print(f, sz//1024,'KB')
print('total', tot//1024, 'KB')
