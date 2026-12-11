# After merge_spill.py: point a past-exam set's answer images at the merged answer PDF
# (old page n -> new page n - number of removed pages before n; removed spill pages are dropped).
import sys, json, glob, os
import pypdfium2 as pdfium
from extract_past import crop_page, OUT
key, newpdf, removed = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(',')]
path = f'{OUT}/{key}.json'; d = json.load(open(path))
doc = pdfium.PdfDocument(glob.glob(newpdf)[0])
for f in glob.glob(f'{OUT}/{key}/*-a*.webp'): os.remove(f)
for u in d['units']:
    pages = [p - sum(1 for r in removed if r < p) for p in u['apages'] if p not in removed]
    u['a'] = []
    for k, p in enumerate(pages):
        rel = f'data/{key}/{u["id"]}-a{k + 1}.webp'
        crop_page(doc, p - 1).save(os.path.join(OUT, '..', rel), 'WEBP', quality=72); u['a'].append(rel)
    if pages != u['apages']: print(u['id'], u['title'], u['apages'], '->', pages)
    u['apages'] = pages
json.dump(d, open(path, 'w'), ensure_ascii=False, indent=0)
