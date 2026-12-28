"""Build the Wristify university-project deck (.pptx) with python-pptx."""
import os
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

ROOT = '/home/scatiux/Projs/Wristify'
SHOTS = ROOT + '/screenshots'
DESIGN = ROOT + '/design'
OUT = ROOT + '/presentation'
os.makedirs(OUT, exist_ok=True)

IVORY = RGBColor(0xFA, 0xF6, 0xF0)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x1B, 0x16, 0x14)
MUTED = RGBColor(0x6E, 0x62, 0x5B)
BORDER = RGBColor(0xE7, 0xDE, 0xD3)
ACCENT = RGBColor(0xA4, 0x55, 0x2A)
SAGE = RGBColor(0x4A, 0x6B, 0x5D)
SOFT = RGBColor(0xF7, 0xE7, 0xDA)
PANEL = RGBColor(0xF7, 0xF3, 0xED)

SERIF = 'Georgia'
SANS = 'Arial'

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BL = prs.slide_layouts[6]
SW, SH = 13.333, 7.5


def slide():
    s = prs.slides.add_slide(BL)
    bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid(); bg.fill.fore_color.rgb = IVORY
    bg.line.fill.background()
    bg.shadow.inherit = False
    # send to back
    sp = bg._element
    sp.getparent().remove(sp)
    s.shapes._spTree.insert(2, sp)
    return s


def tb(s, x, y, w, h, text, size=13, color=INK, bold=False, font=SANS, align=PP_ALIGN.LEFT,
       spacing=1.12, anchor=MSO_ANCHOR.TOP, space_after=4):
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = 0; tf.margin_right = 0; tf.margin_top = 0; tf.margin_bottom = 0
    lines = text if isinstance(text, list) else [text]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        p.space_after = Pt(space_after)
        if isinstance(line, tuple):
            if len(line) == 2 and isinstance(line[1], str):
                content, opts = line[0] + line[1], {}
            else:
                content, opts = line
        else:
            content, opts = line, {}
        r = p.add_run()
        r.text = content
        r.font.size = Pt(opts.get('size', size))
        r.font.bold = opts.get('bold', bold)
        r.font.name = opts.get('font', font)
        r.font.color.rgb = opts.get('color', color)
        r.font.italic = opts.get('italic', False)
    return box


def eyebrow(s, text, x=0.7, y=0.55, color=ACCENT):
    return tb(s, x, y, 9, 0.3, text.upper(), size=10.5, color=color, bold=True)


def title(s, text, x=0.7, y=0.85, w=11.9, size=30):
    return tb(s, x, y, w, 0.8, text, size=size, color=INK, bold=True, font=SERIF, spacing=1.0)


def pic(s, path, bx, by, bw, bh, border=True):
    im = Image.open(path)
    iw, ih = im.size
    r = iw / ih
    if bw / bh > r:
        h = bh; w = h * r
    else:
        w = bw; h = w / r
    x = bx + (bw - w) / 2
    y = by + (bh - h) / 2
    p = s.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    if border:
        p.line.color.rgb = BORDER
        p.line.width = Pt(0.75)
    return p, (x, y, w, h)


def panel(s, x, y, w, h, fill=WHITE, line=BORDER, radius=False):
    shp = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
                             Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid(); shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line; shp.line.width = Pt(0.75)
    shp.shadow.inherit = False
    if radius:
        try:
            shp.adjustments[0] = 0.06
        except Exception:
            pass
    return shp


def footer(s, n, total=None):
    tb(s, 0.7, 7.08, 7, 0.25, 'Wristify  ·  bracelet storefront on Shopify  ·  university project', size=9, color=MUTED)
    tb(s, 12.0, 7.08, 0.7, 0.25, f'{n:02d}', size=9, color=MUTED, align=PP_ALIGN.RIGHT)


def bullets(s, x, y, w, items, size=13, gap=8, color=INK):
    """items: list of (bold_lead, rest) or plain strings."""
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(0.4))
    tf = box.text_frame; tf.word_wrap = True
    tf.margin_left = 0; tf.margin_right = 0; tf.margin_top = 0; tf.margin_bottom = 0
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.line_spacing = 1.16
        r0 = p.add_run(); r0.text = '—  '
        r0.font.size = Pt(size); r0.font.color.rgb = ACCENT; r0.font.name = SANS; r0.font.bold = True
        if isinstance(it, tuple):
            lead, rest = it
            r1 = p.add_run(); r1.text = lead
            r1.font.size = Pt(size); r1.font.bold = True; r1.font.name = SANS; r1.font.color.rgb = INK
            if rest:
                r2 = p.add_run(); r2.text = rest
                r2.font.size = Pt(size); r2.font.name = SANS; r2.font.color.rgb = INK
        else:
            r1 = p.add_run(); r1.text = it
            r1.font.size = Pt(size); r1.font.name = SANS; r1.font.color.rgb = INK
    return box


# ---------------------------------------------------------------- 01 title
s = slide()
panel(s, 0, 0, 5.55, 7.5, fill=INK, line=None)
pic(s, SHOTS + '/01-desktop-home.png', 6.05, 0.55, 6.65, 6.4)
tb(s, 0.75, 0.8, 4.2, 0.3, 'UNIVERSITY PROJECT  ·  FRONTEND DEMO', size=10.5, color=SOFT, bold=True)
tb(s, 0.75, 2.05, 4.4, 1.2, 'Wristify', size=66, color=IVORY, bold=True, font=SERIF, spacing=0.95)
tb(s, 0.75, 3.35, 4.2, 1.2, 'A bracelet storefront built on Shopify', size=20, color=SOFT, font=SERIF, spacing=1.05)
line = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.78), Inches(4.55), Inches(0.9), Inches(0.035))
line.fill.solid(); line.fill.fore_color.rgb = ACCENT; line.line.fill.background(); line.shadow.inherit = False
tb(s, 0.75, 4.95, 4.3, 1.6, [
    'Solo · Couples · Friends bracelets',
    'Design system made in Stitch, built as a Shopify theme',
    'Desktop 1440 px and mobile 390 px — screenshots inside',
], size=12.5, color=RGBColor(0xD9, 0xCF, 0xC6), spacing=1.25, space_after=7)
tb(s, 0.75, 6.55, 4.4, 0.3, 'December 2026', size=11, color=MUTED)

# ---------------------------------------------------------------- 02 brief
s = slide()
eyebrow(s, '01  ·  the brief')
title(s, 'One landing page, and the cart that follows it')
bullets(s, 0.7, 1.85, 6.6, [
    ('Landing page is the product listing', ' — no separate hero, no marketing sections'),
    ('Every card shows', ' photo, name, short detail, price, offer and an Add to cart button'),
    ('Clicking a card', ' (or its button) raises the cart counter'),
    ('The cart opens a drawer', ' that asks for shipping details and a payment method'),
    ('Frontend only', ' — no backend, no real payment; built for a university presentation'),
    ('Desktop and mobile', ' views both required'),
], size=13.5, gap=11)
tb(s, 0.7, 5.85, 6.4, 0.9, [
    'Category split: solo boys & girls, couples pairs, friends packs of 3 and 5.',
    'Name: Wristify. Currency: PKR. 8 products, 4 · 2 · 2 across the three lines.',
], size=12, color=MUTED, spacing=1.22, space_after=6)
pic(s, DESIGN + '/03-mobile-home.png', 7.7, 1.5, 2.2, 5.1)
pic(s, DESIGN + '/01-desktop-home.png', 8.9, 2.1, 3.9, 4.4)

# ---------------------------------------------------------------- 03 design
s = slide()
eyebrow(s, '02  ·  design direction')
title(s, 'Designed first in Stitch, one tokens file for everything')
tb(s, 0.7, 1.72, 6.0, 0.5, 'Warm craft-editorial — ivory paper, espresso ink, a single terracotta accent. No gradients, no glass, no indigo.', size=12.5, color=MUTED)
pic(s, DESIGN + '/01-desktop-home.png', 0.7, 2.2, 4.3, 4.55)
# swatches
sw = [('bg', '#FAF6F0', IVORY), ('surface', '#FFFFFF', WHITE), ('ink', '#1B1614', INK), ('muted', '#6E625B', MUTED),
      ('border', '#E7DED3', BORDER), ('accent', '#A4552A', ACCENT), ('accent-soft', '#F7E7DA', SOFT),
      ('sage', '#4A6B5D', SAGE), ('success', '#3F6B4F', RGBColor(0x3F, 0x6B, 0x4F))]
x0, y0 = 5.35, 2.25
for i, (nm, hx, col) in enumerate(sw):
    cx = x0 + (i % 3) * 1.35
    cy = y0 + (i // 3) * 1.05
    box = panel(s, cx, cy, 1.18, 0.5, fill=col, line=BORDER, radius=True)
    tb(s, cx, cy + 0.56, 1.2, 0.4, [(nm, {'size': 8.5, 'bold': True, 'color': INK}), (hx, {'size': 8.5, 'color': MUTED})], spacing=1.0, space_after=0)
tb(s, 9.55, 2.25, 3.1, 1.6, [
    ('Playfair Display', {'font': SERIF, 'size': 19, 'bold': True, 'color': INK}),
    ('Headlines, brand, product names', {'size': 9.5, 'color': MUTED}),
], spacing=1.05, space_after=1)
tb(s, 9.55, 3.15, 3.1, 1.6, [
    ('Manrope', {'size': 19, 'bold': True, 'color': INK}),
    ('UI, labels (11 px caps, .1em), prices, forms', {'size': 9.5, 'color': MUTED}),
], spacing=1.05, space_after=1)
tb(s, 5.35, 5.55, 7.3, 1.3, [
    ('Eight components designed, then built: ', 'header + offer bar · intro strip with sort & chips · category tabs · product card · load more · footer · cart drawer (shipping + payment + summary) · order confirmation'),
], size=11.5, color=INK, spacing=1.2)
tb(s, 5.35, 6.5, 7.3, 0.5, 'design/DESIGN.md is the single source of truth — every hex, radius and label in the theme comes from it.', size=11, color=MUTED)

# ---------------------------------------------------------------- 04 how built
s = slide()
eyebrow(s, '03  ·  how it is built')
title(s, 'A Shopify theme: one custom section, no apps, no backend')
bullets(s, 0.7, 1.8, 6.5, [
    ('Theme "wristify"', ' — Dawn 16.2.0 as a base, stripped to a single landing section'),
    ('sections/wristify-landing.liquid', ' renders header, offer bar, tabs, grid and footer from Shopify products'),
    ('assets/wristify.css + wristify.js', ' — the approved tokens and all cart behaviour, 1:1 with the design'),
    ('Catalog: 8 products', ' imported from CSV — title, description, price, compare-at price, tags, photo'),
    ('Tags do the merchandising', ' — solo / couples / friends, boys / girls, new, pack3 / pack5, buy2, pair'),
    ('Cart lives in the browser', ' (localStorage): counter, quantity, COUPLES20 −20%, free shipping ≥ Rs 5,000, order id'),
], size=12.5, gap=10)
panel(s, 7.65, 1.8, 4.95, 4.75, fill=WHITE, line=BORDER, radius=True)
tb(s, 7.95, 1.98, 4.4, 0.3, 'STORE AT A GLANCE', size=10, bold=True, color=ACCENT)
rows = [
    ('Store', 'zpgfzi-sd.myshopify.com (private / password)'),
    ('Theme', 'wristify — published'),
    ('Home template', 'sections/wristify-landing.liquid'),
    ('Products', '8 active · 100 in stock each · PKR'),
    ('Images', '8 product photos on Shopify CDN'),
    ('Cart', 'client-side demo · "Secure checkout · demo only"'),
    ('Checkout calls', 'none — no payment gateway wired'),
]
yy = 2.35
for k, v in rows:
    tb(s, 7.95, yy, 1.35, 0.42, k.upper(), size=8.5, bold=True, color=MUTED)
    tb(s, 9.3, yy - 0.025, 3.1, 0.5, v, size=10.5, color=INK, spacing=1.05)
    yy += 0.6
tb(s, 0.7, 6.15, 6.5, 0.8, 'The approved Stitch screens stayed the spec: layout, copy, badges, prices and drawer order were transcribed into Liquid/CSS, not re-invented.', size=11, color=MUTED, spacing=1.2)

# ---------------------------------------------------------------- 05 desktop home
s = slide()
eyebrow(s, '04  ·  desktop · 1440 px')
title(s, 'The landing page is the listing')
bullets(s, 0.7, 1.8, 4.1, [
    ('Header', ' — wordmark, category nav, cart count badge'),
    ('Offer bar', ' — Buy 2, save 15% · Free shipping over Rs 5,000 · Gift wrap on couples sets'),
    ('Intro strip', ' — title, sort select, Under Rs 3,000 and In stock chips'),
    ('Tabs', ' — All 8 · Solo 4 · Couples 2 · Friends 2, counts computed from products'),
    ('4 × 2 grid', ' — badges (−20%, NEW, PACK OF 3, PACK OF 5), struck compare-at price, terracotta offer lines'),
    ('Load more', ' rounds the page off, then the four-column footer'),
], size=11.5, gap=9)
pic(s, SHOTS + '/01-desktop-home.png', 5.05, 1.55, 7.65, 5.45)

# ---------------------------------------------------------------- 06 desktop add
s = slide()
eyebrow(s, '05  ·  desktop · add to cart')
title(s, 'Clicking a card raises the cart counter')
bullets(s, 0.7, 1.8, 4.2, [
    ('Card and button both add', ' — the whole card is a target, the ink button is the explicit one'),
    ('Button flips to "Added ✓"', ' in success green for 1.5 s'),
    ('Header badge increments', ' and pulses once — 0 → 1 here'),
    ('Nothing leaves the browser', ' — items sit in localStorage and survive a reload'),
], size=12.5, gap=11)
pic(s, SHOTS + '/02-desktop-added.png', 5.05, 2.0, 7.65, 4.6)

# ---------------------------------------------------------------- 07 desktop drawer
s = slide()
eyebrow(s, '06  ·  desktop · cart drawer')
title(s, 'Cart: shipping details, payment block, summary')
bullets(s, 0.7, 1.8, 4.25, [
    ('Line items', ' — thumbnail, variant line, price, − / + stepper, Remove'),
    ('Progress', ' — free shipping unlocked over Rs 5,000; COUPLES20 chip applies −20% to couples items'),
    ('Shipping details', ' — full name, phone, email, city, address, postal code, country'),
    ('Payment', ' — Card (number, name, expiry, CVV) expanded; Cash on delivery and Mobile wallet selectable'),
    ('Summary', ' — subtotal Rs 6,998 · shipping Free · discount −Rs 900 · total Rs 6,098'),
    ('Place order', ' pinned under the scroll with the "demo only" caption'),
], size=11, gap=8)
pic(s, SHOTS + '/03-desktop-cart-drawer.png', 5.15, 1.5, 7.55, 5.5)

# ---------------------------------------------------------------- 08 desktop placed
s = slide()
eyebrow(s, '07  ·  desktop · confirmation')
title(s, 'Place order → validated, confirmed, cleared')
bullets(s, 0.7, 1.8, 4.2, [
    ('Validation', ' — name, phone, email, address and city are required; errors show inline under the field'),
    ('Payment choice', ' — the selected card is outlined in ink 2 px with a filled radio'),
    ('Confirmation panel', ' — check mark, Order WR-2026-XXXX, receipt line to the email, Keep browsing'),
    ('Cart clears', ' so the next run of the demo starts empty'),
], size=12.5, gap=11)
pic(s, SHOTS + '/04-desktop-order-placed.png', 5.05, 2.0, 7.65, 4.6)

# ---------------------------------------------------------------- 09 mobile home
s = slide()
eyebrow(s, '08  ·  mobile · 390 px')
title(s, 'Same page on a phone — grid, tabs, sticky cart bar')
bullets(s, 0.7, 1.85, 4.0, [
    ('Header', ' keeps the wordmark and collapses the nav'),
    ('Offer bar', ' becomes one ellipsised line'),
    ('Chips and tabs', ' scroll horizontally inside the 390 px viewport'),
    ('2-column grid', ' — 12 px gutter, 2-line clamped detail, 40 px buttons'),
    ('Sticky bar', ' shows Cart (2) · Rs 6,098 → once the header scrolls away'),
    ('Drawer', ' turns into a full-height sheet with Place order pinned'),
], size=11.5, gap=10)
# two phone frames
panel(s, 5.25, 1.55, 3.35, 5.45, fill=WHITE, line=BORDER, radius=True)
pic(s, SHOTS + '/05-mobile-home-top.png', 5.4, 1.68, 3.05, 5.2, border=False)
panel(s, 8.95, 1.55, 3.35, 5.45, fill=WHITE, line=BORDER, radius=True)
pic(s, SHOTS + '/06-mobile-sticky-bar.png', 9.1, 1.68, 3.05, 5.2, border=False)
tb(s, 5.25, 7.0, 3.35, 0.25, 'landing — top of page (full page in screenshots/05)', size=8.5, color=MUTED, align=PP_ALIGN.CENTER)
tb(s, 8.95, 7.0, 3.35, 0.25, 'scrolled — sticky cart bar', size=8.5, color=MUTED, align=PP_ALIGN.CENTER)

# ---------------------------------------------------------------- 10 mobile cart
s = slide()
eyebrow(s, '09  ·  mobile · cart drawer')
title(s, 'The drawer on a phone: form first, payment & summary below')
bullets(s, 0.7, 1.85, 4.0, [
    ('Top of the sheet', ' — items, progress bar, COUPLES20 chip, shipping details'),
    ('Scroll', ' — payment cards, order summary and Place order'),
    ('Same data', ' as desktop: the drawer is one component, two layouts'),
], size=12, gap=11)
panel(s, 5.25, 1.55, 3.35, 5.45, fill=WHITE, line=BORDER, radius=True)
pic(s, SHOTS + '/07-mobile-cart-drawer.png', 5.4, 1.68, 3.05, 5.2, border=False)
panel(s, 8.95, 1.55, 3.35, 5.45, fill=WHITE, line=BORDER, radius=True)
pic(s, SHOTS + '/08-mobile-cart-payment.png', 9.1, 1.68, 3.05, 5.2, border=False)
tb(s, 5.25, 7.0, 3.35, 0.25, 'drawer — items & shipping', size=8.5, color=MUTED, align=PP_ALIGN.CENTER)
tb(s, 8.95, 7.0, 3.35, 0.25, 'scrolled — payment & total', size=8.5, color=MUTED, align=PP_ALIGN.CENTER)

# ---------------------------------------------------------------- 11 matrix
s = slide()
eyebrow(s, '10  ·  requirement → evidence')
title(s, 'Every requirement, and where it is shown')
rows = [
    ('Requirement', 'Built', 'Evidence'),
    ('Landing page is the product listing', 'Home template renders the 8-card grid, tabs and offer bar; no hero section', 'Desktop 01 · Mobile 05'),
    ('Card: image, detail, price, offers', 'Liquid card + tags: NEW / −20% / PACK badges, compare-at price, offer line', 'Desktop 01–02'),
    ('Add to cart button on each card', 'Ink button per card; whole card is clickable too', 'Desktop 02'),
    ('Cart counter goes up', 'Header badge + mobile bar update from localStorage, with pulse', 'Desktop 02 · Mobile 06'),
    ('Cart asks shipping details + payment', 'Drawer: 7 shipping fields, Card / Cash on delivery / Mobile wallet, summary, Place order', 'Desktop 03 · Mobile 07–08'),
    ('Frontend only (university demo)', 'No backend or gateway; order id generated client-side; "demo only" caption', 'Desktop 04'),
    ('Desktop + mobile screenshots', 'Captured at 1440×900 and 390×844, 2× DPR, from the published theme', 'All shots'),
]
tl, tt, tw = 0.7, 1.75, 11.95
tbl_shape = s.shapes.add_table(len(rows), 3, Inches(tl), Inches(tt), Inches(tw), Inches(4.6))
table = tbl_shape.table
table.columns[0].width = Inches(3.3)
table.columns[1].width = Inches(6.15)
table.columns[2].width = Inches(2.5)
for ri, row in enumerate(rows):
    table.rows[ri].height = Inches(0.42 if ri == 0 else 0.62)
    for ci, val in enumerate(row):
        cell = table.cell(ri, ci)
        cell.text = ''
        cell.margin_left = Inches(0.1); cell.margin_right = Inches(0.08)
        cell.margin_top = Inches(0.04); cell.margin_bottom = Inches(0.04)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        r = p.add_run(); r.text = val
        r.font.name = SANS
        r.font.size = Pt(10.5 if ri else 10)
        r.font.bold = (ri == 0 or ci == 0)
        r.font.color.rgb = IVORY if ri == 0 else INK
        cell.fill.solid()
        if ri == 0:
            cell.fill.fore_color.rgb = INK
        else:
            cell.fill.fore_color.rgb = WHITE if ri % 2 else PANEL

# ---------------------------------------------------------------- 12 limits
s = slide()
eyebrow(s, '11  ·  boundaries & next steps')
title(s, 'What is real, what is demo, what comes next')
panel(s, 0.7, 1.8, 5.85, 2.55, fill=WHITE, line=BORDER, radius=True)
tb(s, 0.98, 1.98, 5.3, 0.3, 'REAL IN THIS BUILD', size=10, bold=True, color=SAGE)
bullets(s, 0.98, 2.35, 5.3, [
    'Published Shopify theme with a custom Liquid section',
    '8 live products with images, prices, compare-at prices and tags',
    'Cart counter, drawer, validation and confirmation all working end to end',
], size=11, gap=5)
panel(s, 6.75, 1.8, 5.85, 2.55, fill=WHITE, line=BORDER, radius=True)
tb(s, 7.03, 1.98, 5.3, 0.3, 'DEMO BOUNDARY', size=10, bold=True, color=ACCENT)
bullets(s, 7.03, 2.35, 5.3, [
    'No payment gateway — Card / COD / wallet are UI only',
    'Order id WR-2026-XXXX is generated in the browser',
    'Store is on trial and password-protected; screen shots taken from the theme preview',
], size=11, gap=5)
panel(s, 0.7, 4.55, 11.9, 2.1, fill=PANEL, line=BORDER, radius=True)
tb(s, 0.98, 4.72, 5.3, 0.3, 'IF THIS BECAME A REAL STORE', size=10, bold=True, color=INK)
tb(s, 0.98, 5.05, 5.35, 1.4, [
    '• Swap the demo cart for Shopify’s real checkout (cart permalink / Ajax API)',
    '• Product page + quick view so “click the card” has a destination',
    '• Collections for Solo, Couples, Friends to drive the tabs from admin',
    '• Real payments, shipping rates and order emails',
], size=11, color=INK, spacing=1.2, space_after=4)
tb(s, 6.9, 5.05, 5.4, 1.4, [
    '• Move the offer rules to Shopify discount codes (COUPLES20)',
    '• Rename the store to Wristify and publish the domain',
    '• Add more products — the grid and counts already scale',
], size=11, color=INK, spacing=1.2, space_after=4)
tb(s, 0.7, 6.85, 11.9, 0.35, 'Files: Projs/Wristify — theme/, design/DESIGN.md, screenshots/ (PNG), presentation/', size=10, color=MUTED)

prs.core_properties.title = 'Wristify — bracelet storefront on Shopify'
prs.core_properties.author = 'Wristify project'
out = OUT + '/Wristify-Storefront-Deck.pptx'
prs.save(out)
print('saved', out, os.path.getsize(out), 'bytes,', len(prs.slides.__iter__.__self__._sldIdLst), 'slides')
