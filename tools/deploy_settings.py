import sys, time, json
sys.path.insert(0, '/home/scatiux/Projs/Wristify/tools')
import cdp, ui

ZIP = '/home/scatiux/Projs/Wristify/theme/Wristify.zip'
LIST_URL = 'https://admin.shopify.com/store/zpgfzi-sd/themes'
page = cdp.tab('admin.shopify.com')


def list_frame(wait=25):
    for _ in range(wait * 2):
        c = [x for x in cdp.targets() if x['type'] == 'iframe' and 'online-store-web' in x['url']
             and '/themes' in x['url'] and 'editor' not in x['url']]
        if c:
            return cdp.Tab(c[0]['webSocketDebuggerUrl'], c[0]['id'])
        time.sleep(1)
    raise SystemExit('no themes list iframe')


def modal_frame(wait=20):
    for _ in range(wait * 2):
        m = [x for x in cdp.targets() if x['type'] == 'iframe' and 'embedded-modal-host' in x['url']]
        if m:
            return cdp.Tab(m[0]['webSocketDebuggerUrl'], m[0]['id'])
        time.sleep(0.5)
    return None


# 1. go to the themes list
cdp.goto(page, LIST_URL, wait=7)
f = list_frame()
time.sleep(3)
t = cdp.text(f)
print('list page:', t[:200].replace('\n', ' / '))

# 2. upload
ok = any('Upload zip file' in b['txt'] for b in ui.buttons(f))
for attempt in range(6 if not ok else 1):
    if ok:
        break
    try:
        ui.js_click_text(f, 'Import themes', exact=True, pause=1.2)
    except Exception as e:
        print('  click retry', attempt, e)
    for _ in range(8):
        time.sleep(0.8)
        if any('Upload zip file' in b['txt'] for b in ui.buttons(f)):
            ok = True
            break
print('menu open:', ok)
if not ok:
    raise SystemExit('menu did not open')
ui.js_click_text(f, 'Upload zip file', pause=2.5)
m = modal_frame()
time.sleep(1.5)
print('modal:', cdp.text(m)[:70].replace('\n', ' / '))
r = m.send('Runtime.evaluate', expression="document.querySelector('input[type=file]')")
m.send('DOM.setFileInputFiles', files=[ZIP], objectId=r['result']['objectId'])
time.sleep(2.0)
print('file set:', 'Wristify.zip' in cdp.text(m))
print('click upload:', ui.frame_click_button(page, m, 'Upload file', pause=3.0))

# 3. wait for draft + install
appeared = False
for i in range(50):
    time.sleep(4)
    t = cdp.text(f)
    if 'Just now' in t or 'Installing' in t:
        appeared = True
        print('draft appears at', i * 4, 's')
        break
if not appeared:
    raise SystemExit('draft never appeared. page: ' + cdp.text(f)[:300])
for i in range(30):
    if 'Installing' not in cdp.text(f):
        break
    time.sleep(5)
    if i % 3 == 2:
        print('  still installing, reload', (i + 1) * 5, 's')
        cdp.goto(page, LIST_URL, wait=7)
        f = list_frame()
        time.sleep(3)
t = cdp.text(f)
print('registry:', t[:340].replace('\n', ' / '))

# 4. publish newest draft
print('publish click:', ui.js_click_text(f, 'Publish: wristify', exact=True, idx=0, pause=3.0))
m = modal_frame(10)
txt = ''
for _ in range(8):
    txt = cdp.text(m) if m else ''
    if 'Publish' in txt:
        break
    time.sleep(2)
print('modal:', txt[:140].replace('\n', ' / '))
if 'Publish wristify' in txt:
    print('confirm:', cdp.js(m, "(() => { const bs=[...document.querySelectorAll('button')].filter(b=>(b.innerText||'').trim()==='Publish'); if(!bs.length) return 'none'; bs[bs.length-1].click(); return 'clicked'; })()"))
time.sleep(6)
print('after publish:', cdp.text(f)[:220].replace('\n', ' / '))
