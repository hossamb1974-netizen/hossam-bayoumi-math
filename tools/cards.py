import pdfplumber, re, unicodedata
def norm(s):
    s=unicodedata.normalize('NFKC',s)
    return re.sub(r'[​-‏‪-‮ـ]','',s)
def page_cards(pg):
    cs=_cards(pg.curves) or _cards(pg.rects)
    return _dedupe(cs)
def _cards(src):
    return [c for c in src if c.get('fill') and tuple(c.get('non_stroking_color') or ())==(1.0,1.0,1.0)
        and c['width']>400 and c['height']>25 and c['top']>90 and c['bottom']<float(__import__('os').environ.get('CARD_MAXB',805))]
def _dedupe(cs):
    out=[]
    for c in sorted(cs,key=lambda c:(c['top'],-c['height'])):
        b=(c['x0'],c['top'],c['x1'],c['bottom'])
        if any(b[1]>=o[1]-1 and b[3]<=o[3]+1 for o in out): continue
        out.append(b)
    return out
def text_in(pg,b,dy=None):
    x0,t,x1,bt=b
    if dy: bt=min(bt,t+dy)
    try: return norm(pg.crop((max(0,x0),max(0,t),min(pg.width,x1),min(pg.height,bt))).extract_text() or '')
    except Exception: return ''
