"""Gate 0 independent reference experiment; not the submitted Kiro implementation."""
import argparse, base64, hashlib, itertools, json, zlib
from pathlib import Path
import cv2, numpy as np, qrcode
from PIL import Image, ImageDraw, ImageFont

W,H=1240,1754
MARK_X=(720,950); MARK_Y=(1020,1190,1360); BOX=64
FID=((65,65),(W-65,65),(W-65,H-65),(65,H-65))

def canonical(x): return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def digest(b): return hashlib.sha256(b).hexdigest()
def xor(a,b): return bytes(x^y for x,y in zip(a,b,strict=True))
def b64(b): return base64.urlsafe_b64encode(b).decode()
def un64(s): return base64.b64decode(s,altchars=b'-_',validate=True)

def model(case='GP-001'):
    return {'v':1,'case':case,'tasks':[{'id':'T01','label':'Isolate affected system','deps':[]},{'id':'T02','label':'Validate backup','deps':['T01']},{'id':'T03','label':'Authorize restoration','deps':['T02']}], 'pages':{'A':['T01','T02'],'B':['T02','T03'],'C':[]}}

def packets(m):
    raw=canonical(m); compressed=zlib.compress(raw); n=len(compressed); k=(n+1)//2; a=compressed[:k]; b=compressed[k:].ljust(k,b'\0')
    return {p:{'v':1,'id':digest(raw),'p':p,'n':n,'s':b64(s),'h':digest(s)[:16]} for p,s in zip('ABC',[a,b,xor(a,b)])}

def font(n):
    for name in ['DejaVuSans.ttf','arial.ttf']:
        try: return ImageFont.truetype(name,n)
        except OSError: pass
    return ImageFont.load_default(size=n)

def draw_page(m,p,packet,marks=None):
    im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
    for x,y in FID: d.rectangle((x-22,y-22,x+22,y+22),fill='black')
    d.text((120,120),'GHOSTPACK / RECOVERY KIT',font=font(46),fill='black')
    d.text((120,190),f'{m["case"]}   |   PAGE {p} / 3',font=font(32),fill='black')
    d.text((120,245),'Fill one box per decision. Leave blank if not recorded.',font=font(26),fill='black')
    qr=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,box_size=8,border=4); qr.add_data(canonical(packet).decode()); qr.make(fit=True)
    qi=qr.make_image(fill_color='black',back_color='white').convert('RGB'); im.paste(qi,((W-qi.width)//2,315))
    d.text((120,900),'Task / observation',font=font(28),fill='black'); d.text((700,900),'YES',font=font(28),fill='black'); d.text((925,900),'NO',font=font(28),fill='black')
    tasks={t['id']:t for t in m['tasks']}
    for i,tid in enumerate(m['pages'][p]):
        y=MARK_Y[i]; d.text((120,y-15),f'{tid}  {tasks[tid]["label"]}',font=font(26),fill='black')
        for j,x in enumerate(MARK_X):
            d.rectangle((x-BOX//2,y-BOX//2,x+BOX//2,y+BOX//2),outline='black',width=4)
            if marks and j in marks.get(tid,[]): d.rectangle((x-24,y-24,x+24,y+24),fill='black')
    if not m['pages'][p]: d.text((120,1020),'Redundancy page only - no decisions on this page.',font=font(26),fill='black')
    d.text((120,1600),'Synthetic training scenario. Not an actual incident procedure.',font=font(25),fill='black')
    return im

def generate(out,case='GP-001',demo=False):
    out=Path(out); out.mkdir(parents=True,exist_ok=True); m=model(case)
    marks={'A':{'T01':[0],'T02':[0]},'B':{'T02':[1],'T03':[0]},'C':{}} if demo else {}
    for p,packet in packets(m).items(): draw_page(m,p,packet,marks.get(p)).save(out/f'{p}.png')
    return m

def normalize(path):
    img=cv2.imread(str(path),cv2.IMREAD_GRAYSCALE)
    if img is None: raise ValueError('unreadable image')
    # Corner fiducials, near the corners of a tightly framed full-page image.
    h,w=img.shape; _,bw=cv2.threshold(img,0,255,cv2.THRESH_BINARY_INV+cv2.THRESH_OTSU); points=[]
    contours,_=cv2.findContours(bw,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    candidates=[]
    for c in contours:
        a=cv2.contourArea(c); x,y,ww,hh=cv2.boundingRect(c)
        if not (0.00012*w*h<a<0.004*w*h and .55<ww/hh<1.8 and a/(ww*hh)>.65): continue
        candidates.append((x+ww/2,y+hh/2))
    for x,y in [(0,0),(w,0),(w,h),(0,h)]:
        near=[p for p in candidates if abs(p[0]-x)<w*.22 and abs(p[1]-y)<h*.22]
        if not near: raise ValueError('missing corner fiducial; crop full page and retry')
        points.append(min(near,key=lambda p:(p[0]-x)**2+(p[1]-y)**2))
    matrix=cv2.getPerspectiveTransform(np.float32(points),np.float32(FID)); return cv2.warpPerspective(img,matrix,(W,H),borderValue=255)

def scan(path):
    image=normalize(path); region=image[300:880,150:1090]; text=''
    for img in [region,cv2.resize(region,None,fx=1.5,fy=1.5),image]:
        text,_,_=cv2.QRCodeDetector().detectAndDecode(img)
        if text: break
    if not text: raise ValueError('QR unreadable')
    p=json.loads(text); s=un64(p['s']); n=p['n']
    if p['v']!=1 or p['p'] not in 'ABC' or len(p['p'])!=1 or type(n)!=int or not 0<n<=2048 or len(s)!=(n+1)//2 or digest(s)[:16]!=p['h']: raise ValueError('bad packet')
    if len(p['id'])!=64: raise ValueError('bad manifest digest')
    marks=[]
    for y in MARK_Y:
        marks_on=[]
        ambiguous=[]
        for x in MARK_X:
            # Sample only the inner half of the printed checkbox. The prior
            # 44x44 window could include a shifted border in camera images,
            # and the 20% ink threshold missed thin pen checkmarks.
            roi=image[y-16:y+16,x-16:x+16]
            median=float(np.median(roi))
            ink=float(np.mean(roi < max(80.0, median-30.0)))
            marks_on.append(ink >= 0.06)
            ambiguous.append(0.02 <= ink < 0.06)
        # Fail closed for faint/indeterminate marks or both selections.
        state='AMBIGUOUS' if any(ambiguous) else {
            (False,False):'BLANK', (True,False):'YES',
            (False,True):'NO', (True,True):'AMBIGUOUS'
        }[tuple(marks_on)]
        marks.append(state)
    return p,marks

def restore(readings):
    if not readings: raise ValueError('no valid pages')
    ids={(p['id'],p['n']) for p,_ in readings}
    if len(ids)!=1: raise ValueError('mixed or inconsistent kits')
    expected,n=ids.pop(); shards={}; observations={}
    for p,marks in readings:
        key=p['p']; s=un64(p['s'])
        if key in shards and shards[key]!=s: raise ValueError('inconsistent shard')
        shards[key]=s; observations.setdefault(key,set()).add(tuple(marks))
    if len(shards)<2: raise ValueError('need at least two different pages')
    if 'A' not in shards: shards['A']=xor(shards['B'],shards['C'])
    if 'B' not in shards: shards['B']=xor(shards['A'],shards['C'])
    if 'C' in shards and shards['C']!=xor(shards['A'],shards['B']): raise ValueError('parity mismatch')
    raw=zlib.decompress((shards['A']+shards['B'])[:n]); m=json.loads(raw)
    if digest(raw)!=expected or canonical(m)!=raw: raise ValueError('manifest integrity mismatch')
    if m['v']!=1 or set(m['pages'])!=set('ABC'): raise ValueError('unsupported manifest')
    return m,observations,expected

def reconcile(m,observations):
    tasks={t['id']:t for t in m['tasks']}; result={}; visiting=set()
    def compute(tid):
        if tid in result: return result[tid]['state']
        if tid in visiting: raise ValueError('cyclic dependency')
        visiting.add(tid); t=tasks[tid]; bypage={p:rows.index(tid) for p,rows in m['pages'].items() if tid in rows}
        if not bypage: raise ValueError('task has no observation slot')
        vals={p:sorted({r[i] for r in observations.get(p,set())}) for p,i in bypage.items()}
        allv={v for vs in vals.values() for v in vs}
        deps={dep:compute(dep) for dep in t['deps']}
        if {'YES','NO'}<=allv: state='CONFLICT'
        elif 'AMBIGUOUS' in allv or any(len(v)>1 for v in vals.values()): state='UNCERTAIN'
        elif any(not v for v in vals.values()): state='UNKNOWN_MISSING'
        elif 'NO' in allv: state='REJECTED'
        elif 'BLANK' in allv: state='NOT_RECORDED'
        elif any(v!='DONE' for v in deps.values()): state='BLOCKED'
        else: state='DONE'
        visiting.remove(tid); result[tid]={'state':state,'observations':vals,'dependencies':deps}; return state
    for tid in tasks: compute(tid)
    return result

def recover(paths):
    valid=[]; rejected=[]
    for path in paths:
        try: valid.append(scan(path))
        except (ValueError,KeyError,TypeError,cv2.error) as e: rejected.append({'file':str(path),'error':str(e)})
    m,obs,sha=restore(valid); states=reconcile(m,obs)
    return {'manifest':m,'sha256':sha,'received_pages':sorted(obs),'missing_pages':sorted(set('ABC')-obs.keys()),'rejected_images':rejected,'states':states,'authorization':states['T03']['state']=='DONE','integrity':'HASH_MATCH_NOT_AUTHENTICATED'}

def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='cmd',required=True); gen=sub.add_parser('generate'); gen.add_argument('out'); gen.add_argument('--case',default='GP-001'); gen.add_argument('--demo',action='store_true'); rec=sub.add_parser('recover'); rec.add_argument('images',nargs='+'); rec.add_argument('--out'); a=p.parse_args()
    if a.cmd=='generate': generate(a.out,a.case,a.demo); print('Pages written to',a.out)
    else:
        try: report=recover(a.images)
        except (ValueError,KeyError,TypeError,zlib.error) as e: p.exit(2,f'RECOVERY REFUSED: {e}\n')
        text=json.dumps(report,indent=2); print(text)
        if a.out: Path(a.out).write_text(text+'\n',encoding='utf-8')
if __name__=='__main__': main()
