# Fix angle numbers that the source PDFs show reversed (٠٩ -> ٩٠, ٠١٨ -> ١٨٠, ٠٢٧ -> ٢٧٠, ٠٣٦ -> ٣٦٠):
# the digits right of a degree sign are whited out and redrawn in the right order.
import sys, io, os, pdfplumber, pikepdf
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont('NN', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'NotoNaskhArabic-Bold.ttf')))
DIG = '٠١٢٣٤٥٦٧٨٩'
def groups(pg):
    out = []
    for c in pg.chars:
        if c['text'] not in '°∘': continue
        ds = sorted([d for d in pg.chars if d['text'] in DIG and abs(d['top'] - c['top']) < 6 and c['x0'] < d['x0'] < c['x0'] + 26], key=lambda d: d['x0'])
        run = []                                  # contiguous digits right after the degree sign
        for d in ds:
            if run and d['x0'] - run[-1]['x1'] > 2.5: break
            run.append(d)
        if len(run) >= 2 and run[0]['text'] == '٠': out.append(run)
    return out
def run(src, dst):
    pl = pdfplumber.open(src); pdf = pikepdf.open(src, allow_overwriting_input=True); n = 0
    for i, pg in enumerate(pl.pages):
        gs = groups(pg)
        if not gs: continue
        ph = float(pg.height); P = pdf.pages[i]; mb = [float(v) for v in P.mediabox]
        buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(mb[2], ph))
        for run_ in gs:
            txt = ''.join(d['text'] for d in run_); new = txt[1:] + txt[0]        # ٠٩ -> ٩٠ (visual left-to-right)
            x0 = min(d['x0'] for d in run_); x1 = max(d['x1'] for d in run_)
            top = min(d['top'] for d in run_); bot = max(d['bottom'] for d in run_); size = max(d['size'] for d in run_)
            base = run_[0]['matrix'][5]
            c.setFillColorRGB(1, 1, 1); c.rect(x0 - .4, ph - bot - .6, x1 - x0 + .8, bot - top + 1.2, stroke=0, fill=1)
            col = run_[0].get('non_stroking_color') or (0, 0, 0)
            col = tuple(col)[:3] if len(col) >= 3 else (col[0],) * 3
            fs = size
            while pdfmetrics.stringWidth(new, 'NN', fs) > (x1 - x0) + 0.6 and fs > size * .7: fs -= .1   # keep inside the old box
            c.setFillColorRGB(*col); c.setFont('NN', fs)
            w = pdfmetrics.stringWidth(new, 'NN', fs); c.drawString(x1 + .3 - w, base, new); n += 1
        c.save(); buf.seek(0); ov = pikepdf.open(buf); P.add_overlay(ov.pages[0], pikepdf.Rectangle(*mb))
    pdf.save(dst); print(os.path.basename(dst), 'fixed', n)
if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2])
