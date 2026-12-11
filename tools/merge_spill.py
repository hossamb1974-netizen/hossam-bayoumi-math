# Pull "spill-over" answer pages back onto the page where the answer starts:
# the body of page N and the continuation on page N+1 are scaled together (only as much as needed)
# so the whole answer fits on page N; page N+1 is then removed and footer page numbers are renumbered.
import sys, io, pdfplumber, pikepdf
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont('DVB', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
BODY_TOP, BODY_BOT, GAP = 112.0, 795.0, 8.0
def body_bbox(pg):
    band = ''.join(c['text'] for c in pg.chars if 85 < c['top'] < 112)
    top = BODY_TOP if 'نمو' in band or 'ذج' in band or len(band) > 20 else 70.0   # page without the exam title line
    objs = [o for o in pg.chars + pg.lines + pg.rects + pg.curves + pg.images
            if o['top'] > top and o['bottom'] < BODY_BOT and o.get('width', 1) < 540]
    return min(o['top'] for o in objs), max(o['bottom'] for o in objs)
def run(src, dst, pairs):
    pl = pdfplumber.open(src); pdf = pikepdf.open(src)
    for n in sorted(pairs, reverse=True):          # n = page that keeps the answer, n+1 = spill page
        pn, pm = pl.pages[n - 1], pl.pages[n]
        ph = float(pn.height); pw = float(pn.width)
        nt, nb = body_bbox(pn); mt, mb = body_bbox(pm)
        need = (nb - BODY_TOP) + GAP + (mb - mt + 2)
        s = min(1.0, (BODY_BOT - 4 - BODY_TOP) / need)
        P = pdf.pages[n - 1]; M = pdf.pages[n]
        def form(pg):   # independent copy of a page as a Form XObject
            pg.contents_coalesce()
            return pdf.make_indirect(pikepdf.Stream(pdf, pg.obj.Contents.read_bytes(), Type=pikepdf.Name.XObject, Subtype=pikepdf.Name.Form,
                                                    BBox=pg.mediabox, Resources=pg.obj.Resources))
        FN = form(P); FM = form(M)
        # fresh resources: only the two forms (the forms keep the pages' own resources -> no self reference)
        P.obj['/Resources'] = pikepdf.Dictionary(XObject=pikepdf.Dictionary(MgN=FN, MgM=FM))
        ax, ay = pw, ph - BODY_TOP                                  # scale anchor: top-right of the body
        ops = []
        # header and footer of page N unchanged
        ops.append(f'q 0 {ph-BODY_TOP:.2f} {pw:.2f} {BODY_TOP:.2f} re W n /MgN Do Q')
        ops.append(f'q 0 0 {pw:.2f} {ph-BODY_BOT:.2f} re W n /MgN Do Q')
        # body of page N, scaled about the anchor
        ops.append(f'q {s:.5f} 0 0 {s:.5f} {ax-s*ax:.3f} {ay-s*ay:.3f} cm 0 {ph-BODY_BOT:.2f} {pw:.2f} {BODY_BOT-BODY_TOP:.2f} re W n /MgN Do Q')
        # continuation from page N+1: its top (mt) goes just under N's content, same scale
        new_top = BODY_TOP + s * (nb - BODY_TOP) + GAP * s
        # point (x, mt-1) in M must land at (anchor-x scaled, new_top): y_pdf = ph - new_top
        ty = (ph - new_top) - s * (ph - (mt - 1)); tx = ax - s * ax
        ops.append(f'q {s:.5f} 0 0 {s:.5f} {tx:.3f} {ty:.3f} cm 0 {ph-(mb+2):.2f} {pw:.2f} {mb+2-(mt-1):.2f} re W n /MgM Do Q')
        P.obj['/Contents'] = pdf.make_stream(('\n'.join(ops)).encode())
        del pdf.pages[n]
        print(f'page {n}+{n+1}: scale {s:.3f}')
    if __import__("os").environ.get("NORENUM"): pdf.save(dst); return
    # renumber footers
    for i, page in enumerate(pdf.pages):
        if i == 0: continue
        mb = [float(v) for v in page.mediabox]; ph = mb[3] - mb[1]
        buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(mb[2] - mb[0], ph))
        c.setFillColorRGB(1, 1, 1); c.rect(283, ph - 815.5, 30, 11.5, stroke=0, fill=1)
        c.setFillColorRGB(0.2392, 0.102, 0.1412); c.setFont('DVB', 9)
        c.drawCentredString(297.9, ph - 804.3 - 8.0, str(i + 1))
        c.save(); buf.seek(0); ov = pikepdf.open(buf)
        page.add_overlay(ov.pages[0], pikepdf.Rectangle(*mb))
    pdf.save(dst)
if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(',')])
