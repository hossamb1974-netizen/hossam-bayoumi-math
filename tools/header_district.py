# Rewrite the exam title line on given pages (white-out + redraw in Noto Naskh Arabic Bold), e.g. to add the district.
import sys, io, os, pdfplumber, pikepdf
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
TTF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'NotoNaskhArabic-Bold.ttf')
DJV = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def text_png(text, pt):
    """RTL line; '–' and '/' (missing in Noto Naskh) drawn with DejaVu; the year a/b kept left-to-right."""
    import re
    S = 8; f = ImageFont.truetype(TTF, int(pt * S), layout_engine=ImageFont.Layout.RAQM)
    g = ImageFont.truetype(DJV, int(pt * S * .9))
    asc, desc = f.getmetrics()
    # logical pieces -> visual order right-to-left
    pieces = []
    for tok in re.split(r'( – |[٠-٩]+/[٠-٩]+)', text):
        if not tok: continue
        if tok == ' – ': pieces.append([(' – ', g, 'ltr')])
        elif '/' in tok:
            a, b = tok.split('/'); pieces.append([(a, f, 'ltr'), ('/', g, 'ltr'), (b, f, 'ltr')])   # drawn left-to-right
        else: pieces.append([(tok, f, 'rtl')])
    def w_of(t, font, dr): l, _, r, _ = font.getbbox(t, direction=dr, language='ar') if font is f else font.getbbox(t); return r - l
    W = sum(w_of(*q) for p in pieces for q in p) + 16
    im = Image.new('RGBA', (int(W), asc + desc + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = W - 4
    for p in pieces:                       # right to left
        pw_ = sum(w_of(*q) for q in p); xx = x - pw_
        for t, font, dr in p:              # inside a piece: left to right
            l = (font.getbbox(t, direction=dr, language='ar') if font is f else font.getbbox(t))[0]
            if font is f: d.text((xx - l, 4), t, font=font, fill=(0, 0, 0, 255), direction=dr, language='ar')
            else: d.text((xx - l, 4 + asc - g.getmetrics()[0]), t, font=font, fill=(0, 0, 0, 255))
            xx += w_of(t, font, dr)
        x -= pw_
    bio = io.BytesIO(); im.save(bio, 'PNG')
    return ImageReader(io.BytesIO(bio.getvalue())), im.width / S, im.height / S, (asc + 4) / S
def run(src, dst, jobs):
    """jobs: {page_no: (top_min, top_max, new_text, align)} align 'c' centered or 'r' right-aligned at the old line's right edge"""
    pl = pdfplumber.open(src); pdf = pikepdf.open(src)
    for pn, (t0, t1, text, align) in jobs.items():
        pg = pl.pages[pn - 1]; ph = float(pg.height); pw = float(pg.width)
        cs = [c for c in pg.chars if t0 <= c['top'] <= t1]
        x0 = min(c['x0'] for c in cs); x1 = max(c['x1'] for c in cs); top = min(c['top'] for c in cs); bot = max(c['bottom'] for c in cs)
        base = max(c['matrix'][5] for c in cs if c['text'].strip())   # baseline (pdf y) of the line
        pt = max(c['size'] for c in cs)
        buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(pw, ph))
        c.setFillColorRGB(1, 1, 1); ul = [l['top'] for l in pg.lines + pg.rects if top + 6 < l['top'] < bot + 10 and l['width'] > 300]
        rb = min([bot + 3] + [u - 0.4 for u in ul])                  # never cover the double underline
        c.rect(x0 - 4, ph - rb, x1 - x0 + 8, rb - (top - 5), stroke=0, fill=1)
        img, w, h, asc = text_png(text, pt)
        if w > 540: img, w, h, asc = text_png(text, pt * 540 / w)
        x = (pw - w) / 2 if align == 'c' else x1 + 4 / 8 - w
        c.drawImage(img, x, base - (h - asc), w, h, mask='auto')
        c.save(); buf.seek(0); ov = pikepdf.open(buf)
        pdf.pages[pn - 1].add_overlay(ov.pages[0], pikepdf.Rectangle(*[float(v) for v in pdf.pages[pn - 1].mediabox]))
    pdf.save(dst)
if __name__ == '__main__':
    D = 'منطقة الفروانية التعليمية'; Y = '٢٠٢٥/٢٠٢٦ م'
    q, a, oq, oa = sys.argv[1:5]
    run(q, oq, {2: (126, 141, f'امتحان الفترة الدراسية الأولى للصف السابع لمادة الرياضيات – {D} – للعام الدراسي {Y}', 'c'),
                **{p: (96, 101, f'تابع امتحان الفترة الدراسية الأولى للصف السابع – الرياضيات – {D} – العام الدراسي {Y}', 'r') for p in range(3, 9)}})
    run(a, oa, {2: (126, 139, f'نموذج إجابة امتحان الفترة الدراسية الأولى للصف السابع لمادة الرياضيات – {D} – للعام الدراسي {Y}', 'c'),
                **{p: (96, 101, f'تابع نموذج إجابة امتحان الفترة الدراسية الأولى للصف السابع – الرياضيات – {D} – العام الدراسي {Y}', 'r') for p in range(3, 9)}})
