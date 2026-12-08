# Applies the Ministry specification table (جدول المواصفات 2026-2027) marks to every question part.
# A part split into sub-cards (1),(2),(3) shares the part's marks equally.
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'data')
SPEC = {  # question -> part -> marks
 'g10':  {'الأول': {'a': 4, 'b': 4, 'c': 4}, 'الثاني': {'a': 6, 'b': 3, 'c': 3}, 'الثالث': {'a': 6, 'b': 6}, 'الرابع': {'a': 6, 'b': 6}},
 'g11s': {'الأول': {'a': 4, 'b': 4, 'c': 4}, 'الثاني': {'a': 4, 'b': 4, 'c': 4}, 'الثالث': {'a': 6, 'b': 6}, 'الرابع': {'a': 7, 'b': 5}},
 'g11a': {q: {'أ': 6, 'ب': 6} for q in ['الأول', 'الثاني', 'الثالث', 'الرابع']},
 'g12s': {'الأول': {'a': 4, 'b': 4, 'c': 4}, 'الثاني': {'a': 4, 'b': 4, 'c': 4}, 'الثالث': {'a': 6, 'b': 6}, 'الرابع': {'a': 6, 'b': 6}},
 'g12a': {q: {'أ': 9, 'ب': 7} for q in ['الأول', 'الثاني', 'الثالث']},
}
def retitle(h):
    from extract import title
    return title(h, [])
for key, spec in SPEC.items():
    p = f'{D}/{key}.json'; d = json.load(open(p))
    groups = {}; prev_obj = {}
    for u in d['units']:
        t = retitle(u['header'])
        if 'إضافي' in u['header']: t += ' · سؤال إضافي'
        if t != 'سؤال' and not t.startswith('البنود') and not u['title'].startswith('البنود'): u['title'] = t
        m = re.match(r'السؤال (\S+) \((\S)\)', u['title'])
        if m and 'إضافي' in u['title']:
            u['marks'] = spec.get(m.group(1), {}).get(m.group(2)); u['marks_default'] = False
        elif m: groups.setdefault((u['model'], m.group(1), m.group(2)), []).append(u)
        elif u['title'].startswith('بند'): u['marks'] = 1
        elif u['title'].startswith('البنود'):  # whole-page objective cards: items 1-8 then 9-12, 1 mark each
            first = not prev_obj.get(u['model'])
            prev_obj[u['model']] = True
            u['title'] = 'البنود الموضوعية (1 – 8)' if first else 'البنود الموضوعية (9 – 12)'
            u['marks'] = 8 if first else 4
    for (model, q, part), us in groups.items():
        tot = spec.get(q, {}).get(part)
        if tot is None: print('no spec for', key, model, q, part); continue
        n = len(us); base = tot // n; extra = tot - base * n
        for i, u in enumerate(us): u['marks'] = base + (1 if i < extra else 0); u['marks_default'] = False
    json.dump(d, open(p, 'w'), ensure_ascii=False, indent=0)
    # report total per model
    for m in sorted({u['model'] for u in d['units']}):
        ess = sum(u['marks'] or 0 for u in d['units'] if u['model'] == m and u['title'].startswith('السؤال') and 'إضافي' not in u['title'])
        obj = sum(u['marks'] or 0 for u in d['units'] if u['model'] == m and (u['title'].startswith('بند') or u['title'].startswith('البنود')))
        print(key, 'model', m, 'essay', ess, 'objective items', obj)
