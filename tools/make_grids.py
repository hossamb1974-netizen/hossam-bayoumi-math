# Build the grade-9 question PDF with big, uniform, empty drawing grids:
#  - transformation exercises (pages 20-22): old small grids removed, one big coordinate grid per exercise on the right
#  - statistics exercises (pages 24, 25, 30): empty chart axes with grid on the left
import sys, io, glob, pdfplumber, pikepdf
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image, ImageDraw, ImageFont
from cards import page_cards
from clean_grids import grids, close
import os
HERE = os.path.dirname(os.path.abspath(__file__))
TTF = os.path.join(HERE, 'ElMessiri-Bold.ttf')
pdfmetrics.registerFont(TTFont('Mes', TTF))
pdfmetrics.registerFont(TTFont('DejaVu', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
BLUE = (0.70, 0.76, 0.85); MINOR = (0.85, 0.88, 0.93); DARK = (0.13, 0.13, 0.13); INK = (0.2, 0.2, 0.2)
AD = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
def num(c, v, x, y, size, anchor='c'):
    s = str(v).translate(AD); neg = s.startswith('-'); s = s.lstrip('-')
    w = pdfmetrics.stringWidth(s, 'Mes', size) + (pdfmetrics.stringWidth('-', 'DejaVu', size) if neg else 0)
    x0 = x - w / 2 if anchor == 'c' else (x - w if anchor == 'r' else x)
    if neg: c.setFont('DejaVu', size); c.drawString(x0, y, '-'); x0 += pdfmetrics.stringWidth('-', 'DejaVu', size)
    c.setFont('Mes', size); c.drawString(x0, y, s)
def label_img(text, pt, rotate=False):
    S = 8; f = ImageFont.truetype(TTF, int(pt * S), layout_engine=ImageFont.Layout.RAQM)
    l, t, r, b = f.getbbox(text, direction='rtl', language='ar')
    im = Image.new('RGBA', (r - l + 8, b - t + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((4 - l, 4 - t), text, font=f, fill=(51, 51, 51, 255), direction='rtl', language='ar')
    if rotate: im = im.rotate(90, expand=True)
    b = io.BytesIO(); im.save(b, 'PNG'); return ImageReader(io.BytesIO(b.getvalue())), im.width / S, im.height / S
def coord_grid(c, ph, x0, top, S, R, step_lbl):
    """Square coordinate grid from -R..R on both axes, size S pt, top-left at (x0, top) in pdfplumber coords."""
    n = 2 * R; cell = S / n; yb = ph - top - S
    c.setStrokeColorRGB(*BLUE); c.setLineWidth(.6)
    for k in range(n + 1):
        c.line(x0 + k * cell, yb, x0 + k * cell, yb + S); c.line(x0, yb + k * cell, x0 + S, yb + k * cell)
    ox, oy = x0 + R * cell, yb + R * cell
    c.setStrokeColorRGB(*DARK); c.setLineWidth(1.3); c.line(x0, oy, x0 + S, oy); c.line(ox, yb, ox, yb + S)
    c.setFillColorRGB(*INK); fs = min(8, cell * .55) if step_lbl == 1 else 7
    for v in range(-R, R + 1):
        if v == 0 or v % step_lbl: continue
        num(c, v, ox + v * cell, oy - fs - 1.5, fs)
        num(c, v, ox - 2, oy + v * cell - fs * .35, fs, 'r')
    num(c, 0, ox - 2, oy - fs - 1.5, fs, 'r')
    c.setFont('Mes', 10); c.drawString(x0 + S - 10, oy + 3, 'س'); c.drawString(ox + 3, yb + S - 11, 'ص')
def chart(c, ph, x0, top, W, H, xr, xstep, xgrid, xlabels, yr, ystep, ygrid, xt, yt):
    """Empty chart: axes with grid. xlabels: values to label on x; y labels every ystep."""
    padL, padB = 32, 36
    gx0, gyb, gw, gh = x0 + padL, ph - top - H + padB, W - padL - 6, H - padB - 18
    sx = gw / (xr[1] - xr[0]); sy = gh / (yr[1] - yr[0])
    X = lambda v: gx0 + (v - xr[0]) * sx; Y = lambda v: gyb + (v - yr[0]) * sy
    c.setLineWidth(.5)
    v = xr[0]
    while v <= xr[1] + 1e-6:
        c.setStrokeColorRGB(*BLUE); c.line(X(v), gyb, X(v), gyb + gh); v += xgrid
    v = yr[0]
    while v <= yr[1] + 1e-6:
        c.setStrokeColorRGB(*BLUE); c.line(gx0, Y(v), gx0 + gw, Y(v)); v += ygrid
    c.setStrokeColorRGB(*DARK); c.setLineWidth(1.3); c.line(gx0, gyb, gx0 + gw + 4, gyb); c.line(gx0, gyb, gx0, gyb + gh + 4)
    if BLANK: return
    c.setFillColorRGB(*INK)
    for v in xlabels: num(c, v, X(v), gyb - 12, 10)
    v = yr[0]
    while v <= yr[1] + 1e-6:
        num(c, int(v), gx0 - 4, Y(v) - 3.5, 10, 'r'); v += ystep
    img, w, h = label_img(xt, 11.5); c.drawImage(img, gx0 + gw / 2 - w / 2, gyb - 30, w, h, mask='auto')
    img, w, h = label_img(yt, 11.5, rotate=True); c.drawImage(img, x0 - 4, gyb + gh / 2 - h / 2, w, h, mask='auto')
BLANK = True   # students write the scale and axis titles themselves
CHARTS = {  # page: (xr, xstep, xgrid, xlabels, yr, ystep, ygrid, x title, y title)
    24: ((10, 60), 10, 5, [15, 25, 35, 45, 55], (0, 10), 2, 1, 'مركز الفئة', 'عدد الدول'),
    25: ((10, 35), 5, 2.5, [10, 15, 20, 25, 30, 35], (0, 14), 2, 1, 'الزمن بالدقائق', 'عدد المتعلّمين'),
    30: ((60, 100), 10, 5, [60, 70, 80, 90, 100], (0, 36), 4, 2, 'أسعار الأسهم بالدولار', 'عدد الشركات'),
}
GRID_R = {}   # all exercises use the same ±7 grid (teacher's choice)
def boxplot(c, ph, x0, x1, top, lo, hi, five, title):
    """Large, clear box-and-whisker plot over a number line lo..hi; top = pdfplumber y of the title."""
    u = (x1 - x0) / (hi - lo); X = lambda v: x0 + (v - lo) * u; Y = lambda t: ph - t
    img, w, h = label_img(title, 13); c.drawImage(img, (x0 + x1) / 2 - w / 2, Y(top + 16), w, h, mask='auto')
    mn, q1, md, q3, mx = five; yb0, yb1 = top + 38, top + 66; ym = (yb0 + yb1) / 2
    c.setFillColorRGB(*INK)
    for v in five: num(c, v, X(v), Y(top + 34), 12)
    c.setStrokeColorRGB(0.12, 0.25, 0.55); c.setLineWidth(1.6)
    c.line(X(mn), Y(ym), X(q1), Y(ym)); c.line(X(q3), Y(ym), X(mx), Y(ym))
    for v in (mn, mx): c.line(X(v), Y(yb0 + 8), X(v), Y(yb1 - 8))
    c.setFillColorRGB(0.74, 0.85, 0.95); c.rect(X(q1), Y(yb1), X(q3) - X(q1), yb1 - yb0, stroke=1, fill=1)
    c.setLineWidth(2.4); c.line(X(md), Y(yb0), X(md), Y(yb1))
    ya = top + 80
    c.setStrokeColorRGB(*DARK); c.setLineWidth(1.2); c.line(X(lo), Y(ya), X(hi), Y(ya))
    c.setFillColorRGB(*INK)
    for v in range(lo, hi + 1):
        c.line(X(v), Y(ya - 4), X(v), Y(ya + 4)); num(c, v, X(v), Y(ya + 15), 11.5)
def text_bottom(pg, cb, gs):
    ch = [c for c in pg.chars if cb[1] < c['top'] < cb[3] and not any(g['x0'] - 15 < c['x0'] < g['x1'] + 15 and g['top'] - 15 < c['top'] < g['bottom'] + 15 for g in gs)]
    ln = [r for r in pg.rects + pg.lines if cb[1] < r['top'] < cb[3] and r['bottom'] < cb[3] - 2 and r['width'] < 500 and not any(g['x0'] - 15 < r['x0'] < g['x1'] + 15 and g['top'] - 15 < r['top'] < g['bottom'] + 15 for g in gs)]
    return max([c['bottom'] for c in ch] + [r['bottom'] for r in ln])
def run(src, dst):
    pl = pdfplumber.open(src); pdf = pikepdf.open(src)
    # uniform size for all transformation grids
    slots = []
    for pn in (20, 21, 22):
        pg = pl.pages[pn - 1]; gs = grids(pg)
        for k, cb in enumerate(page_cards(pg)):
            tb = text_bottom(pg, cb, gs); slots.append((pn, k + 1, cb, tb))
    S = min(cb[3] - tb - 20 for _, _, cb, tb in slots)
    S = min(S, 250)
    print('grid size', round(S, 1), 'pt =', round(S / 72 * 2.54, 1), 'cm')
    # page 26: replace the small box plot with a big, readable one
    pg = pl.pages[25]; page = pdf.pages[25]; ph = float(pg.height)
    buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(float(pg.width), ph))
    c.setFillColorRGB(1, 1, 1); c.rect(170, ph - 258, 260, 258 - 183, stroke=0, fill=1)
    boxplot(c, ph, 105, 550, 186, 0, 15, (0, 2, 4, 10, 15), 'عدد الزيارات')
    c.save(); buf.seek(0); ov = pikepdf.open(buf); page.add_overlay(ov.pages[0], pikepdf.Rectangle(*[float(v) for v in page.mediabox]))
    for pn in (20, 21, 22, 24, 25, 30):
        pg = pl.pages[pn - 1]; page = pdf.pages[pn - 1]; ph = float(pg.height)
        buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(float(pg.width), ph))
        if pn in (20, 21, 22):
            for g in grids(pg):
                c.setFillColorRGB(1, 1, 1); c.rect(g['x0'] - 14, ph - g['bottom'] - 14, g['x1'] - g['x0'] + 28, g['bottom'] - g['top'] + 28, stroke=0, fill=1)
            for p_, k, cb, tb in slots:
                if p_ != pn: continue
                top = tb + (cb[3] - tb - S) / 2; x0 = cb[0] + 16   # grid on the left
                R = GRID_R.get((pn, k), 7)
                coord_grid(c, ph, x0, top, S, R, 1 if R <= 7 else 2)
        else:
            cb = page_cards(pg)[0]; tb = text_bottom(pg, cb, [])
            W, H = 330, min(420, cb[3] - tb - 50)
            chart(c, ph, 34, tb + 30, W, H, *CHARTS[pn])
        c.save(); buf.seek(0); ov = pikepdf.open(buf)
        page.add_overlay(ov.pages[0], pikepdf.Rectangle(*[float(v) for v in page.mediabox]))
    pdf.save(dst)
if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2])
