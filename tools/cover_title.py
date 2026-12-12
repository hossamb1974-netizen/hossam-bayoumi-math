# Replace the cover's green title pill text (e.g. «المراجعة النهائية») with a new title.
import sys, io, os, pikepdf
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
TTF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ElMessiri-Bold.ttf')
def run(path, title, pill=(130.3, 294.8, 464.8, 330.0), rgb=(25, 135, 84)):
    S = 8; pt = 22
    while True:
        f = ImageFont.truetype(TTF, int(pt * S), layout_engine=ImageFont.Layout.RAQM)
        l, t, r, b = f.getbbox(title, direction='rtl', language='ar')
        if (r - l) / S <= (pill[2] - pill[0]) - 30 or pt <= 12: break
        pt -= .5
    im = Image.new('RGBA', (r - l + 8, b - t + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - l, 4 - t), title, font=f, fill=(255, 255, 255, 255), direction='rtl', language='ar')
    bio = io.BytesIO(); im.save(bio, 'PNG'); img = ImageReader(io.BytesIO(bio.getvalue())); w, h = im.width / S, im.height / S
    pdf = pikepdf.open(path, allow_overwriting_input=True); P = pdf.pages[0]
    mb = [float(v) for v in P.mediabox]; ph = mb[3]; buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(mb[2], ph))
    x0, t0, x1, b0 = pill
    c.setFillColorRGB(*[v / 255 for v in rgb]); c.rect(x0 + 9, ph - b0 + 1.5, x1 - x0 - 18, b0 - t0 - 3, stroke=0, fill=1)
    c.drawImage(img, (x0 + x1) / 2 - w / 2, ph - (t0 + b0) / 2 - h / 2, w, h, mask='auto')
    c.save(); buf.seek(0); ov = pikepdf.open(buf); P.add_overlay(ov.pages[0], pikepdf.Rectangle(*mb)); pdf.save(path)
if __name__ == '__main__':
    title = sys.argv[1]
    for f in sys.argv[2:]: run(f, title); print('ok', os.path.basename(f))
