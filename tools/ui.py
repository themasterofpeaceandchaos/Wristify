"""Deep-DOM helpers for the Shopify admin (Polaris web components use shadow roots)."""
import json, time
import cdp

WALK = r"""
const WALK = (root, out) => {
  root.querySelectorAll('*').forEach(e => {
    if (e.shadowRoot) WALK(e.shadowRoot, out);
    out.push(e);
  });
};
"""

def _eval(t, expr):
    return cdp.js(t, expr)

def elements_with_text(t, text, exact=False, tags=None):
    """Return visible elements whose own text matches -> list of dicts with center coords."""
    tagnames = json.dumps(tags or ["BUTTON","A","SPAN","DIV","LI","H3","H2","H1","LABEL","P","S-BUTTON","S-LINK","S-TEXT","SUMMARY","S-CHIP","OPTION","H4","STRONG","TD","TH"])
    js = f"""(() => {{
      {WALK}
      const out = []; WALK(document, out);
      const want = {json.dumps(text)};
      const res = [];
      for (const e of out) {{
        if (!{tagnames}.includes(e.tagName)) continue;
        const txt = (e.innerText || e.textContent || '').replace(/\\s+/g, ' ').trim();
        if (!txt) continue;
        const ok = {json.dumps(exact)} ? txt === want : txt.includes(want);
        if (!ok) continue;
        const r = e.getBoundingClientRect();
        if (r.width < 2 || r.height < 2) continue;
        const st = getComputedStyle(e);
        if (st.visibility === 'hidden' || st.display === 'none' || parseFloat(st.opacity) === 0) continue;
        res.push({{x: Math.round(r.x + r.width / 2), y: Math.round(r.y + r.height / 2), w: Math.round(r.width), h: Math.round(r.height), tag: e.tagName, txt: txt.slice(0, 60), area: r.width * r.height}});
      }}
      res.sort((a, b) => a.area - b.area);
      return JSON.stringify(res.slice(0, 12));
    }})()"""
    return json.loads(_eval(t, js))

def click_text(t, text, exact=False, idx=0, pause=1.2):
    """Real mouse click on the smallest visible element with that text."""
    cands = elements_with_text(t, text, exact=exact)
    if not cands:
        raise RuntimeError(f"text not found: {text!r}")
    c = cands[idx]
    # scroll it into view first
    _eval(t, f"""(() => {{
      {WALK}
      const out = []; WALK(document, out);
      for (const e of out) {{
        const txt = (e.innerText || e.textContent || '').replace(/\\s+/g, ' ').trim();
        if ({'txt === ' + json.dumps(text) if exact else 'txt.includes(' + json.dumps(text) + ')'}) {{
          const r = e.getBoundingClientRect();
          if (r.width >= 2 && r.height >= 2) {{ e.scrollIntoView({{block: 'center', inline: 'center'}}); break; }}
        }}
      }}
      return 1;
    }})()""")
    time.sleep(0.5)
    cands = elements_with_text(t, text, exact=exact)
    if not cands:
        raise RuntimeError(f"text vanished: {text!r}")
    c = cands[idx]
    cdp.click(t, c["x"], c["y"])
    time.sleep(pause)
    return c

def click_xy(t, x, y, pause=1.0):
    cdp.click(t, x, y)
    time.sleep(pause)

def click_css(t, selector, nth=0, pause=1.2):
    cdp.click_el(t, selector, nth)
    time.sleep(pause)

def type_into(t, selector_value, text, by="label"):
    """Focus an input (found by label text or css) and type text after clearing it."""
    if by == "label":
        # click the label/element text which focuses its field
        click_text(t, selector_value, pause=0.6)
    else:
        click_css(t, selector_value, pause=0.6)
    cdp.key(t, "a", code="KeyA", vk=65, modifiers=2)
    time.sleep(0.15)
    cdp.key(t, "Backspace", code="Backspace", vk=8)
    time.sleep(0.15)
    t.send("Input.insertText", text=text)
    time.sleep(0.4)

def all_inputs(t):
    js = f"""(() => {{
      {WALK}
      const out = []; WALK(document, out);
      const res = [];
      for (const e of out) {{
        if (!['INPUT','TEXTAREA','SELECT'].includes(e.tagName)) continue;
        const r = e.getBoundingClientRect();
        if (r.width < 2 || r.height < 2) continue;
        res.push({{tag: e.tagName, type: e.type || '', name: e.name || e.id || '', val: (e.value || '').slice(0, 40), x: Math.round(r.x + r.width/2), y: Math.round(r.y + r.height/2), ph: e.placeholder || '', aria: e.getAttribute('aria-label') || '', lab: (e.labels && e.labels[0] ? e.labels[0].innerText : '').slice(0, 40)}});
      }}
      return JSON.stringify(res);
    }})()"""
    return json.loads(_eval(t, js))

def buttons(t):
    js = f"""(() => {{
      {WALK}
      const out = []; WALK(document, out);
      const res = [];
      for (const e of out) {{
        const tag = e.tagName;
        const role = e.getAttribute('role') || '';
        if (!(tag === 'BUTTON' || tag === 'A' || tag === 'S-BUTTON' || role === 'button' || role === 'link')) continue;
        const r = e.getBoundingClientRect();
        if (r.width < 2 || r.height < 2) continue;
        const txt = (e.innerText || e.textContent || e.getAttribute('aria-label') || '').replace(/\\s+/g, ' ').trim();
        res.push({{txt: txt.slice(0, 50), x: Math.round(r.x + r.width/2), y: Math.round(r.y + r.height/2), tag, aria: e.getAttribute('aria-label') || '', disabled: !!e.disabled}});
      }}
      return JSON.stringify(res);
    }})()"""
    return json.loads(_eval(t, js))

def wait_text(t, text, timeout=30, contains=True):
    end = time.time() + timeout
    while time.time() < end:
        txt = cdp.text(t)
        if (text in txt) if contains else (text == txt):
            return True
        time.sleep(1.5)
    return False

def frame_rect(page, frame_tab):
    """iframe bounding rect in top-level page coords (matches by frame url)."""
    furl = cdp.js(frame_tab, 'location.href')
    key = furl.split('?')[0]
    js = f"""(() => {{ const f=[...document.querySelectorAll('iframe')].find(x=>(x.src||'').split('?')[0]==={json.dumps(key)});
        if(!f) return null; const r=f.getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; }})()"""
    r = cdp.js(page, js)
    if not r:
        raise RuntimeError('iframe not found on page: ' + key)
    return r

def frame_click_text(page, frame_tab, text, exact=False, idx=0, pause=1.5, scroll=True):
    """Click an element inside an embedded (OOPIF) admin iframe using real mouse events on the top page."""
    fr = frame_rect(page, frame_tab)
    # locate + scroll inside the frame
    js = f"""(() => {{ {WALK}
      const out=[]; WALK(document, out); const res=[];
      for (const e of out) {{
        const txt=(e.innerText||e.textContent||'').replace(/\\s+/g,' ').trim();
        const ok = {json.dumps(exact)} ? txt==={json.dumps(text)} : txt.includes({json.dumps(text)});
        if(!ok) continue;
        const r=e.getBoundingClientRect(); if(r.width<2||r.height<2) continue;
        res.push([e, r.width*r.height, txt.length]);
      }}
      res.sort((a,b)=>a[1]-b[1]);
      const pick = res[{idx}];
      if(!pick) return null;
      const e = pick[0];
      if ({json.dumps(scroll)}) e.scrollIntoView({{block:'center', inline:'center'}});
      return 1;
    }})()"""
    if not cdp.js(frame_tab, js):
        raise RuntimeError(f'frame text not found: {text!r}')
    time.sleep(0.6)
    r = cdp.js(frame_tab, f"""(() => {{ {WALK}
      const out=[]; WALK(document, out); const res=[];
      for (const e of out) {{
        const txt=(e.innerText||e.textContent||'').replace(/\\s+/g,' ').trim();
        const ok = {json.dumps(exact)} ? txt==={json.dumps(text)} : txt.includes({json.dumps(text)});
        if(!ok) continue;
        const r=e.getBoundingClientRect(); if(r.width<2||r.height<2) continue;
        res.push([r.x, r.y, r.width, r.height, r.width*r.height]);
      }}
      res.sort((a,b)=>a[4]-b[4]);
      const p = res[{idx}]; if(!p) return null;
      return [p[0]+p[2]/2, p[1]+p[3]/2];
    }})()""")
    if not r:
        raise RuntimeError(f'frame text vanished: {text!r}')
    px, py = fr[0] + r[0], fr[1] + r[1]
    cdp.click(page, px, py)
    time.sleep(pause)
    return px, py

def frame_click_button(page, frame_tab, text, pause=1.5, exact=False, idx=0, contains=True):
    """Click a visible button/link in an embedded iframe by its label or aria-label."""
    fr = frame_rect(page, frame_tab)
    cands = [b for b in buttons(frame_tab) if (b['txt'] == text or b['aria'] == text) if exact] if exact else \
            [b for b in buttons(frame_tab) if text in (b['txt'] + ' ' + b['aria'])]
    if not cands:
        raise RuntimeError(f'frame button not found: {text!r} :: ' + str([b["txt"][:30] for b in buttons(frame_tab)][:25]))
    b = cands[idx]
    cdp.click(page, fr[0] + b['x'], fr[1] + b['y'])
    time.sleep(pause)
    return b

def js_click_text(t, text, exact=False, idx=0, pause=1.5, tags=("BUTTON","A","S-BUTTON","SUMMARY")):
    """Click via element.click() inside the tab/frame (works when real-mouse hits inner divs)."""
    js = f"""(() => {{ {WALK}
      const out=[]; WALK(document, out); const res=[];
      const tags={json.dumps(list(tags))};
      for (const e of out) {{
        if (tags && !tags.includes(e.tagName)) continue;
        const txt=(e.innerText||e.textContent||'').replace(/\\s+/g,' ').trim();
        const aria=(e.getAttribute('aria-label')||'').replace(/\\s+/g,' ').trim();
        const ok = {json.dumps(exact)} ? (txt==={json.dumps(text)} || aria==={json.dumps(text)}) : (txt.includes({json.dumps(text)}) || aria.includes({json.dumps(text)}));
        if(!ok) continue;
        const r=e.getBoundingClientRect(); if(r.width<2||r.height<2) continue;
        res.push([e, r.width*r.height]);
      }}
      res.sort((a,b)=>a[1]-b[1]);
      if(!res.length) return 'none';
      res[{idx}][0].click();
      return 'clicked';
    }})()"""
    r = cdp.js(t, js)
    if r == 'none':
        raise RuntimeError(f'js_click_text: no visible element with text {text!r}')
    time.sleep(pause)
    return r

def ax_nodes(t):
    try:
        t.send('Accessibility.enable')
    except Exception:
        pass
    return t.send('Accessibility.getFullAXTree').get('nodes', [])

def ax_find(t, name, exact=False, roles=None):
    out = []
    for n in ax_nodes(t):
        if n.get('ignored'):
            continue
        role = (n.get('role') or {}).get('value', '')
        nm = (n.get('name') or {}).get('value', '') or ''
        if roles and role not in roles:
            continue
        if (nm == name) if exact else (name.lower() in nm.lower()):
            out.append({'role': role, 'name': nm, 'bid': n.get('backendDOMNodeId')})
    return out

def ax_box(t, bid, scroll=True):
    if scroll:
        try:
            t.send('DOM.scrollIntoViewIfNeeded', backendNodeId=bid)
            time.sleep(0.4)
        except Exception:
            pass
    try:
        m = t.send('DOM.getBoxModel', backendNodeId=bid)
    except Exception:
        return None
    q = m['model'].get('border') or m['model'].get('content')
    xs, ys = q[0::2], q[1::2]
    return (min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))

def ax_click(t, name, exact=True, roles=None, idx=0, pause=1.5, page=None, frame_tab=None):
    """Click an accessible node by its AX name (works through shadow DOM)."""
    cands = ax_find(t, name, exact=exact, roles=roles)
    if not cands:
        raise RuntimeError(f'ax_click: no node named {name!r}')
    for c in cands[idx:idx + 4]:
        if not c['bid']:
            continue
        b = ax_box(t, c['bid'])
        if not b or b[2] < 2 or b[3] < 2:
            continue
        x, y = b[0] + b[2] / 2, b[1] + b[3] / 2
        if page is not None and frame_tab is not None:
            fr = frame_rect(page, frame_tab)
            cdp.click(page, fr[0] + x, fr[1] + y)
        else:
            cdp.click(t, x, y)
        time.sleep(pause)
        return c
    raise RuntimeError(f'ax_click: node {name!r} had no clickable box')
