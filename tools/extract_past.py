# Past exams (الاختبارات السابقة): one question part per page, answers may run over several pages.
import os, re, sys, glob, json, subprocess
import pypdfium2 as pdfium
from PIL import Image
from extract import trim, SC, U, OUT

SETS = [('pg12s', 'رياضيات', 'الثاني عشر علمي', '8c99b155', 'f493bb12'),
        ('pg11s', 'رياضيات', 'الحادي عشر علمي', 'c0958099', '95c9bd5f'),
        ('pg12a', 'إحصاء', 'الثاني عشر أدبي', 'a7a0d834', 'c0878292'),
        ('pg11a', 'إحصاء', 'الحادي عشر أدبي', '82b4ebf5', 'a6768423'),
        ('pm7x', 'رياضيات', 'الصف السابع', 'pm7xq-fix', 'pm7xa-fix'),
        ('pm9', 'رياضيات', 'الصف التاسع', 'pm9xq-fix', 'pm9xa-fix'),
        ('pm8', 'رياضيات', 'الصف الثامن', 'db28e5f2', '33d73b0c'),
        ('pm6', 'رياضيات', 'الصف السادس', '42b6a674', '2b9f36ad')]
MID = {'pm7x', 'pm9', 'pm8', 'pm6'}
TEXT_SRC = {'pm9': ('ff15bb73', '34a1abda')}
DROP_SHEET = {'pm7x', 'pm9'}
MARKS_FIX = {'pm8-y6-01': 8, 'pm8-y7-02': 7, 'pm9-y1-03': 7, 'pm9-y4-03': 7, 'pm9-y5-03': 7, 'pm9-y6-01': 8, 'pm9-y6-03': 7, 'pm9-y7-01': 8, 'pm9-y7-03': 8}   # part (b) (absolute value, cancelled unit) removed from the page
BY_DISTRICT = {'pm7x', 'pm9', 'pm8', 'pm6'}   # one year, several educational districts: one model per exam
DISTRICTS = [('مباركالكبير', 'منطقة مبارك الكبير'), ('العاصمة', 'منطقة العاصمة'), ('حولي', 'منطقة حولي'), ('الفروانية', 'منطقة الفروانية'),
             ('الجهراء', 'منطقة الجهراء'), ('الأحمدي', 'منطقة الأحمدي'), ('التعليمالخاص', 'التعليم الخاص')]
def district(t, n):
    head = t[:600]
    for k, v in DISTRICTS:
        if k in head: return v
    return 'منطقة الفروانية'   # exam 1 has no district in its header: الفروانية (teacher)
ORD = [('الرابع', 'الرابع'), ('أول', 'الأول'), ('الث :', 'الثالث'), ('الث\n', 'الثالث'), ('ني :', 'الثاني'), ('ني\n', 'الثاني')]

def page_text(path, i):
    t = subprocess.run(['pdftotext', '-f', str(i), '-l', str(i), path, '-'], capture_output=True, text=True).stdout
    t = re.sub(r'[\u200b-\u200f\u202a-\u202e]', '', t)
    t = t.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789'))
    return re.sub(r'\s+', '', t)   # the PDF text has spaces inside words: compare without spaces
def npages(path):
    return int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', path], capture_output=True, text=True).stdout).group(1))
def kind(t):
    if 'ظلل' in t and re.search(r'أولا|اولا|أولًا|اولًا', t): return 'obj'
    if 'الحل:' in t: return 'q'
    return 'cont'
def year(t):
    t = t.replace('العامالدراسي2026-2025', '').replace('العامالدراسي2025-2026', '').replace('العامالدراسي2027-2026', '').replace('العامالدراسي2026-2027', '')
    ys = sorted(set(re.findall(r'20[12]\d', t)))
    return '/'.join(ys[:2]) if len(ys) >= 2 else None
QN = {'الأول': 'الأول', 'الثاني': 'الثاني', 'الثالث': 'الثالث', 'الرابع': 'الرابع'}
def title(t):
    m = re.search(r'السؤال(الأول|الاول|الثاني|الثالث|الرابع|الخامس)', t)
    q = m.group(1).replace('الاول', 'الأول') if m else None
    sub = re.search(r'\(\)(\d)\(\)([abc])', t)
    p = re.search(r'\(\)([abc])', t) or re.search(r'\((أ|ب|ج)\)', t)
    marks = sum(int(x) for x in re.findall(r'\((\d+)درجات?\)', t)) + 2 * t.count('(درجتين)')
    part = f'{sub.group(2)}) ({sub.group(1)}' if sub else (p.group(1) if p else None)
    if part in ('أ', 'a') and ('(ب)' in t or '()b' in t): part = None   # both parts on one page
    if part == 'أ' and '(ب)' not in t and not re.search(r'السؤال\S{0,8}\(أ\)', t[:0]): part = part if marks and marks < sum(int(x) for x in re.findall(r'\((\d+)درجة\)', t)) else None
    return q, part, marks
def crop_page(doc, i, top=92):
    img = doc[i].render(scale=SC).to_pil().convert('RGB')
    W, H = img.size
    # below the exam title line (~ y 95pt) and above the footer (~ y 790pt)
    return trim(img.crop((int(14 * SC), int(top * SC), W - int(14 * SC), int(792 * SC))))
# fixed layout: after the cover, every exam takes N pages: four question pages, objective pages, then the answer sheet
D7 = ['منطقة الفروانية', 'منطقة الأحمدي', 'منطقة الجهراء', 'التعليم الخاص', 'منطقة العاصمة', 'منطقة حولي', 'منطقة مبارك الكبير']
# per exam: (first page, number of objective pages); the answer sheet follows the objective pages
FIXED = {'pm8': dict(exams=[(2 + 7 * e, 2) for e in range(7)], districts=D7),
         'pm6': dict(exams=[(2, 1), (8, 1), (14, 1), (20, 1), (26, 1), (32, 1), (38, 2)], districts=D7)}
QNAMES = ['الأول', 'الثاني', 'الثالث', 'الرابع']
def fixed_units(key, path, is_q):
    f = FIXED[key]; out = []
    for (s, no), d in zip(f['exams'], f['districts']):
        for k in range(4):
            t = page_text(path, s + k)
            m = sum(int(x) for x in re.findall(r'\((\d+)درجات?\)', t))
            out.append(dict(year=d, kind='q', q=QNAMES[k], p=None, marks=m, pages=[s + k], top=63 if k == 0 else 92))
        pages = list(range(s + 4, s + 4 + no)) + ([] if is_q else [s + 4 + no])
        out.append(dict(year=d, kind='obj', q=None, p=None, marks=0, pages=pages))
    return out
def run(key, subj, grade, qf, af):
    qpath = glob.glob(U + qf + '*.pdf')[0]; apath = glob.glob(U + af + '*.pdf')[0]
    qd, ad = pdfium.PdfDocument(qpath), pdfium.PdfDocument(apath)
    def units_of(path, doc, is_q=False):
        out, cur_year, sheet = [], None, False
        for i in range(2, npages(path) + 1):
            t = page_text(path, i)
            if 'عددالصفحات' in t:
                if key in BY_DISTRICT: cur_year = district(t, len({u['year'] for u in out}) + 1)
                else: cur_year = year(t) or cur_year
            k = kind(t)
            if k == 'cont' and 'ظلل' in t and out and out[-1]['kind'] != 'obj': k = 'obj'
            if is_q and key in DROP_SHEET and k == 'cont' and ('جدول' in t or 'إجاباتالأسئلةالموضوعية' in t) and len(t) < 400 and out and out[-1]['kind'] == 'obj':
                continue   # skip the objective answer-sheet page (students answer with the buttons instead)   # objective page worded without «أولا»
            if 'قوانين' in t or len(t) < 160: sheet = True; continue   # formula sheet
            if sheet and k == 'cont': continue                         # statistical tables after it
            sheet = False
            if k == 'cont':
                if out: out[-1]['pages'].append(i)
                continue
            q, p, m = title(t) if k == 'q' else (None, None, 0)
            if k == 'q' and p is None and out and out[-1]['q'] == q and out[-1]['p'] in ('a', 'أ'): p = 'b' if out[-1]['p'] == 'a' else 'ب'
            out.append(dict(year=cur_year, kind=k, q=q, p=p, marks=m, pages=[i]))
        return out
    if key in FIXED: qu, au = fixed_units(key, qpath, True), fixed_units(key, apath, False)
    elif key in TEXT_SRC:   # pages re-laid-out (objective pages enlarged): read the text from the original files
        qt, at = (glob.glob(U + f + '*.pdf')[0] for f in TEXT_SRC[key])
        qu, au = units_of(qt, qd, True), units_of(at, ad)
    else: qu, au = units_of(qpath, qd, True), units_of(apath, ad)
    print('questions', len(qu), 'answers', len(au))
    years = []
    for u in qu:
        if u['year'] not in years: years.append(u['year'])
    os.makedirs(f'{OUT}/{key}', exist_ok=True)
    units, cnt = [], {}
    ai = 0
    for u in qu:
        # align with the next answer unit of the same year and kind
        while ai < len(au) and not (au[ai]['year'] == u['year'] and au[ai]['kind'] == u['kind']): ai += 1
        if ai >= len(au): print('NO ANSWER for', u); continue
        a = au[ai]; ai += 1
        m = years.index(u['year']) + 1
        cnt[m] = cnt.get(m, 0) + 1
        uid = f'{key}-y{m}-{cnt[m]:02d}'
        if u['kind'] == 'obj':
            ttl, marks, obj = 'البنود الموضوعية', None, True
        else:
            ttl = f"السؤال {u['q'] or ''}".strip() + (f" ({u['p']})" if u['p'] else '')
            marks, obj = (u['marks'] or None), False
        qimgs = [crop_page(qd, i - 1, u.get('top', 92)) for i in u['pages']]
        aimgs = [crop_page(ad, i - 1, a.get('top', 92)) for i in a['pages']]
        if len(qimgs) > 1:  # stack question pages
            w = max(i.width for i in qimgs); h = sum(i.height for i in qimgs)
            c = Image.new('RGB', (w, h), 'white'); y = 0
            for im in qimgs: c.paste(im, (w - im.width, y)); y += im.height
            qimgs = [c]
        qp = f'data/{key}/{uid}-q.webp'; qimgs[0].save(os.path.join(OUT, '..', qp), 'WEBP', quality=72)
        ap = []
        for k, im in enumerate(aimgs):
            p = f'data/{key}/{uid}-a{k + 1}.webp'; im.save(os.path.join(OUT, '..', p), 'WEBP', quality=72); ap.append(p)
        units.append(dict(id=uid, model=m, idx=cnt[m], title=ttl, marks=marks, obj=obj, q=qp, a=ap,
                          qw=qimgs[0].width, qh=qimgs[0].height, qpage=u['pages'][0], qbox=[16, 100, 579, 788], qpages=u['pages'], apages=a['pages']))
    if key in BY_DISTRICT: models = {str(i + 1): f'اختبار {y}' for i, y in enumerate(years)}
    else: models = {str(i + 1): f'اختبار {y.replace("/", " / ")}' if y else f'اختبار {i + 1}' for i, y in enumerate(years)}
    return dict(key=key, stage='mid' if key in MID else 'sec', section='past', subject=subj, grade=grade, models=models, units=units)
if __name__ == '__main__':
    for s in SETS:
        if not sys.argv[1:] or s[0] in sys.argv[1:]:
            r = run(*s)
            for u in r['units']:
                if u['id'] in MARKS_FIX: u['marks'] = MARKS_FIX[u['id']]
            json.dump(r, open(f'{OUT}/{s[0]}.json', 'w'), ensure_ascii=False, indent=0)
            print(r['models'])
            for u in r['units']: print(u['id'], u['title'], u['marks'], 'Q', u['qpages'], 'A', u['apages'])
