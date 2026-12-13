# Rebuilds public/data/catalog.json from the per-grade JSON files made by extract.py
import json, os
from PIL import Image
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public'))
sets = []
# objective units whose items changed: a new kv makes the answer-key cache regenerate
KV = {'pm9-y3-05': '2', 'pm9-y5-05': '2', 'pm9-y6-05': '2'}
for k in ['g10', 'g11s', 'g11a', 'g12s', 'g12a', 'rg10', 'rg10p', 'rg11s', 'rg11a', 'rg12s', 'rg12a', 'pg11s', 'pg12s', 'pg11a', 'pg12a', 'rm9', 'rm6', 'pm7', 'pm7x', 'pm9', 'pm8', 'pm6']:
    if not os.path.exists(f'data/{k}.json'): continue
    d = json.load(open(f'data/{k}.json'))
    units = []
    for u in d['units']:
        x = {kk: u[kk] for kk in ['id', 'model', 'title', 'marks', 'q', 'a', 'qw', 'qh']}
        x['as'] = [list(Image.open(p).size) for p in u['a']]
        if u['title'].startswith(('بند', 'البنود', 'بنود')): x['obj'] = 1
        if u['id'] in KV: x['kv'] = KV[u['id']]
        units.append(x)
    sets.append(dict(key=k, stage=d.get('stage', 'sec'), section=d.get('section', 'exams'), subject=d['subject'], grade=d['grade'], models=d.get('models'), units=units, **({'mlabels': d['mlabels']} if d.get('mlabels') else {})))
json.dump(dict(teacher='أ. حسام بيومي', year='2026-2027', sets=sets), open('data/catalog.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('questions:', sum(len(s['units']) for s in sets))
