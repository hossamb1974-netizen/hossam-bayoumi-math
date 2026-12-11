# Removes the pre-drawn shapes/labels from coordinate grids in a question PDF by
# painting a white box over each grid and redrawing a clean grid (lines, axes, tick numbers, س/ص).
import sys, io, glob, pdfplumber, pikepdf
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
FONT = __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'ElMessiri-Bold.ttf')
pdfmetrics.registerFont(TTFont('Zain', FONT))
pdfmetrics.registerFont(TTFont('DejaVu', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
BLUE = (0.7882, 0.8275, 0.8784); DARK = (0.1333, 0.1333, 0.1333)
def close(c, ref): return c and len(c) == 3 and all(abs(a - b) < .01 for a, b in zip(c, ref))
def grids(pg):
    bl = [l for l in pg.lines if close(l['stroking_color'], BLUE)]
    vs = sorted([l for l in bl if abs(l['x0'] - l['x1']) < .1], key=lambda l: (l['top'], l['x0']))
    out = []
    for l in vs:
        g = next((g for g in out if abs(g['top'] - l['top']) < 1), None)
        if not g: g = dict(top=l['top'], bottom=l['bottom'], lines=[]); out.append(g)
        g['lines'].append(l)
    for g in out:
        g['x0'] = min(l['x0'] for l in g['lines']); g['x1'] = max(l['x0'] for l in g['lines'])
        g['lines'] += [l for l in bl if abs(l['top'] - l['bottom']) < .1 and g['top'] - 1 <= l['top'] <= g['bottom'] + 1]
        g['axes'] = [l for l in pg.lines if close(l['stroking_color'], DARK) and g['top'] - 1 <= l['top'] <= g['bottom'] + 1 and g['x0'] - 1 <= l['x0'] <= g['x1'] + 1]
        g['chars'] = [c for c in pg.chars if close(c['non_stroking_color'], (0.2, 0.2, 0.2)) and g['top'] - 8 <= c['top'] <= g['bottom'] + 8 and g['x0'] - 8 <= c['x0'] <= g['x1'] + 8]
    return out
def run(src, dst, pages):
    pl = pdfplumber.open(src); pdf = pikepdf.open(src)
    for i in pages:
        pg = pl.pages[i]; page = pdf.pages[i]; ph = float(pg.height)
        buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(float(pg.width), ph))
        for g in grids(pg):
            m = 14
            c.setFillColorRGB(1, 1, 1); c.rect(g['x0'] - m, ph - g['bottom'] - m, g['x1'] - g['x0'] + 2 * m, g['bottom'] - g['top'] + 2 * m, stroke=0, fill=1)
            c.setStrokeColorRGB(*BLUE); c.setLineWidth(.5)
            for l in g['lines']: c.line(l['x0'], ph - l['top'], l['x1'], ph - l['bottom'])
            c.setStrokeColorRGB(*DARK); c.setLineWidth(.9)
            for l in g['axes']: c.line(l['x0'], ph - l['top'], l['x1'], ph - l['bottom'])
            c.setFillColorRGB(.2, .2, .2)
            for ch in g['chars']:
                e, f = ch['matrix'][4], ch['matrix'][5]
                c.setFont('DejaVu' if ch['text'] in '-−' else 'Zain', ch['size']); c.drawString(e, f, ch['text'])
        c.save(); buf.seek(0); ov = pikepdf.open(buf)
        mb = [float(v) for v in page.mediabox]
        page.add_overlay(ov.pages[0], pikepdf.Rectangle(*mb))
        print('page', i + 1, 'grids', len(grids(pg)))
    pdf.save(dst)
if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2], [int(p) - 1 for p in sys.argv[3].split(',')])
