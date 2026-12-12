# Enlarge the objective-items pages to fill the page: the body is cut into horizontal bands (rows of ink),
# scaled up as far as the width/height allow, and the leftover height is shared out as extra spacing.
import sys, numpy as np, pikepdf, pypdfium2 as pdfium
TOP, BOT, XL, XR = 114.0, 792.0, 22.0, 573.0
def bands_of(doc, i, sc=3):
    im = np.array(doc[i].render(scale=sc).to_pil().convert('L'))
    ink = im[int(TOP * sc):int(BOT * sc), int(10 * sc):int(585 * sc)] < 200
    rows = ink.any(1); cols = np.where(ink.any(0))[0]
    x0, x1 = 10 + cols.min() / sc, 10 + cols.max() / sc
    bands, start, gap = [], None, 0
    for y, r in enumerate(rows):
        if r:
            if start is None: start = y
            gap = 0; end = y
        elif start is not None:
            gap += 1
            if gap > 3 * sc: bands.append((TOP + start / sc, TOP + end / sc)); start = None
    if start is not None: bands.append((TOP + start / sc, TOP + end / sc))
    return x0, x1, bands
def run(src, dst, pages):
    doc = pdfium.PdfDocument(src); pdf = pikepdf.open(src)
    for n in pages:
        x0, x1, bands = bands_of(doc, n - 1)
        P = pdf.pages[n - 1]; mb = [float(v) for v in P.mediabox]; pw, ph = mb[2], mb[3]
        P.contents_coalesce()
        F = pdf.make_indirect(pikepdf.Stream(pdf, P.obj.Contents.read_bytes(), Type=pikepdf.Name.XObject, Subtype=pikepdf.Name.Form,
                                             BBox=P.mediabox, Resources=P.obj.Resources))
        cw = x1 - x0; ch = sum(b - a for a, b in bands); ng = len(bands) - 1
        gaps = [bands[k + 1][0] - bands[k][1] for k in range(ng)]
        s = min((XR - XL) / cw, (BOT - TOP - 6) / (ch + sum(gaps)))
        extra = (BOT - TOP - 6) - s * (ch + sum(gaps))
        add = extra / max(ng, 1) if ng else 0
        add = min(add, 28)            # don't spread rows absurdly far apart
        ops = [f'q 0 {ph-TOP:.2f} {pw:.2f} {TOP:.2f} re W n /EnF Do Q', f'q 0 0 {pw:.2f} {ph-BOT-2:.2f} re W n /EnF Do Q']
        y = TOP + 3
        for k, (a, b) in enumerate(bands):
            a2, b2 = a - 1.2, b + 1.2
            # map page point (x1, a2) -> (XR, y) with scale s
            tx = XR - s * x1; ty = (ph - y) - s * (ph - a2)
            ops.append(f'q {s:.5f} 0 0 {s:.5f} {tx:.3f} {ty:.3f} cm {x0-3:.2f} {ph-b2:.2f} {cw+6:.2f} {b2-a2:.2f} re W n /EnF Do Q')
            y += s * (b2 - a2)
            if k < ng: y += s * (gaps[k] - 2.4) + add
        P.obj['/Contents'] = pdf.make_stream('\n'.join(ops).encode())
        P.obj['/Resources'] = pikepdf.Dictionary(XObject=pikepdf.Dictionary(EnF=F))
        print(f'page {n}: scale {s:.3f}, {len(bands)} rows, +{add:.1f}pt spacing')
    pdf.save(dst)
if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(',')])
