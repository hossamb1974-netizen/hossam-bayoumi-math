# Replace the footer Telegram QR (secondary channel) with the middle-stage channel QR + link.
import sys, io, qrcode, pikepdf
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
OLD, NEW = 'https://t.me/hossambayoumi199', 'https://t.me/hossamb1974'
def run(src, dst, box=(17.0, 799.5, 56.8, 839.2)):
    pdf = pikepdf.open(src)
    for page in pdf.pages:
        mb = [float(v) for v in page.mediabox]; pw, ph = mb[2] - mb[0], mb[3] - mb[1]
        # only pages whose footer already carries the Telegram link (the cover has none)
        if not any(a.get('/A') is not None and str(a.A.get('/URI', '')) in (OLD, NEW) and float(a.Rect[1]) < 60 for a in (page.obj.get('/Annots') or [])): continue
        x0, t, x1, b = box; W = x1 - x0; y = ph - b
        buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(pw, ph))
        c.setFillColor(HexColor('#ffffff')); c.rect(x0 - .5, y - .5, W + 1, W + 1, stroke=0, fill=1)
        q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0); q.add_data(NEW); q.make(fit=True)
        m = q.get_matrix(); n = len(m); cell = W / n
        c.setFillColor(HexColor('#000000'))
        for r, row in enumerate(m):
            for k, v in enumerate(row):
                if v: c.rect(x0 + k * cell, y + (n - 1 - r) * cell, cell + .02, cell + .02, stroke=0, fill=1)
        c.save(); buf.seek(0); ov = pikepdf.open(buf)
        page.add_overlay(ov.pages[0], pikepdf.Rectangle(*mb))
        for a in page.obj.get('/Annots') or []:
            act = a.get('/A')
            if act is not None and str(act.get('/URI', '')) == OLD: act.URI = pikepdf.String(NEW)
    pdf.save(dst, compress_streams=True)
if __name__ == '__main__': run(sys.argv[1], sys.argv[2])
