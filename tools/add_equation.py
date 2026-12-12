# Write the missing equation  ٣ص − ١٠ = −٣٤  after "حل المعادلة التالية :" (Al-Farwaniya exam, page 2).
import sys, io, os, pikepdf
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
H = os.path.dirname(os.path.abspath(__file__))
NOTO = os.path.join(H, 'NotoNaskhArabic-Bold.ttf'); DJV = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def eq_png(pt):
    S = 8; f = ImageFont.truetype(NOTO, int(pt * S), layout_engine=ImageFont.Layout.RAQM); g = ImageFont.truetype(DJV, int(pt * S * .8))
    asc, desc = f.getmetrics()
    m = ImageFont.truetype(os.path.join(H, 'ElMessiri-Bold.ttf'), int(pt * S * 0.92))   # clearer digits
    parts = [('٣٤', m), ('−', g), ('  =  ', g), ('١٠', m), (' − ', g), ('ص', f), ('٣', m)]   # left -> right (visual)
    def bb(t, font): return font.getbbox(t, direction='rtl', language='ar') if font is not g else font.getbbox(t)
    W = sum(bb(t, ft)[2] - bb(t, ft)[0] for t, ft in parts) + 200
    im = Image.new('RGBA', (W, asc + desc + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 4
    for t, ft in parts:
        l, _, r, _ = bb(t, ft)
        if ft is f: d.text((x - l, 4), t, font=ft, fill=(0, 0, 0, 255), direction='rtl', language='ar')
        elif ft is m: d.text((x - l, 4 + asc - m.getmetrics()[0]), t, font=ft, fill=(0, 0, 0, 255), direction='rtl', language='ar')
        else: d.text((x - l, 4 + asc - g.getmetrics()[0] - int(pt * S * .05)), t, font=ft, fill=(0, 0, 0, 255))
        x += r - l + (int(pt * S * .12) if ft is not g else 0)
    bx = im.getbbox(); im = im.crop((0, 0, bx[2] + 6, im.height))
    b = io.BytesIO(); im.save(b, 'PNG'); return ImageReader(io.BytesIO(b.getvalue())), im.width / S, im.height / S, (asc + 4) / S
def run(src, dst, page, colon_x, base_y, pt=15):
    pdf = pikepdf.open(src, allow_overwriting_input=True); P = pdf.pages[page - 1]
    mb = [float(v) for v in P.mediabox]; buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(mb[2], mb[3]))
    img, w, h, asc = eq_png(pt); x1 = colon_x - 10
    c.drawImage(img, x1 - w, base_y - (h - asc), w, h, mask='auto'); c.save(); buf.seek(0)
    ov = pikepdf.open(buf); P.add_overlay(ov.pages[0], pikepdf.Rectangle(*mb)); pdf.save(dst)
if __name__ == '__main__':
    run('/mnt/user-data/uploads/pm7xq-fix.pdf', '/mnt/user-data/uploads/pm7xq-fix.pdf', 2, 407.8, 599.7)
    run('/mnt/user-data/uploads/pm7xa-fix.pdf', '/mnt/user-data/uploads/pm7xa-fix.pdf', 2, 412.6, 604.2)
