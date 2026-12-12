# Replace the year 2025 by 2027 in the cover pill and page footers (٢٠٢٥/٢٠٢٦ -> ٢٠٢٧/٢٠٢٦).
# Only glyphs drawn in the booklet's own ElMessiri font on the cover top band or in the footer band are touched,
# so the original exam headers (their real year) stay as they are.
import sys, io, pdfplumber, pikepdf, pypdfium2 as pdfium
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os
import numpy as np
from fontTools.ttLib import TTFont as FT
_F = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ElMessiri-Bold.ttf')
pdfmetrics.registerFont(TTFont('EM', _F))
_ft = FT(_F); _gs = _ft.getGlyphSet(); _u = _ft['head'].unitsPerEm
from fontTools.pens.boundsPen import BoundsPen
def _bb(n):
    p = BoundsPen(_gs); _gs[n].draw(p); return [v / _u for v in p.bounds]
_b5 = _bb('uni0665'); B7 = _bb('uni0667'); H5 = _b5[3] - _b5[1]

def run(path):
    pl = pdfplumber.open(path); doc = pdfium.PdfDocument(path)
    pdf = pikepdf.open(path, allow_overwriting_input=True); n = 0
    p1 = pl.pages[1]; ref = [(c['size'], c['top'], c['x0']) for c in p1.chars if c['text'] == '٥' and 'ElMessiri' in c['fontname'] and c['top'] > p1.height - 30]
    ref = ref[0] if ref else None
    for i, pg in enumerate(pl.pages):
        ph = pg.height
        cs = [c for c in pg.chars if 'ElMessiri' in c['fontname'] and 0 < c['x0'] < pg.width and 1 < c['top'] < ph and (c['top'] > ph - 30 or (i == 0 and c['top'] < 80))]
        hits = []
        for k, c in enumerate(cs):
            if c['text'] != '٥': continue
            prev = ''.join(dict(((round(x['x0']), x['text']), x['text']) for x in sorted([x for x in cs if abs(x['top'] - c['top']) < 1 and abs(x['size'] - c['size']) < 0.05 and c['x0'] - 20 < x['x1'] <= c['x0'] + 0.5], key=lambda x: x['x0'])).values())
            if i > 0 and ref and not (abs(c['size'] - ref[0]) < 0.05 and abs(c['top'] - ref[1]) < 1 and abs(c['x0'] - ref[2]) < 1): continue
            if prev.endswith('٢٠٢') and not any(abs(h['x0'] - c['x0']) < 0.5 and abs(h['top'] - c['top']) < 0.5 for h in hits): hits.append(c)
        if not hits: pg.close(); continue
        S = 4
        buf = io.BytesIO(); W, H = float(pg.width), float(ph); cv = canvas.Canvas(buf, pagesize=(W, H))
        done = []
        for c in hits:
            dp = doc[i]; Wp, Hp = dp.get_size(); R = 8
            L0, L1, T0, T1 = c['x0'] - 8, c['x1'] + 0.8, c['top'] - 2.2, c['bottom']
            im = dp.render(scale=R, crop=(L0, Hp - T1, Wp - L1, T0)).to_pil().convert('RGB')
            bg = max(im.getcolors(1 << 20), key=lambda t: t[0])[1]
            A = np.array(im).astype(int); M = abs(A - np.array(bg)).sum(2) > 120; ink = M.any(0)
            runs = []; st = None
            for x, v in enumerate(list(ink) + [False]):
                if v and st is None: st = x
                if not v and st is not None: runs.append((st, x)); st = None
            runs = [r for r in runs if r[1] - r[0] > R * 1.5]
            if not runs: continue
            r0, r1 = runs[-1]; rows = np.where(M[:, r0:r1].any(1))[0]
            gx0, gx1 = L0 + r0 / R, L0 + r1 / R; gt, gb = T0 + rows[0] / R, T0 + (rows[-1] + 1) / R
            if abs(gx1 - c['x1']) > 3 or any(abs(gx0 - d0) < 1.5 and abs(gt - t0) < 3 for d0, t0 in done): continue
            done.append((gx0, gt))
            cv.setFillColorRGB(*[v / 255 for v in bg])
            cv.rect(gx0 - 0.45, H - gb - 0.45, gx1 - gx0 + 0.9, gb - gt + 0.9, stroke=0, fill=1)
            col = [v / 255 for v in im.getpixel((int(r0 + (r1 - r0) / 2), int(rows[-1] - 1)))]
            # fit ٧ to the height of the removed ٥ and stand it on the same baseline
            size = (gb - gt) / H5
            x = (gx0 + gx1) / 2 - (B7[0] + B7[2]) / 2 * size
            cv.setFillColorRGB(*col[:3]); cv.setFont('EM', size)
            cv.drawString(x, H - gb - _b5[1] * size, '٧')
            n += 1
        cv.save(); buf.seek(0); ov = pikepdf.open(buf)
        page = pdf.pages[i]; op = ov.pages[0]
        data = op.obj.Contents.read_bytes() if not isinstance(op.obj.Contents, pikepdf.Array) else b''.join(x.read_bytes() for x in op.obj.Contents)
        res = page.obj.Resources
        if '/Font' not in res: res.Font = pikepdf.Dictionary()
        for k, v in op.obj.Resources.Font.items():
            nk = '/FY' + k[1:].replace('+', 'p')
            res.Font[nk] = pdf.copy_foreign(v)
            data = data.replace((k + ' ').encode(), (nk + ' ').encode())
        page.contents_add(pdf.make_stream(b'q\n' + data + b'\nQ\n'), prepend=False); pg.close()
    pdf.save(path); return n

if __name__ == '__main__':
    for f in sys.argv[1:]: print(run(f), os.path.basename(f))
