# Add the middle-stage Telegram + YouTube QR codes to a cover that has none, and a small Telegram QR (with link) in every page footer.
import sys, io, os, qrcode, pikepdf
from PIL import Image, ImageDraw
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
TG = 'https://t.me/hossamb1974'; YT = 'https://youtube.com/channel/UCHs62lUTmt395pqfF-LHzcw'
GREEN = (79, 138, 63)
def qr_img(url, color, logo=None):
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, border=0, box_size=20); q.add_data(url); q.make()
    im = q.make_image(fill_color=color, back_color='white').convert('RGB')
    if logo:
        W = im.size[0]; r = int(W * .1); c = W // 2; d = ImageDraw.Draw(im)
        d.ellipse([c - r - 10, c - r - 10, c + r + 10, c + r + 10], fill='white')
        if logo == 'tg':
            d.ellipse([c - r, c - r, c + r, c + r], fill=color); s = r / 12
            pts = [(5.4,11.8),(16.7,7.4),(17.5,8.3),(15.6,17.3),(14.6,17.8),(11.7,15.7),(10.3,17.0),(9.7,17.3),(9.9,14.3),(15.3,9.4),(15.0,9.3),(8.3,13.5),(5.4,12.6)]
            d.polygon([(c + (x - 12) * s, c + (y - 12) * s) for x, y in pts], fill='white')
        else:
            d.rounded_rectangle([c - r, c - int(r * .7), c + r, c + int(r * .7)], radius=int(r * .3), fill=(230, 33, 23))
            d.polygon([(c - r * .3, c - r * .4), (c - r * .3, c + r * .4), (c + r * .45, c)], fill='white')
    b = io.BytesIO(); im.save(b, 'PNG'); return ImageReader(io.BytesIO(b.getvalue()))
def link(pdf, page, rect, url):
    a = pdf.make_indirect(pikepdf.Dictionary(Type=pikepdf.Name.Annot, Subtype=pikepdf.Name.Link, Border=[0, 0, 0], Rect=rect,
                                             A=pikepdf.Dictionary(S=pikepdf.Name.URI, URI=pikepdf.String(url))))
    if '/Annots' not in page.obj: page.obj['/Annots'] = pikepdf.Array()
    page.obj.Annots.append(a)
def run(path):
    pdf = pikepdf.open(path, allow_overwriting_input=True)
    tg_small = qr_img(TG, (0, 0, 0))
    for i, P in enumerate(pdf.pages):
        mb = [float(v) for v in P.mediabox]; pw, ph = mb[2], mb[3]
        buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(pw, ph))
        if i == 0:   # two framed QR codes above «إعداد», like the other middle-stage booklets
            for x0, url, col, logo in ((439, TG, GREEN, 'tg'), (313, YT, (0, 0, 0), 'yt')):
                y0 = 547; S = 92
                c.setFillColorRGB(1, 1, 1); c.setStrokeColorRGB(*[v / 255 for v in (GREEN if logo == 'tg' else (20, 20, 20))]); c.setLineWidth(2.2)
                c.roundRect(x0, ph - y0 - S, S, S, 7, stroke=1, fill=1)
                c.drawImage(qr_img(url, col, logo), x0 + 8, ph - y0 - S + 8, S - 16, S - 16)
                cx = x0 + S / 2; cy = ph - y0 + 14
                if logo == 'tg':
                    c.setFillColorRGB(*[v / 255 for v in GREEN]); c.circle(cx, cy, 10, stroke=0, fill=1)
                    c.setFillColorRGB(1, 1, 1); p = c.beginPath(); p.moveTo(cx - 6, cy); p.lineTo(cx + 6, cy + 5); p.lineTo(cx + 3, cy - 6); p.close(); c.drawPath(p, stroke=0, fill=1)
                else:
                    c.setFillColorRGB(0, 0, 0); c.roundRect(cx - 12, cy - 8, 24, 16, 4, stroke=0, fill=1)
                    c.setFillColorRGB(1, 1, 1); p = c.beginPath(); p.moveTo(cx - 4, cy - 5); p.lineTo(cx - 4, cy + 5); p.lineTo(cx + 6, cy); p.close(); c.drawPath(p, stroke=0, fill=1)
                link(pdf, P, [x0, ph - y0 - S, x0 + S, ph - y0], url)
        # footer telegram QR (bottom-left), all pages
        c.drawImage(tg_small, 17, ph - 839.2, 39.8, 39.8)
        link(pdf, P, [17, ph - 839.2, 56.8, ph - 799.4], TG)
        c.save(); buf.seek(0); ov = pikepdf.open(buf); P.add_overlay(ov.pages[0], pikepdf.Rectangle(*mb))
    pdf.save(path)
if __name__ == '__main__':
    for f in sys.argv[1:]: run(f); print('ok', os.path.basename(f))
