# Replace the cover sentence of every QR booklet with a note about scanning the codes.
import sys, io, glob, os, pdfplumber, pikepdf
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
TTF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ElMessiri-Bold.ttf')
L1 = 'امسح الكود بجانب كل سؤال أو اضغط عليه لتصحيح حلك ومعرفة الإجابة فوراً'
L2 = 'بالإضافة إلى نماذج الحل للتأكد من حلك والتدرب على الحل الصحيح'
def line_png(text, pt, rgb, maxw):
    S = 8
    while True:
        f = ImageFont.truetype(TTF, int(pt * S), layout_engine=ImageFont.Layout.RAQM)
        l, t, r, b = f.getbbox(text, direction='rtl', language='ar')
        if (r - l) / S <= maxw or pt < 9: break
        pt -= 0.25
    im = Image.new('RGBA', (r - l + 10, int(pt * S * 1.5)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((5 - l, int(pt * S * 0.2)), text, font=f, fill=tuple(int(c * 255) for c in rgb) + (255,), direction='rtl', language='ar')
    b = io.BytesIO(); im.save(b, 'PNG'); return ImageReader(io.BytesIO(b.getvalue())), im.width / S, im.height / S, pt
def run(src, dst):
    pg = pdfplumber.open(src).pages[0]; ph = float(pg.height); pw = float(pg.width)
    cs = [c for c in pg.chars if 380 < c['top'] < 425 and abs(c['size'] - 12.5) < .3]
    rgb = cs[0]['non_stroking_color']; rgb = tuple(rgb)[:3] if len(rgb) >= 3 else (0.1, 0.2, 0.4)
    buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(pw, ph))
    c.setFillColorRGB(1, 1, 1); c.rect(96, ph - 427, pw - 192, 427 - 381, stroke=0, fill=1)
    y = 384
    pt = min(line_png(t, 12.5, rgb, 395)[3] for t in (L1, L2))   # same size for both lines
    for t in (L1, L2):
        img, w, h, _ = line_png(t, pt, rgb, 999)
        c.drawImage(img, pw / 2 - w / 2, ph - y - h, w, h, mask='auto'); y += 21
    c.save(); buf.seek(0); ov = pikepdf.open(buf)
    pdf = pikepdf.open(src); p = pdf.pages[0]
    p.add_overlay(ov.pages[0], pikepdf.Rectangle(*[float(v) for v in p.mediabox]))
    pdf.save(dst, compress_streams=True)
if __name__ == '__main__':
    for f in sys.argv[1:]:
        run(f, os.path.join('/home/claude/QR_final', os.path.basename(f))); print('ok', os.path.basename(f))
