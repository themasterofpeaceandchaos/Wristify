"""Wristify — 3-slide business deck (title, business description + screenshots)."""
import os
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

ROOT = '/home/scatiux/Projs/Wristify'
SHOTS = ROOT + '/screenshots'
OUT = ROOT + '/presentation'
os.makedirs(OUT, exist_ok=True)

IVORY = RGBColor(0xFA, 0xF6, 0xF0)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x1B, 0x16, 0x14)
MUTED = RGBColor(0x6E, 0x62, 0x5B)
BORDER = RGBColor(0xE7, 0xDE, 0xD3)
ACCENT = RGBColor(0xA4, 0x55, 0x2A)
SOFT = RGBColor(0xF7, 0xE7, 0xDA)
PANEL = RGBColor(0xF7, 0xF3, 0xED)
SERIF = 'Georgia'
SANS = 'Arial'

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BL = prs.slide_layouts[6]


def slide():
    s = prs.slides.add_slide(BL)
    bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid(); bg.fill.fore_color.rgb = IVORY
    bg.line.fill.background(); bg.shadow.inherit = False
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
        r = p.add_run(); r.text = line
        r.font.size = Pt(size); r.font.bold = bold; r.font.name = font; r.font.color.rgb = color
    return box


def eyebrow(s, text, x=0.7, y=0.55, color=ACCENT):
    return tb(s, x, y, 9, 0.3, text.upper(), size=10.5, color=color, bold=True)


def heading(s, text, x=0.7, y=0.85, w=11.9, size=30):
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


def panel(s, x, y, w, h, fill=WHITE, line=BORDER, radius=True):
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
            shp.adjustments[0] = 0.05
        except Exception:
            pass
    return shp


def bullets(s, x, y, w, items, size=13, gap=9):
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(0.4))
    tf = box.text_frame; tf.word_wrap = True
    tf.margin_left = 0; tf.margin_right = 0; tf.margin_top = 0; tf.margin_bottom = 0
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap); p.line_spacing = 1.18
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


def caption(s, x, y, w, text, align=PP_ALIGN.LEFT):
    return tb(s, x, y, w, 0.25, text, size=8.5, color=MUTED, align=align)


# ------------------------------------------------------------------ 1 · title
s = slide()
panel(s, 0, 0, 5.65, 7.5, fill=INK, line=None, radius=False)
tb(s, 0.75, 0.8, 4.4, 0.3, 'BRACELET BUSINESS', size=10.5, color=SOFT, bold=True)
tb(s, 0.75, 1.7, 4.5, 1.2, 'Wristify', size=72, color=IVORY, bold=True, font=SERIF, spacing=0.95)
tb(s, 0.75, 3.0, 4.4, 0.9, 'Bracelets for solo, couples and friends', size=21, color=SOFT, font=SERIF, spacing=1.05)
line = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.78), Inches(4.05), Inches(0.9), Inches(0.035))
line.fill.solid(); line.fill.fore_color.rgb = ACCENT; line.line.fill.background(); line.shadow.inherit = False
tb(s, 0.75, 4.5, 4.5, 0.3, 'GROUP MEMBERS', size=10.5, color=SOFT, bold=True)
tb(s, 0.75, 4.95, 4.5, 1.4, [
    'M. Hussam Habib',
    'Subhan Imran',
    'Zeeshan Ali',
], size=19, color=IVORY, font=SERIF, spacing=1.25, space_after=6)
tb(s, 0.75, 6.55, 4.4, 0.3, 'December 2026', size=11, color=MUTED)
pic(s, SHOTS + '/01-desktop-home.png', 6.15, 0.6, 6.55, 6.3)

# ------------------------------------------------------------------ 2 · the business
s = slide()
eyebrow(s, 'the business')
heading(s, 'What Wristify sells — and who it is for')
bullets(s, 0.7, 1.85, 5.25, [
    ('A bracelet shop with three lines.', ' Solo bracelets for boys and girls, matching pairs for couples, and packs of three or five for friends.'),
    ('The home page is the shop.', ' All eight bracelets sit on one page — photo, short description, price and any running offer on every card.'),
    ('Easy to find the right one.', ' Tabs for Solo, Couples and Friends, a price sort, and filters like Under Rs 3,000.'),
    ('Offers built in.', ' Buy 2 save 15%, free shipping over Rs 5,000, and a couples set at 20% off.'),
    ('Price range:', ' Rs 1,899 to Rs 7,999.'),
], size=12.5, gap=10)
caption(s, 0.7, 6.75, 5.25, 'The storefront on desktop — the listing is the landing page.')
pic(s, SHOTS + '/01-desktop-home.png', 6.2, 1.5, 6.5, 5.35)

# ------------------------------------------------------------------ 3 · the experience
s = slide()
eyebrow(s, 'how the shop works')
heading(s, 'From browsing to placing an order')
bullets(s, 0.7, 1.85, 4.4, [
    ('Add to cart.', ' Clicking a card or its Add to cart button puts the bracelet in the cart and the counter goes up.'),
    ('The cart asks for details.', ' Shipping details (name, phone, email, address, city) and a payment method — card, cash on delivery or mobile wallet.'),
    ('Order placed.', ' The shopper gets an order number and a receipt by email.'),
    ('Same on a phone.', ' Two-column grid, a sticky cart bar, and the cart as a full-screen sheet.'),
], size=12, gap=10)
pic(s, SHOTS + '/03-desktop-cart-drawer.png', 5.2, 1.55, 3.75, 5.3)
caption(s, 5.2, 6.9, 3.75, 'Cart — shipping details, payment, total', align=PP_ALIGN.CENTER)
pic(s, SHOTS + '/04-desktop-order-placed.png', 9.15, 1.55, 3.75, 2.35)
caption(s, 9.15, 3.95, 3.75, 'Order placed', align=PP_ALIGN.CENTER)
panel(s, 9.15, 4.35, 1.72, 2.5, fill=WHITE, line=BORDER, radius=True)
pic(s, SHOTS + '/07-mobile-cart-drawer.png', 9.24, 4.44, 1.54, 2.32, border=False)
panel(s, 11.18, 4.35, 1.72, 2.5, fill=WHITE, line=BORDER, radius=True)
pic(s, SHOTS + '/06-mobile-sticky-bar.png', 11.27, 4.44, 1.54, 2.32, border=False)
caption(s, 9.15, 6.9, 1.72, 'Cart on mobile', align=PP_ALIGN.CENTER)
caption(s, 11.18, 6.9, 1.72, 'Sticky cart bar', align=PP_ALIGN.CENTER)

prs.core_properties.title = 'Wristify — bracelet business'
prs.core_properties.author = 'M. Hussam Habib, Subhan Imran, Zeeshan Ali'
out = OUT + '/Wristify-Storefront-Deck.pptx'
prs.save(out)
print('saved', out, os.path.getsize(out), 'bytes')
