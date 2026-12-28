"""Organizational analysis deck — 4 slides, content taken from Organization History.txt only."""
import os
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

ROOT = '/home/scatiux/Projs/Wristify'
OUT = ROOT + '/presentation'
os.makedirs(OUT, exist_ok=True)

FIRM_NAME = os.environ.get('FIRM_NAME', 'Hussain Electric Private Limited')

IVORY = RGBColor(0xFA, 0xF6, 0xF0)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x1B, 0x16, 0x14)
MUTED = RGBColor(0x6E, 0x62, 0x5B)
BORDER = RGBColor(0xE7, 0xDE, 0xD3)
ACCENT = RGBColor(0xA4, 0x55, 0x2A)
SOFT = RGBColor(0xF7, 0xE7, 0xDA)
PANEL = RGBColor(0xF7, 0xF3, 0xED)
SAGE = RGBColor(0x4A, 0x6B, 0x5D)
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
       spacing=1.15, anchor=MSO_ANCHOR.TOP, space_after=4, italic=False):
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
        r.font.size = Pt(size); r.font.bold = bold; r.font.name = font
        r.font.color.rgb = color; r.font.italic = italic
    return box


def eyebrow(s, text, x=0.7, y=0.55, color=ACCENT):
    return tb(s, x, y, 9, 0.3, text.upper(), size=10.5, color=color, bold=True)


def heading(s, text, x=0.7, y=0.85, w=11.9, size=30):
    return tb(s, x, y, w, 0.8, text, size=size, color=INK, bold=True, font=SERIF, spacing=1.0)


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
            shp.adjustments[0] = 0.06
        except Exception:
            pass
    return shp


def rule(s, x, y, w, h=0.03, color=ACCENT):
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    r.fill.solid(); r.fill.fore_color.rgb = color
    r.line.fill.background(); r.shadow.inherit = False
    return r


# ------------------------------------------------------------------ 1 · title
s = slide()
panel(s, 0, 0, 5.75, 7.5, fill=INK, line=None, radius=False)
tb(s, 0.75, 0.8, 4.6, 0.3, 'PRIVATE LIMITED  ·  EST. 2016', size=10.5, color=SOFT, bold=True)
tb(s, 0.75, 1.42, 4.8, 1.95, FIRM_NAME, size=36, color=IVORY, bold=True, font=SERIF, spacing=1.0)
tb(s, 0.75, 3.35, 4.6, 0.9, 'Transformer distribution supplier', size=18, color=SOFT, font=SERIF, spacing=1.05)
rule(s, 0.78, 4.22, 0.9, 0.035)
tb(s, 0.75, 4.62, 4.5, 0.3, 'GROUP MEMBERS', size=10.5, color=SOFT, bold=True)
tb(s, 0.75, 5.05, 4.5, 1.4, [
    'M. Hussam Habib',
    'Subhan Imran',
    'Zeeshan Ali',
], size=19, color=IVORY, font=SERIF, spacing=1.25, space_after=6)
tb(s, 0.75, 6.55, 4.4, 0.3, 'Principles of Management  ·  Fall 2026', size=10.5, color=MUTED)

# right: contents card
panel(s, 6.15, 0.75, 6.4, 6.0, fill=WHITE, line=BORDER, radius=True)
tb(s, 6.55, 1.05, 5.6, 0.3, 'IN THIS PRESENTATION', size=10, color=ACCENT, bold=True)
items = [
    ('01', 'Organization History', 'How the firm started in 2016 and who built it'),
    ('02', 'PESTLE Analysis', 'Political, economic, social and technological factors'),
    ('03', 'Structure of the Firm', 'The people who run it and the roles they hold'),
]
yy = 1.7
for num, ttl, sub in items:
    tb(s, 6.55, yy, 0.9, 0.6, num, size=30, color=ACCENT, bold=True, font=SERIF)
    tb(s, 7.5, yy + 0.02, 4.7, 0.4, ttl, size=19, color=INK, bold=True, font=SERIF)
    tb(s, 7.5, yy + 0.42, 4.7, 0.4, sub, size=11.5, color=MUTED)
    if num != '03':
        rule(s, 6.55, yy + 1.15, 5.6, 0.012, color=BORDER)
    yy += 1.5

# ------------------------------------------------------------------ 2 · history
s = slide()
eyebrow(s, '01  ·  organization history')
heading(s, 'How the firm started')
facts = [
    ('2016', 'Started working as a transformer distribution supplier in 2016.'),
    ('Private limited', 'It is a private limited firm.'),
    ('Founded by', 'This firm was built by Muhammad Hussain Tahir and Abdul Gafoor.'),
]
yy = 2.05
for tag, text in facts:
    panel(s, 0.7, yy, 11.95, 1.35, fill=WHITE, line=BORDER, radius=True)
    tb(s, 1.05, yy + 0.22, 2.6, 0.4, tag.upper(), size=11, color=ACCENT, bold=True)
    tb(s, 3.9, yy + 0.2, 8.45, 0.95, text, size=21, color=INK, font=SERIF, spacing=1.12, anchor=MSO_ANCHOR.MIDDLE)
    yy += 1.6

# ------------------------------------------------------------------ 3 · PESTLE
s = slide()
eyebrow(s, '02  ·  pestle analysis')
heading(s, 'What affects the firm from outside')
cards = [
    ('P', 'Political', 'There is no direct impact of government on the firm, because the government just gives them tenders.'),
    ('E', 'Economic', 'The economy directly impacts the firm.'),
    ('S', 'Social', 'Society does not impact the firm, but the firm is contributing in the society.'),
    ('T', 'Technological', 'Technological innovations are very helpful for the firm.'),
]
cw, ch, gx, gy = 5.85, 2.15, 0.25, 0.25
x0, y0 = 0.7, 1.95
for i, (letter, label, text) in enumerate(cards):
    cx = x0 + (i % 2) * (cw + gx)
    cy = y0 + (i // 2) * (ch + gy)
    panel(s, cx, cy, cw, ch, fill=WHITE, line=BORDER, radius=True)
    tb(s, cx + 0.35, cy + 0.28, 0.9, 0.9, letter, size=44, color=ACCENT, bold=True, font=SERIF, spacing=0.9)
    tb(s, cx + 1.35, cy + 0.32, cw - 1.7, 0.3, label.upper(), size=10.5, color=MUTED, bold=True)
    tb(s, cx + 1.35, cy + 0.68, cw - 1.75, ch - 0.85, text, size=15.5, color=INK, spacing=1.18)

# ------------------------------------------------------------------ 4 · structure
s = slide()
eyebrow(s, '03  ·  structure of the firm')
heading(s, 'Structure of the firm')

# CEO box
ceo_x, ceo_y, ceo_w, ceo_h = 4.35, 1.85, 4.65, 1.05
panel(s, ceo_x, ceo_y, ceo_w, ceo_h, fill=INK, line=None, radius=True)
tb(s, ceo_x, ceo_y + 0.17, ceo_w, 0.3, 'CEO', size=11, color=SOFT, bold=True, align=PP_ALIGN.CENTER)
tb(s, ceo_x, ceo_y + 0.47, ceo_w, 0.4, 'Muhammad Hussain Tahir', size=18, color=IVORY, bold=True, font=SERIF, align=PP_ALIGN.CENTER)

# connector: CEO down to a horizontal rail, then to each box
rail_y = 3.5
rule(s, 6.67, ceo_y + ceo_h, 0.02, rail_y - (ceo_y + ceo_h), color=INK)
boxes = [
    ('Mechanical Engineer', 'Abdul Ghafoor'),
    ('Foreman', 'Abdul Ghafoor'),
    ('Management Advisor', 'Abdullah Ghafoor'),
    ('Finance Manager', 'Hussain Haneef'),
    ('Hall Supervisor', 'Bilal and Azhar'),
]
bw, gap = 2.24, 0.19
bx0 = 0.7
box_y, box_h = 4.15, 1.6
centers = [bx0 + i * (bw + gap) + bw / 2 for i in range(5)]
rule(s, min(centers), rail_y, max(centers) - min(centers), 0.02, color=INK)
for cx in centers:
    rule(s, cx - 0.01, rail_y, 0.02, box_y - rail_y, color=INK)
for i, (role, name) in enumerate(boxes):
    bx = bx0 + i * (bw + gap)
    panel(s, bx, box_y, bw, box_h, fill=WHITE, line=BORDER, radius=True)
    rule(s, bx + 0.22, box_y + 0.25, 0.45, 0.028)
    tb(s, bx + 0.22, box_y + 0.38, bw - 0.4, 0.42, role, size=10.5, color=MUTED, bold=True, spacing=1.05)
    tb(s, bx + 0.22, box_y + 0.85, bw - 0.4, 0.6, name, size=15, color=INK, bold=True, font=SERIF, spacing=1.08)

tb(s, 0.7, 6.35, 11.95, 0.5, 'Abdul Ghafoor is listed as both Mechanical Engineer and Foreman.',
   size=10, color=MUTED)

prs.core_properties.title = FIRM_NAME + ' — organizational analysis'
prs.core_properties.author = 'M. Hussam Habib, Subhan Imran, Zeeshan Ali'
out = OUT + '/Organization-Analysis-Deck.pptx'
prs.save(out)
print('saved', out, os.path.getsize(out), 'bytes')
