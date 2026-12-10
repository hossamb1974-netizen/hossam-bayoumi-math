# Extracts the final-review booklets (المراجعة النهائية): cards grouped by unit (الوحدة).
import os, re, sys, glob, json
import pdfplumber, pypdfium2 as pdfium
from PIL import Image
from cards import page_cards, text_in
from extract import trim, ink_bottom, rev, todig, SC, U, OUT

SETS = [  # key, subject, grade, questions-pdf prefix, solved-pdf prefix
 ('rg10',  'رياضيات', 'الصف العاشر',     '877916dd', 'e8293a9e'),
 ('rg10p', 'رياضيات', 'العاشر · مسارات', '467cfff9', 'e185b037'),
 ('rg11s', 'رياضيات', 'الحادي عشر علمي', 'a426bbfb', 'd99c6950'),
 ('rg11a', 'إحصاء',   'الحادي عشر أدبي', '4b0bfc32', '8210cf9d'),
 ('rg12s', 'رياضيات', 'الثاني عشر علمي', '8ebacdb5', 'df5cf9be'),
 ('rg12a', 'إحصاء',   'الثاني عشر أدبي', '0416060d', '524fabd8'),
]
def fix(t):
    t = rev(t).replace('األ', 'الأ').replace('اإل', 'الإ').replace('ال�', 'الث')
    t = re.sub(r'\d+', lambda m: m.group()[::-1], todig(t))
    t = t.replace('اال', 'الا').replace('بال', 'بال')
    t = re.sub(r'(?<=[^\sبوفكل])الت(?=\s|$)', 'لات', t)
    return ' '.join(t.split())
def unit_name(h):
    h = fix(h).replace('المراجعة النهائية', '')
    h = re.sub(r'^.*?بنود موضوعية\s*:\s*', '', h)
    h = re.sub(r'^[\d\s]+', '', h).strip(' :·-')
    return h
def card_title(h, n_fallback):
    h = fix(h)
    lesson = re.search(r'(\d+\s*-\s*\d+)\s*(.+)$', h)
    if 'ظلل' in h or 'ظّل' in h or 'البنود' in h or 'صحيحة' in h: return 'بنود موضوعية', True
    num = re.search(r'(?:^|\s)(\d{1,3})(?:\s|$)', h)
    n = num.group(1) if num else str(n_fallback)
    if lesson:
        return f'تدريب {n} · {lesson.group(1).replace(" ", "")} {lesson.group(2).strip()}'[:70], False
    rest = re.sub(r'(?:^|\s)\d{1,3}(?:\s|$)', ' ', h).strip()
    return (f'تدريب {n} · {rest}'[:70] if rest and 'تدريب' not in rest else f'تدريب {n}'), False
def run(key, subj, grade, qf, af):
    qpath = glob.glob(U + qf + '*.pdf')[0]; apath = glob.glob(U + af + '*.pdf')[0]
    qp = pdfplumber.open(qpath); ap = pdfplumber.open(apath)
    qd = pdfium.PdfDocument(qpath); ad = pdfium.PdfDocument(apath)
    os.makedirs(f'{OUT}/{key}', exist_ok=True)
    units, names, cur = [], {}, None
    for i, (qpg, apg) in enumerate(zip(qp.pages, ap.pages)):
        if i == 0: continue
        qc, ac = page_cards(qpg), page_cards(apg)
        if not ac: continue
        if len(qc) != len(ac): print('MISMATCH', key, i + 1, len(qc), len(ac)); qc = ac
        nm = unit_name(text_in(apg, (0, 60, 595, 108)))
        if nm and nm not in names.values(): names[len(names) + 1] = nm
        if nm: cur = [k for k, v in names.items() if v == nm][0]
        if cur is None: continue
        qimg = qd[i].render(scale=SC).to_pil().convert('RGB'); aimg = ad[i].render(scale=SC).to_pil().convert('RGB')
        for qb, ab in zip(qc, ac):
            hdr = text_in(apg, ab, 34)
            def box(b, pad=3): return tuple(int(v * SC) for v in (b[0] - pad, b[1] - pad, b[2] + 8, b[3] + pad))
            qcrop, acrop = qimg.crop(box(qb)), aimg.crop(box(ab))
            bot = ink_bottom(qcrop, int(36 * SC), int((min(qb[3], 784) - qb[1]) * SC))
            if bot is None:
                if units: units[-1]['_a'].append(acrop); units[-1]['pages'].append(i + 1)
                continue
            qcrop = qcrop.crop((0, 0, qcrop.width, min(qcrop.height, bot + int(14 * SC))))
            n = sum(1 for u in units if u['model'] == cur) + 1
            title, objective = card_title(hdr, n)
            units.append(dict(id=f'{key}-u{cur}-{n:02d}', model=cur, idx=n, header=fix(hdr), title=title,
                              marks=None if objective else 4, marks_default=not objective,
                              pages=[i + 1], _q=qcrop, _a=[acrop], qbox=list(qb), qpage=i + 1))
    for u in units:
        u['_q'] = trim(u['_q']); u['q'] = f'data/{key}/{u["id"]}-q.webp'
        u['_q'].save(os.path.join(OUT, '..', u['q']), 'WEBP', quality=72)
        u['a'] = []
        for k, im in enumerate(u.pop('_a')):
            p = f'data/{key}/{u["id"]}-a{k + 1}.webp'; trim(im).save(os.path.join(OUT, '..', p), 'WEBP', quality=72); u['a'].append(p)
        u['qw'], u['qh'] = u['_q'].size; del u['_q']
    return dict(key=key, section='review', subject=subj, grade=grade, models={str(k): v for k, v in names.items()}, units=units)
if __name__ == '__main__':
    keys = sys.argv[1:] or [s[0] for s in SETS]
    for s in SETS:
        if s[0] in keys:
            r = run(*s)
            json.dump(r, open(f'{OUT}/{s[0]}.json', 'w'), ensure_ascii=False, indent=0)
            print(s[0], len(r['units']), r['models'])
