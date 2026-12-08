import pdfplumber, pypdfium2 as pdfium, glob, json, re, os, sys
import numpy as np
from PIL import Image
from cards import page_cards, text_in
U='/mnt/user-data/uploads/'
SETS=[
 ('g10','رياضيات','الصف العاشر','90044796','f7c81ae3'),
 ('g11s','رياضيات','الحادي عشر علمي','b19e7c37','99c0c5a0'),
 ('g11a','رياضيات','الحادي عشر أدبي','ec1cb07a','4cfbfe9c'),
 ('g12s','رياضيات','الثاني عشر علمي','a83bda69','f2b02106'),
 ('g12a','إحصاء','الثاني عشر أدبي','e0d60ae0','92a4aba7'),
]
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','public','data'); os.makedirs(OUT,exist_ok=True)
SC=2.2  # render scale (158 dpi)
AR='٠١٢٣٤٥٦٧٨٩'
def rev(s): return '\n'.join(l[::-1] for l in s.split('\n'))
def todig(s): return ''.join(str(AR.index(c)) if c in AR else c for c in s)
MODELS=['الأول','الثاني','الثالث','الرابع','الخامس','السادس','السابع','الثامن']
def model_of(t):
    t=rev(t).replace('األ','الأ').replace('أ','ا').replace('إ','ا')
    for i,m in enumerate(MODELS):
        if 'النموذج '+m.replace('أ','ا') in t: return i+1
    return None
def ink_bottom(img,top_skip,lim=10**9):
    a=np.asarray(img.convert('L'))
    h,w=a.shape
    core=a[:, int(w*0.02):int(w*0.97)]
    rows=np.where((core<200).sum(1)>2)[0]
    rows=rows[rows>top_skip]
    rows=rows[rows<min(h-8,lim)]
    return int(rows.max()) if len(rows) else None
ORD={'الأول':1,'الثاني':2,'الثالث':3,'الرابع':4,'الخامس':5}
def title(h,units):
    h=h.replace('األ','الأ').replace(')','#').replace('(',')').replace('#','(')
    m=re.search(r'السؤال (\S+)',h)
    if m:
        parts=re.findall(r'\(([abc]|\d)\)',h)
        if not parts:
            p=re.search(r'(?:^|\s)([أبج])(?:\s|$)',h); parts=[p.group(1)] if p else []
        # order: letter first then number
        parts=sorted(parts,key=lambda x: x.isdigit())
        return 'السؤال '+m.group(1)+(' '+' '.join('('+p+')' for p in parts) if parts else '')
    m=re.search(r'(\d+)',h)
    if 'بند' in h and m:
        kind='صواب وخطأ' if 'صواب' in h else ('اختيار من متعدد' if 'متعدد' in h else '')
        return f'بند {m.group(1)}'+(f' · {kind}' if kind else '')
    if 'البنود' in h: return 'البنود الموضوعية'
    if units and units[-1]['title'].startswith('البنود'): return 'البنود الموضوعية (تابع)'
    return 'سؤال'
def trim(img,keep_top=0):
    a=np.asarray(img.convert('L')); h,w=a.shape
    right=int(w*0.975)
    m=a[:, :right]<200
    cols=np.where(m.sum(0)>1)[0]; rows=np.where(m.sum(1)>1)[0]
    if not len(cols): return img
    pad=int(10*SC)
    x0=max(0,cols.min()-pad); y1=min(h,rows.max()+pad)
    return img.crop((x0,0,w,max(y1,keep_top)))
def run(key,subj,grade,qf,af):
    qpath=glob.glob(U+qf+'*.pdf')[0]; apath=glob.glob(U+af+'*.pdf')[0]
    qp=pdfplumber.open(qpath); ap=pdfplumber.open(apath)
    qd=pdfium.PdfDocument(qpath); ad=pdfium.PdfDocument(apath)
    os.makedirs(f'{OUT}/{key}',exist_ok=True)
    units=[]; model=0; cnt={}
    for i,(qpg,apg) in enumerate(zip(qp.pages,ap.pages)):
        ht=text_in(apg,(0,60,595,108)); m=model_of(ht)
        if m: model=m
        elif 'جذومنلا' not in ht: continue  # tables / formula sheet pages
        qc=page_cards(qpg); ac=page_cards(apg)
        if not ac or i==0: continue
        if len(qc)!=len(ac): print('MISMATCH',key,i+1,len(qc),len(ac)); qc=ac
        qimg=qd[i].render(scale=SC).to_pil().convert('RGB')
        aimg=ad[i].render(scale=SC).to_pil().convert('RGB')
        for j,(qb,ab) in enumerate(zip(qc,ac)):
            hdr=re.sub(r'\d+',lambda m:m.group()[::-1],todig(rev(text_in(apg,ab,30))))
            def box(b,pad=3): return tuple(int(v*SC) for v in (b[0]-pad,b[1]-pad,b[2]+8,b[3]+pad))
            qcrop=qimg.crop(box(qb)); acrop=aimg.crop(box(ab))
            bot=ink_bottom(qcrop, int(36*SC), int((min(qb[3],784)-qb[1])*SC))
            if bot is None:  # blank question card => answer continuation
                if units:
                    units[-1]['_a'].append(acrop); units[-1]['pages'].append(i+1)
                continue
            qcrop=qcrop.crop((0,0,qcrop.width,min(qcrop.height,bot+int(14*SC))))
            mk=re.search(r'·\s*(\d+)',hdr)
            cnt[model]=cnt.get(model,0)+1
            uid=f'{key}-m{model}-{cnt[model]:02d}'
            units.append(dict(id=uid,model=model,idx=cnt[model],header=' '.join(hdr.split()),title=title(hdr,units),
                              marks=int(mk.group(1)) if mk else None,pages=[i+1],_q=qcrop,_a=[acrop],qbox=list(qb),qpage=i+1))
    # merge "تابع" cards that continue the same part (e.g. draw the graph) into the previous unit
    merged=[]
    for u in units:
        if merged and 'تابع' in u['header'] and u['title']==merged[-1]['title'] and u['model']==merged[-1]['model']:
            p=merged[-1]; a,b=p['_q'],u['_q']; w=max(a.width,b.width)
            c=Image.new('RGB',(w,a.height+b.height),'white'); c.paste(a,(w-a.width,0)); c.paste(b,(w-b.width,a.height))
            p['_q']=c; p['_a']+=u['_a']; p['pages']+=u['pages']; p.setdefault('extra_q',[]).append(dict(qpage=u['qpage'],qbox=u['qbox']))
            continue
        if 'إضافي' in u['header']: u['title']+=' · سؤال إضافي'
        merged.append(u)
    units=merged
    for m in set(u['model'] for u in units):
        for i,u in enumerate([x for x in units if x['model']==m]): u['idx']=i+1; u['id']=f"{key}-m{m}-{i+1:02d}"
    # marks defaults
    for k,u in enumerate(units):
        u['marks_default']=False
        if u['marks'] is None:
            prev=units[k-1] if k else None
            if prev and prev['marks'] and re.sub(r' \(\d\)$','',prev['title'])==re.sub(r' \(\d\)$','',u['title']) and prev['title']!=u['title'] and not prev.get('_split'):
                tot=prev['marks']; prev['marks']=(tot+1)//2; u['marks']=tot//2; prev['_split']=u['_split']=True
            elif u['title'].startswith('بند'): u['marks']=1
            elif u['title'].startswith('البنود'): u['marks']=None
            else: u['marks']=4; u['marks_default']=True
    for u in units: u.pop('_split',None)
    for u in units:
        u['_q']=trim(u['_q']); u['q']=f'data/{key}/{u["id"]}-q.webp'; u['q'] and u['_q'].save(os.path.join(OUT,'..',u['q']),'WEBP',quality=72)
        u['a']=[]
        for k,im in enumerate(u.pop('_a')):
            im=trim(im)
            p=f'data/{key}/{u["id"]}-a{k+1}.webp'; im.save(os.path.join(OUT,'..',p),'WEBP',quality=72); u['a'].append(p)
        u['qw'],u['qh']=u['_q'].size; del u['_q']
    return dict(key=key,subject=subj,grade=grade,units=units)
if __name__=='__main__':
    keys=sys.argv[1:] or [s[0] for s in SETS]
    allsets=[]
    for s in SETS:
        if s[0] in keys:
            r=run(*s); allsets.append(r); print(s[0],len(r['units']))
            json.dump(r,open(f'{OUT}/{s[0]}.json','w'),ensure_ascii=False,indent=0)
