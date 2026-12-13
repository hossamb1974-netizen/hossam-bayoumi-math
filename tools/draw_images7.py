# Grade 7 full past exams (answers): draw the image triangle of each translation / reflection question on its grid.
import sys, io, os, pikepdf
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
H = os.path.dirname(os.path.abspath(__file__))
AR = ImageFont.truetype(os.path.join(H, 'NotoNaskhArabic-Bold.ttf'), 120, layout_engine=ImageFont.Layout.RAQM)
PR = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 110)
ORANGE = (0.90, 0.45, 0.10)
# page: (origin x, origin y (top-based), unit, [(label, x, y), ...])
JOBS = {
    3:  (152.88, 497.88, 19.8,  [('ع', 0, -1), ('ل', -2, -3), ('م', -4, -2)]),
    9:  (142.0, 627.5, 21.75,   [('م', -2, -1), ('ل', 0, -4), ('ع', 3, -3)]),
    17: (152.88, 644.38, 19.8,  [('ع', 0, 0), ('ل', -1, -2), ('م', -4, -1)]),
    25: (152.88, 365.38, 19.8,  [('أ', 1, -1), ('ب', 2, -4), ('ج', 4, 0)]),
    32: (153.0, 517.25, 14.75,  [('س', -1, -1), ('ص', -3, 4), ('ع', -5, 1)]),
    38: (152.88, 506.38, 19.8,  [('ع', 0, 0), ('ل', -1, -2), ('م', -4, -1)]),
    46: (152.88, 365.38, 19.8,  [('س', -4, -2), ('ص', 4, -4), ('ع', 1, -2)]),
}
def label_png(letter):
    W, Hh = 320, 220
    im = Image.new('RGBA', (W, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    col = tuple(int(c * 255) for c in ORANGE) + (255,)
    l, t, r, b = AR.getbbox(letter, direction='rtl', language='ar')
    d.text((150 - r, 40 - t), letter, font=AR, fill=col, direction='rtl', language='ar')
    d.text((150 + 4, 10), '′', font=PR, fill=col)
    im = im.crop(im.getbbox())
    b = io.BytesIO(); im.save(b, 'PNG'); return ImageReader(io.BytesIO(b.getvalue())), im.width, im.height
def run(path):
    pdf = pikepdf.open(path, allow_overwriting_input=True)
    for pn, (ox, oy, u, pts) in JOBS.items():
        page = pdf.pages[pn - 1]; mb = [float(v) for v in page.mediabox]; pw, ph = mb[2] - mb[0], mb[3] - mb[1]
        P = [(ox + x * u, ph - (oy - y * u)) for _, x, y in pts]
        buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(pw, ph))
        c.setStrokeColorRGB(*ORANGE); c.setFillColorRGB(*ORANGE); c.setLineWidth(1.3); c.setDash(3.2, 2.2)
        pth = c.beginPath(); pth.moveTo(*P[0]); pth.lineTo(*P[1]); pth.lineTo(*P[2]); pth.close(); c.drawPath(pth, stroke=1, fill=0)
        c.setDash()
        cx = sum(p[0] for p in P) / 3; cy = sum(p[1] for p in P) / 3
        lh = u * 0.5
        for (lab, _, _), (x, y) in zip(pts, P):
            c.circle(x, y, max(1.6, u * 0.1), stroke=0, fill=1)
            img, w, h = label_png(lab); lw = lh * w / h
            dx, dy = x - cx, y - cy; n = max((dx * dx + dy * dy) ** .5, 1e-6)
            lx = x + dx / n * u * 0.55 - lw / 2; ly = y + dy / n * u * 0.55 - lh / 2
            c.drawImage(img, lx, ly, lw, lh, mask='auto')
        c.save(); buf.seek(0); ov = pikepdf.open(buf)
        page.add_overlay(ov.pages[0], pikepdf.Rectangle(*mb))
    pdf.save(path)
if __name__ == '__main__':
    for f in sys.argv[1:]: run(f); print('ok', os.path.basename(f))
