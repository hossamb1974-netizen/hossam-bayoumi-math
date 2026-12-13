import json, glob, io, sys, os
import numpy as np, qrcode, pypdfium2 as pdfium
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas
from pypdf import PdfReader, PdfWriter
BASE = sys.argv[1] if len(sys.argv) > 1 else 'https://hossam-bayoumi-math.netlify.app'
U='/mnt/user-data/uploads/'
FONT='/home/claude/tpl/قالب_المذكرات_الصف10/fonts/Zain-Bold.ttf'
SETS={'g10':('90044796','نماذج_اختبارات_رياضيات_عاشر_QR'),'g11s':('b19e7c37','نماذج_اختبارات_رياضيات_11ع_QR'),
      'g11a':('ec1cb07a','نماذج_اختبارات_احصاء_11_أدبي_QR'),'g12s':('a83bda69','نماذج_اختبارات_رياضيات_12ع_QR'),'g12a':('e0d60ae0','نماذج_اختبارات_احصاء_12_أدبي_QR'),
      'rg10':('877916dd','مراجعة_رياضيات_عاشر_QR'),'rg10p':('467cfff9','مراجعة_رياضيات_عاشر_مسارات_QR'),'rg11s':('a426bbfb','مراجعة_رياضيات_11ع_QR'),'rg11a':('4b0bfc32','مراجعة_احصاء_11_أدبي_QR'),
      'rg12s':('8ebacdb5','مراجعة_رياضيات_12ع_QR'),'pg12s':('8c99b155','الاختبارات_السابقة_رياضيات_12ع_QR'),'pg11s':('c0958099','الاختبارات_السابقة_رياضيات_11ع_QR'),'pg12a':('a7a0d834','الاختبارات_السابقة_احصاء_12_أدبي_QR'),'pg11a':('82b4ebf5','الاختبارات_السابقة_احصاء_11_أدبي_QR'),'rg12a':('0416060d','مراجعة_احصاء_12_أدبي_QR'),'rm9':('rm9clean','مراجعة_رياضيات_الصف_التاسع_QR'),'rm6':('3f45757e','مراجعة_رياضيات_الصف_السادس_QR'),'pm7':('61e7ee6d','الاختبارات_السابقة_رياضيات_الصف_السابع_QR'),'pm7x':('pm7xq-fix','الامتحانات_السابقة_رياضيات_الصف_السابع_QR'),'pm9':('pm9xq-fix','الاختبارات_السابقة_رياضيات_الصف_التاسع_QR'),'pm8':('pm8q-tg','الاختبارات_السابقة_رياضيات_الصف_الثامن_QR'),'pm6':('pm6q-tg','الاختبارات_السابقة_رياضيات_الصف_السادس_QR')}
_label_cache={}
def label_png(W):
    if W in _label_cache: return _label_cache[W]
    S=6; w=int((W-2.4)*S); h=int((W*0.27-1.2)*S)
    im=Image.new('RGB',(w,h),'white'); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,w-1,h-1),radius=int(3*S),fill='#14284b')
    f=ImageFont.truetype(FONT,int(h*0.68),layout_engine=ImageFont.Layout.RAQM)
    d.text((w/2,h/2),'صحّح حلّك',font=f,fill='#e2b84a',anchor='mm',direction='rtl',language='ar')
    b=io.BytesIO(); im.save(b,'PNG'); _label_cache[W]=b.getvalue(); return _label_cache[W]
def draw_stamp(c, url, W, x, ytop, ph):
    from reportlab.lib.utils import ImageReader
    from reportlab.lib.colors import HexColor
    H=W*1.27; y=ph-ytop-H
    c.setFillColor(HexColor('#ffffff')); c.setStrokeColor(HexColor('#e2b84a')); c.setLineWidth(1.1)
    c.roundRect(x,y,W,H,4,stroke=1,fill=1)
    qr=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,border=0)
    qr.add_data(qrcode.util.QRData(url, mode=qrcode.util.MODE_ALPHA_NUM)); qr.make(fit=True)
    m=qr.get_matrix(); n=len(m); cell=W/(n+7); qs=cell*n; qx=x+(W-qs)/2; qy=y+H-3.5*cell-qs
    c.setFillColor(HexColor('#14284b'))
    for r,row in enumerate(m):
        for col,v in enumerate(row):
            if v: c.rect(qx+col*cell, qy+(n-1-r)*cell, cell+0.02, cell+0.02, stroke=0, fill=1)
    lw=W-2.4; lh=W*0.27-1.2
    c.drawImage(ImageReader(io.BytesIO(label_png(W))), x+1.2, y+1.2, width=lw, height=lh)
def stamp_img(url, W):
    return None, W, W*1.27
def blank(a, sc, x, y, w, h, m=float(os.environ.get('STAMP_MARGIN', 0))):
    x, y, w, h = x-m, y-m, w+2*m, h+2*m
    r=a[int(y*sc):int((y+h)*sc), int(x*sc):int((x+w)*sc)]
    return r.size and (r<float(os.environ.get('STAMP_DARK', 235))).mean() < float(os.environ.get('STAMP_FRAC', 0.002))
def place(a, sc, b, W, H, frac=0.45):
    x0,t,x1,bt=b
    for y in np.arange(t+5, bt-H-4, 5):
        for x in np.arange(x0+7, x0+(x1-x0)*frac-W, 6):
            if blank(a,sc,x,y,W,H): return x,y
    return None
def run(key):
    qf,name=SETS[key]
    path=glob.glob(U+qf+'*.pdf')[0]
    units=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','public','data',f'{key}.json')))['units']
    doc=pdfium.PdfDocument(path); sc=2
    import pikepdf
    pdf=pikepdf.open(path)
    bypage={}
    for u in units: bypage.setdefault(u['qpage'],[]).append(u)
    miss=[]
    for i,page in enumerate(pdf.pages):
        us=bypage.get(i+1,[])
        if us:
            a=np.asarray(doc[i].render(scale=sc).to_pil().convert('L'))
            mb=[float(v) for v in page.mediabox]; pw,ph=mb[2]-mb[0],mb[3]-mb[1]
            buf=io.BytesIO(); c=canvas.Canvas(buf,pagesize=(pw,ph)); links=[]
            for u in us:
                url=f"{BASE}/Q/{u['id']}".upper()
                done=False
                for W,fr in ((50,.5),(42,.5),(42,1),(36,1),(30,1)):
                    img,w,h=stamp_img(url,W)
                    pos=place(a,sc,u['qbox'],w,h,fr)
                    if pos:
                        x,y=pos
                        draw_stamp(c,url,W,x,y,ph)
                        links.append((x, ph-y-h, x+W, ph-y, f"{BASE}/?q={u['id']}"))
                        done=True; break
                if not done: miss.append(u['id'])
            c.save(); buf.seek(0)
            ov=pikepdf.open(buf)
            page.add_overlay(ov.pages[0], pikepdf.Rectangle(mb[0],mb[1],mb[2],mb[3]))
            annots=page.obj.get('/Annots') or pdf.make_indirect(pikepdf.Array())
            for (x0,y0,x1,y1,url) in links:
                annots.append(pdf.make_indirect(pikepdf.Dictionary(Type=pikepdf.Name.Annot, Subtype=pikepdf.Name.Link,
                    Rect=[float(mb[0]+x0),float(mb[1]+y0),float(mb[0]+x1),float(mb[1]+y1)], Border=[0,0,0],
                    A=pikepdf.Dictionary(S=pikepdf.Name.URI, URI=pikepdf.String(url)))))
            page.obj['/Annots']=annots
    out=os.path.join(os.environ.get('OUT_DIR','.'),f'{name}.pdf')
    pdf.save(out, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
    print(key,'stamped',len(units)-len(miss),'/',len(units),'missing',miss)
for k in (sys.argv[2:] or SETS): run(k)
