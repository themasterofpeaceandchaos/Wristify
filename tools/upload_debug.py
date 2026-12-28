import sys, time, json
sys.path.insert(0, '/home/scatiux/Projs/Wristify/tools')
import cdp, ui

ZIP = '/home/scatiux/Projs/Wristify/theme/Wristify.zip'
page = cdp.tab('admin.shopify.com')
c = [x for x in cdp.targets() if x['type'] == 'iframe' and 'online-store-web' in x['url'] and '/themes' in x['url']]
f = cdp.Tab(c[0]['webSocketDebuggerUrl'], c[0]['id'])

# open menu
ui.js_click_text(f, 'Import themes', exact=True, pause=1.6)
for _ in range(10):
    if any('Upload zip file' in b['txt'] for b in ui.buttons(f)):
        break
    time.sleep(1)
ui.js_click_text(f, 'Upload zip file', pause=2.5)

mt = [x for x in cdp.targets() if x['type'] == 'iframe' and 'embedded-modal-host' in x['url']][0]
m = cdp.Tab(mt['webSocketDebuggerUrl'], mt['id'])
for _ in range(10):
    if 'Upload theme' in cdp.text(m):
        break
    time.sleep(1)
m.send('Runtime.enable'); m.send('Log.enable'); m.send('Network.enable')
print('modal:', cdp.text(m)[:80].replace('\n', ' / '))
r = m.send('Runtime.evaluate', expression="document.querySelector('input[type=file]')")
oid = r['result']['objectId']
m.send('DOM.setFileInputFiles', files=[ZIP], objectId=oid)
time.sleep(2)
print('attached:', 'Wristify.zip' in cdp.text(m))
# click the real Upload file button via DOM
res = cdp.js(m, "(() => { const bs=[...document.querySelectorAll('button')].filter(x=>(x.innerText||'').trim()==='Upload file'); if(!bs.length) return 'none'; bs[bs.length-1].click(); return 'clicked'; })()")
print('click:', res)
t0 = time.time()
seen = 0
for i in range(60):
    time.sleep(3)
    t = cdp.text(f)
    if 'Just now' in t or 'Installing' in t:
        print('draft visible at', int(time.time() - t0), 's')
        break
    if i % 5 == 4:
        print('  ...', int(time.time() - t0), 's | modal:', cdp.text(m)[:60].replace('\n', ' / '))
# print any error logs collected on the modal
errs = []
for e in m.events[seen:]:
    if e.get('method') == 'Log.entryAdded':
        en = e['params']['entry']
        if en.get('level') in ('error', 'warning'):
            errs.append(en.get('text', '')[:160])
    if e.get('method') == 'Network.responseReceived':
        u = e['params']['response']['url']
        if 'upload' in u.lower() or 'theme' in u.lower():
            errs.append(f"NET {e['params']['response']['status']} {u[:110]}")
print('events:', len(m.events))
for x in errs[-12:]:
    print('  *', x)
print('themes:', cdp.text(f)[:300].replace('\n', ' / '))
