# Middle-stage booklets: make the cover's Telegram QR (inside its green frame) point to the middle-stage channel.
import sys, io, qrcode, pikepdf
from PIL import Image, ImageDraw
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
NEW = 'https://t.me/hossamb1974'; GREEN = (79, 138, 63)
INNER = (442.0, 549.0, 528.6, 636.6)   # white area inside the green frame (pdfplumber coords)
def qr_png():
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, border=0, box_size=20); q.add_data(NEW); q.make()
    im = q.make_image(fill_color=GREEN, back_color='white').convert('RGB')
    W = im.size[0]; r = int(W * .1); c = W // 2; d = ImageDraw.Draw(im)
    d.ellipse([c - r - 10, c - r - 10, c + r + 10, c + r + 10], fill='white'); d.ellipse([c - r, c - r, c + r, c + r], fill=GREEN)
    s = r / 12; pts = [(5.4,11.8),(16.7,7.4),(17.5,8.3),(15.6,17.3),(14.6,17.8),(11.7,15.7),(10.3,17.0),(9.7,17.3),(9.9,14.3),(15.3,9.4),(15.0,9.3),(8.3,13.5),(5.4,12.6)]
    d.polygon([(c + (x - 12) * s, c + (y - 12) * s) for x, y in pts], fill='white')
    b = io.BytesIO(); im.save(b, 'PNG'); return ImageReader(io.BytesIO(b.getvalue()))
def run(src, dst):
    pdf = pikepdf.open(src); P = pdf.pages[0]
    mb = [float(v) for v in P.mediabox]; pw, ph = mb[2] - mb[0], mb[3] - mb[1]
    x0, t, x1, b = INNER; buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(pw, ph))
    c.setFillColorRGB(1, 1, 1); c.roundRect(x0, ph - b, x1 - x0, b - t, 7, stroke=0, fill=1)
    m = 5; S = min(x1 - x0, b - t) - 2 * m
    c.drawImage(qr_png(), (x0 + x1) / 2 - S / 2, ph - (t + b) / 2 - S / 2, S, S)
    c.save(); buf.seek(0); ov = pikepdf.open(buf); P.add_overlay(ov.pages[0], pikepdf.Rectangle(*mb))
    annot = pdf.make_indirect(pikepdf.Dictionary(Type=pikepdf.Name.Annot, Subtype=pikepdf.Name.Link, Border=[0, 0, 0],
        Rect=[439, ph - 638, 531, ph - 547], A=pikepdf.Dictionary(S=pikepdf.Name.URI, URI=pikepdf.String(NEW))))
    if '/Annots' not in P.obj: P.obj['/Annots'] = pikepdf.Array()
    P.obj.Annots.append(annot)
    pdf.save(dst + '.tmp'); import os; os.replace(dst + '.tmp', dst)
if __name__ == '__main__':
    for f in sys.argv[1:]: run(f, f); print('ok', f.split('/')[-1])
