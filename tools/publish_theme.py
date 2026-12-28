import sys, time, json
sys.path.insert(0, '/home/scatiux/Projs/Wristify/tools')
import cdp, ui

page = cdp.tab('admin.shopify.com')
THEMES = 'https://admin.shopify.com/store/zpgfzi-sd/themes'


def tf():
    for _ in range(20):
        c = [x for x in cdp.targets() if x['type'] == 'iframe' and 'online-store-web' in x['url'] and '/themes' in x['url']]
        if c:
            return cdp.Tab(c[0]['webSocketDebuggerUrl'], c[0]['id'])
        time.sleep(2)
    raise SystemExit('no themes iframe')


f = tf()
time.sleep(3)
for i in range(30):
    t = cdp.text(f)
    if 'Installing' not in t:
        break
    time.sleep(6)
    if i % 3 == 2:
        print('  still installing, reload', (i + 1) * 6, 's')
        cdp.goto(page, THEMES, wait=6)
        f = tf()
        time.sleep(3)
t = cdp.text(f)
print('registry before publish:', t[:340].replace('\n', ' / '))
if 'Installing' in t:
    raise SystemExit('still installing')

# publish the newest draft (first Publish: wristify in DOM order)
print('publish click:', ui.js_click_text(f, 'Publish: wristify', exact=True, idx=0, pause=3.0))
mt = [x for x in cdp.targets() if x['type'] == 'iframe' and 'embedded-modal-host' in x['url']][0]
m = cdp.Tab(mt['webSocketDebuggerUrl'], mt['id'])
txt = ''
for _ in range(8):
    txt = cdp.text(m)
    if 'Publish' in txt:
        break
    time.sleep(2)
print('modal:', txt[:140].replace('\n', ' / '))
if 'Publish wristify' in txt:
    print('confirm:', cdp.js(m, "(() => { const bs=[...document.querySelectorAll('button')].filter(b=>(b.innerText||'').trim()==='Publish'); if(!bs.length) return 'none'; bs[bs.length-1].click(); return 'clicked'; })()"))
time.sleep(6)
print('registry after publish:', cdp.text(f)[:300].replace('\n', ' / '))
