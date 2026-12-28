import sys, time, json
sys.path.insert(0, '/home/scatiux/Projs/Wristify/tools')
import cdp
from PIL import Image

PREVIEW = 'https://zpgfzi-sd.myshopify.com/?_ab=0&_fd=0&_sc=1&key=e186d20a6fbf5cdd192d7c7a4e7eccb763616e6c29c86519122a4d441720fb93&preview_theme_id=192250904819'
HIDE = "(() => { let s=document.getElementById('wf-hide-preview'); if(!s){ s=document.createElement('style'); s.id='wf-hide-preview'; s.textContent='#PBarNextFrame,#preview-bar-iframe{display:none!important}'; document.head.appendChild(s);} return 1; })()"

can = [x for x in cdp.targets() if x['type'] == 'page' and 'zpgfzi-sd.myshopify.com' in x['url']]
t = cdp.Tab(can[0]['webSocketDebuggerUrl'], can[0]['id'])
t.send('Emulation.setDeviceMetricsOverride', width=390, height=844, deviceScaleFactor=2, mobile=True)
cdp.goto(t, PREVIEW, wait=6)
time.sleep(3)
cdp.js(t, "(() => { localStorage.removeItem('wf_cart_v1'); location.reload(); return 1; })()")
time.sleep(7)
cdp.js(t, HIDE)
print('vw', cdp.js(t, 'innerWidth'), 'docH', cdp.js(t, 'document.documentElement.scrollHeight'), 'overflow', cdp.js(t, "document.documentElement.scrollWidth + '/' + innerWidth"))
print('title font size:', cdp.js(t, "getComputedStyle(document.querySelector('.wf-title')).fontSize"), '| grid cols:', cdp.js(t, "getComputedStyle(document.querySelector('.wf-grid')).gridTemplateColumns"))

# full page with sticky bar hidden
cdp.js(t, "(() => { const s=document.createElement('style'); s.id='wf-hide-bar'; s.textContent='.wf-bar{display:none!important}'; document.head.appendChild(s); return 1 })()")
time.sleep(0.5)
print(cdp.shot(t, '/home/scatiux/Projs/Wristify/logs/mobile_home_full.png', full=True))
im = Image.open('/home/scatiux/Projs/Wristify/logs/mobile_home_full.png'); print('shot', im.size)
im.resize((int(im.width*0.5), int(im.height*0.5))).save('/home/scatiux/Projs/Wristify/logs/mobile_full_small.jpg', quality=86)
