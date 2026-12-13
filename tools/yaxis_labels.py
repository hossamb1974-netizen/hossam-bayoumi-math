# Move the number labels of the y-axis (ص) a little to the left of the axis on coordinate grids,
# so the axis line no longer runs through them. Works on the text positions themselves (Tm operators).
import sys, pikepdf, pdfplumber, pypdfium2 as pdfium, numpy as np
GAP = 4.0   # space between a label's right edge and the axis
DIG = set('٠١٢٣٤٥٦٧٨٩-−')
def axes(doc, i, S=4):
    """x of thick vertical lines (axes) that cross a ruled grid on this page"""
    im = np.array(doc[i].render(scale=S).to_pil().convert('L')); H, W = im.shape
    col = (im[:, : W * 3 // 5] < 120)
    runs = []
    for x in range(col.shape[1]):
        c = col[:, x]
        # longest vertical dark run
        d = np.diff(np.concatenate([[0], c.astype(int), [0]])); st = np.where(d == 1)[0]; en = np.where(d == -1)[0]
        if len(st) and (en - st).max() > 90 * S:
            runs.append((x, st[0] / S, en[-1] / S))
    out = []
    for r in runs:
        if out and r[0] - out[-1][-1][0] <= 2: out[-1].append(r)
        else: out.append([r])
    return [(sum(r[0] for r in g) / len(g) / S, min(r[1] for r in g), max(r[2] for r in g)) for g in out if len(g) >= 3]
EXTRA = {}
def mul(a, b):
    return [a[0]*b[0]+a[1]*b[2], a[0]*b[1]+a[1]*b[3], a[2]*b[0]+a[3]*b[2], a[2]*b[1]+a[3]*b[3], a[4]*b[0]+a[5]*b[2]+b[4], a[4]*b[1]+a[5]*b[3]+b[5]]
def run(path, pages):
    doc = pdfium.PdfDocument(path); pl = pdfplumber.open(path)
    pdf = pikepdf.open(path, allow_overwriting_input=True); total = 0
    for pn in pages:
        i = pn - 1; ax = axes(doc, i) + [(x, 0, 2000) for x in EXTRA.get(pn, [])]
        pg = pl.pages[i]; ph = float(pg.height)
        # label groups on the axis: digits (and their minus sign) whose box touches the axis line
        moves = {}   # (round x, round baseline) -> dx
        for a, ya, yb in ax:
            cs = [c for c in pg.chars if c['text'] in DIG and c['size'] < 10 and c['x0'] - 7 < a < c['x1'] + 7 and ya - 4 < c['top'] < yb + 4 and c['top'] < ph - 40]
            rows = {}
            for c in cs: rows.setdefault(round(c['matrix'][5], 1), []).append(c)
            good = {b: g for b, g in rows.items() if min(c['x0'] for c in g) - 0.5 < a < max(c['x1'] for c in g) + 0.5}
            if len(good) < 4: continue                              # a real axis carries a column of labels
            for base, g in good.items():
                x0 = min(c['x0'] for c in g); x1 = max(c['x1'] for c in g)
                if not (x0 - 0.5 < a < x1 + 0.5): continue          # not crossing the axis
                dx = (a - GAP) - x1
                for c in g: moves[(round(c['matrix'][4], 1), base)] = dx
        if not moves: print(pn, 'no labels'); continue
        page = pdf.pages[i]; ops = pikepdf.parse_content_stream(page)
        ctm = [1, 0, 0, 1, 0, 0]; stack = []; n = 0; new = []
        for o in ops:
            op = str(o.operator); args = list(o.operands)
            if op == 'q': stack.append(ctm[:])
            elif op == 'Q': ctm = stack.pop() if stack else ctm
            elif op == 'cm': ctm = mul([float(v) for v in args], ctm)
            elif op == 'Tm':
                m = [float(v) for v in args]; t = mul(m, ctm); key = (round(t[4], 1), round(t[5], 1))
                hit = next((dx for (kx, ky), dx in moves.items() if abs(kx - key[0]) < 0.3 and abs(ky - key[1]) < 0.3), None)
                if hit is not None:
                    args[4] = m[4] + hit / ctm[0]; n += 1
            new.append(pikepdf.ContentStreamInstruction(args, o.operator))
        page.obj.Contents = pdf.make_stream(pikepdf.unparse_content_stream(new))
        print(pn, 'axes', [round(a[0], 1) for a in ax], 'moved', n, 'of', len(moves)); total += n
    pdf.save(path); return total
if __name__ == '__main__':
    path = sys.argv[1]; pages = [int(x) for x in sys.argv[2].split(',')]
    for a in sys.argv[3:]: pn, x = a.split(':'); EXTRA.setdefault(int(pn), []).append(float(x))
    run(path, pages)
