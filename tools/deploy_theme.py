import sys, time, json
sys.path.insert(0, '/home/scatiux/Projs/Wristify/tools')
import cdp, ui

ZIP = '/home/scatiux/Projs/Wristify/theme/Wristify.zip'
THEMES_URL = 'https://admin.shopify.com/store/zpgfzi-sd/themes'
page = cdp.tab('admin.shopify.com')


def themes_frame():
    for _ in range(20):
        c = [x for x in cdp.targets() if x['type'] == 'iframe' and 'online-store-web' in x['url'] and '/themes' in x['url']]
        if c:
            return cdp.Tab(c[0]['webSocketDebuggerUrl'], c[0]['id'])
        time.sleep(2)
    raise SystemExit('no themes iframe')


def modal_frame(wait=10):
    for _ in range(wait * 2):
        m = [x for x in cdp.targets() if x['type'] == 'iframe' and 'embedded-modal-host' in x['url']]
        if m:
            return cdp.Tab(m[0]['webSocketDebuggerUrl'], m[0]['id'])
        time.sleep(0.5)
    return None


def close_any_modal():
    m = modal_frame(4)
    if not m:
        return
    if 'Upload theme' in cdp.text(m):
        print('  modal open, closing')
        ui.frame_click_button(page, m, 'Cancel', pause=2.0)
        if 'Upload theme' in cdp.text(m):
            ui.frame_click_button(page, m, 'Close', pause=1.5)
        if 'Upload theme' in cdp.text(m):
            page.send('Input.dispatchKeyEvent', type='keyDown', key='Escape', code='Escape', windowsVirtualKeyCode=27)
            page.send('Input.dispatchKeyEvent', type='keyUp', key='Escape', code='Escape', windowsVirtualKeyCode=27)
            time.sleep(1.5)


f = themes_frame()
time.sleep(2)
close_any_modal()

# 1. Import menu
ui.js_click_text(f, 'Import themes', exact=True, pause=1.6)
ok = False
for _ in range(10):
    time.sleep(1)
    if any('Upload zip file' in b['txt'] for b in ui.buttons(f)):
        ok = True
        break
print('menu open:', ok)
if not ok:
    raise SystemExit('menu did not open')

ui.js_click_text(f, 'Upload zip file', pause=2.5)
m = modal_frame(15)
time.sleep(1.5)
print('modal:', cdp.text(m)[:90].replace('\n', ' / '))
r = m.send('Runtime.evaluate', expression="document.querySelector('input[type=file]')")
oid = r['result']['objectId']
m.send('DOM.setFileInputFiles', files=[ZIP], objectId=oid)
time.sleep(2.0)
print('file set:', 'Wristify.zip' in cdp.text(m))
print('click upload:', ui.frame_click_button(page, m, 'Upload file', pause=3.0))

# wait for the draft to show and finish installing
for i in range(40):
    time.sleep(5)
    t = cdp.text(f)
    has = 'Just now' in t or 'Installing' in t or 'Added: 1 minute' in t or 'Added: 2 minute' in t
    if has:
        print('draft appears at', i * 5, 's:', 'Installing' in t)
        break
for i in range(30):
    t = cdp.text(f)
    if 'Installing' not in t:
        break
    time.sleep(6)
    if i % 3 == 2:
        print('  still installing, reloading page', (i + 1) * 6, 's')
        cdp.goto(page, THEMES_URL, wait=6)
        f = themes_frame()
        time.sleep(3)
print('registry:', cdp.text(f)[:330].replace('\n', ' / '))
print('verify prompt:', 'Verify your account' in cdp.text(page))
