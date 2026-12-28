"""Upload a theme zip through the Shopify admin Online Store embedded app.

Usage: python upload_theme.py /path/to/Theme.zip
"""
import sys, time
sys.path.insert(0, '/home/scatiux/Projs/Wristify/tools')
import cdp, ui

ZIP = sys.argv[1]

page = cdp.tab('admin.shopify.com')
if '/themes' not in cdp.js(page, 'location.href'):
    cdp.goto(page, 'https://admin.shopify.com/store/zpgfzi-sd/themes', wait=6)

# wait for the online-store iframe
for _ in range(20):
    c = [x for x in cdp.targets() if x['type'] == 'iframe' and 'online-store-web' in x['url'] and '/themes' in x['url']]
    if c:
        break
    time.sleep(2)
f = cdp.Tab(c[0]['webSocketDebuggerUrl'], c[0]['id'])
time.sleep(1.5)

# open Import menu with a JS click (real-mouse hits an inner div that doesn't toggle it)
found = any('Upload zip file' in b['txt'] for b in ui.buttons(f))
for attempt in range(4 if not found else 1):
    if found:
        break
    ui.js_click_text(f, 'Import themes', exact=True, pause=1.3)
    for _ in range(8):
        time.sleep(0.8)
        if any('Upload zip file' in b['txt'] for b in ui.buttons(f)):
            found = True
            break
    if found:
        break
    print('menu not open, retry', attempt)
if not found:
    raise SystemExit('Upload zip menu item not visible: ' + str([b['txt'] for b in ui.buttons(f)][:25]))
ui.js_click_text(f, 'Upload zip file', pause=2.5)

# modal iframe
for _ in range(15):
    m = [x for x in cdp.targets() if x['type'] == 'iframe' and 'embedded-modal-host' in x['url']]
    if m:
        break
    time.sleep(1)
mt = cdp.Tab(m[0]['webSocketDebuggerUrl'], m[0]['id'])
time.sleep(1.0)
r = mt.send('Runtime.evaluate', expression="document.querySelector('input[type=file]')")
obj = r.get('result', {}).get('objectId')
if not obj:
    raise SystemExit('no file input in modal: ' + cdp.text(mt)[:200])
mt.send('DOM.setFileInputFiles', files=[ZIP], objectId=obj)
time.sleep(1.5)
print('modal:', cdp.text(mt)[:160].replace('\n', ' / '))

# click Upload file
ui.frame_click_button(page, mt, 'Upload file', pause=2.0)
print('upload clicked, waiting...')
for i in range(40):
    time.sleep(3)
    txt = cdp.text(f)
    if 'Just now' in txt or 'Draft themes' in txt:
        # give it a moment to settle
        time.sleep(3)
        break
    if i % 5 == 0:
        print('  ...', i * 3, 's')
print('--- themes list ---')
print(cdp.text(f)[:900])
