# Remove one question part (the band between two dotted separators) from a page and pull the rest up;
# optionally rewrite the question total, e.g. "( ١٢ درجة )" -> "( ٧ درجات )".
import sys, io, os, pdfplumber, pikepdf
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
TTF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'NotoNaskhArabic-Bold.ttf')
BODY_BOT = 795.0
def run(path, page, s1, s2, total=None):
    pl = pdfplumber.open(path); pg = pl.pages[page - 1]; ph = float(pg.height); pw = float(pg.width)
    # total marks box "( .. )" on the question title line
    # the question title line: the line above s1 (closest) that holds the digits ١٢ between parentheses
    ones = [c for c in pg.chars if c['text'] == '١' and c['top'] < s1 and any(d['text'] == '٢' and abs(d['top'] - c['top']) < 2 and -1 <= d['x0'] - c['x1'] < 4 for d in pg.chars)]
    tl = max(ones, key=lambda c: c['top'])['top'] if ones else -99
    paren = [c for c in pg.chars if c['text'] in '()' and abs(c['top'] - tl) < 7]
    if len(paren) != 2: print('  title parens not found', len(paren)); paren = []
    pdf = pikepdf.open(path, allow_overwriting_input=True); P = pdf.pages[page - 1]
    P.contents_coalesce()
    F = pdf.make_indirect(pikepdf.Stream(pdf, P.obj.Contents.read_bytes(), Type=pikepdf.Name.XObject, Subtype=pikepdf.Name.Form,
                                         BBox=P.mediabox, Resources=P.obj.Resources))
    d = s2 - s1
    ops = [f'q 0 {ph-s1-1.5:.2f} {pw:.2f} {s1+1.5:.2f} re W n /RbF Do Q',                       # everything above (incl. 1st separator)
           f'q 1 0 0 1 0 {d:.2f} cm 0 {ph-BODY_BOT:.2f} {pw:.2f} {BODY_BOT-s2-1.5:.2f} re W n /RbF Do Q',   # below 2nd separator, moved up
           f'q 0 0 {pw:.2f} {ph-BODY_BOT:.2f} re W n /RbF Do Q']                                  # footer
    P.obj['/Contents'] = pdf.make_stream('\n'.join(ops).encode())
    P.obj['/Resources'] = pikepdf.Dictionary(XObject=pikepdf.Dictionary(RbF=F))
    if total and len(paren) == 2:
        pl_, pr_ = sorted(paren, key=lambda c: c['x0'])
        x0 = pl_['x1'] + .6; x1 = pr_['x0'] - .6; top = min(c['top'] for c in paren) + 2; bot = max(c['bottom'] for c in paren) - 1   # inside the parentheses only
        size = paren[0]['size']; S = 8
        f = ImageFont.truetype(TTF, int(size * S), layout_engine=ImageFont.Layout.RAQM)
        l, t, r, b = f.getbbox(total, direction='rtl', language='ar'); asc, desc = f.getmetrics()
        im = Image.new('RGBA', (r - l + 8, asc + desc + 8), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((4 - l, 4), total, font=f, fill=(0, 0, 0, 255), direction='rtl', language='ar')
        bio = io.BytesIO(); im.save(bio, 'PNG'); w, h = im.width / S, im.height / S
        buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(pw, ph))
        c.setFillColorRGB(1, 1, 1); c.rect(x0 - 2, ph - bot - 3, x1 - x0 + 4, bot - top + 5, stroke=0, fill=1)
        base = ph - (paren[0]['matrix'][5] if False else 0)
        c.drawImage(ImageReader(io.BytesIO(bio.getvalue())), (x0 + x1) / 2 - w / 2, ph - top - h + 5.5, w, h, mask='auto')
        c.save(); buf.seek(0); ov = pikepdf.open(buf); P.add_overlay(ov.pages[0], pikepdf.Rectangle(*[float(v) for v in P.mediabox]))
    pdf.save(path); print('ok', os.path.basename(path), 'page', page)
if __name__ == '__main__':
    run(sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5] if len(sys.argv) > 5 else None)
