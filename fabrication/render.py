# rendu de la mosaique sur la grille commune de tuiles (12,5 cm au niveau 6), limite a la commune + marge
import functools,shutil,threading; from blk import *
from concurrent.futures import ThreadPoolExecutor
from shapely.geometry import shape,box
B=pickle.load(open(D+'/'+sys.argv[1],'rb')); CAMS=B['cams']; FS[0]=B.get('fs',1.0); RD=pickle.load(open(D+'/radio.pkl','rb'))
OUT=os.environ.get('OUT',D+'/tiles'); QJ=int(os.environ.get('QJ','88')); BUF=float(os.environ.get('BUF','300'))
NZ=int(os.environ.get("NZ","6")); RES=0.125*2**(6-NZ); TS=2048; X0,Y1=650000.0,6910000.0
COM=shape(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'commune.json')))['features'][0]['geometry']).buffer(BUF)
CNT=B.get('cnt'); USE=[i for i in range(NC) if CNT is None or CNT[i]>=int(os.environ.get('MINGCP','8'))]
ROT=[cv2.Rodrigues(c[:3])[0] for c in CAMS]; FOOT=[footprint(c) for c in CAMS]
MK=CFG.get('mark',0); TLO,THI=[float(v) for v in os.environ.get('TON','0,255').split(',')]; GAM=float(os.environ.get('GAMMA','1'))
def maps(i,bx,by):
    step=8; g=TS//step+2
    GX,GY=np.meshgrid(X0+(bx+np.arange(g)*step+0.5)*RES,Y1-(by+np.arange(g)*step+0.5)*RES); Z=demz(GX.ravel(),GY.ravel())
    uv=project(np.tile(CAMS[i],(GX.size,1)),np.c_[GX.ravel()-ORG[0],GY.ravel()-ORG[1],Z]).astype(np.float32); M=np.float32([[step,0,0],[0,step,0]])
    return (cv2.warpAffine(uv[:,0].reshape(g,g),M,(TS,TS),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),
            cv2.warpAffine(uv[:,1].reshape(g,g),M,(TS,TS),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE))
@functools.lru_cache(maxsize=14)
def load(i): return cv2.imread(D+'/src/%d.tif'%NAMES[i],0)
def flat(i,u,v):
    co=RD['ff'][RD['grp'][i]]; a=u/HALF; b=v/HALF; r=a*a+b*b
    return co[0]+co[1]*a+co[2]*b+co[3]*a*a+co[4]*a*b+co[5]*b*b+co[6]*r*r
def render(bx,by,band=24.0):
    bb=(X0+bx*RES,Y1-(by+TS)*RES,X0+(bx+TS)*RES,Y1-by*RES); cell=box(*bb)
    if not COM.intersects(cell): return None,None
    L=[]
    for i in USE:
        f=FOOT[i]
        if not (f[:,0].max()>bb[0] and f[:,0].min()<bb[2] and f[:,1].max()>bb[1] and f[:,1].min()<bb[3]): continue
        mx,my=maps(i,bx,by); valid=inside(NAMES[i],mx,my)
        if not valid.any(): continue
        nd=np.hypot(mx,my)
        if MK: nd=nd+np.clip((MK+60-nd)/20,0,1)*20000
        L.append((i,mx,my,valid,nd))
    if not L: return None,None
    ndmin=np.full((TS,TS),1e9,np.float32)
    for i,mx,my,valid,nd in L: ndmin=np.where(valid,np.minimum(ndmin,nd),ndmin)
    acc=np.zeros((TS,TS),np.float32); ws=np.zeros((TS,TS),np.float32)
    for i,mx,my,valid,nd in L:
        wt=np.clip(1-(nd-ndmin)/band,0,1)*valid
        if wt.max()<=0: continue
        cx,cy=CEN[NAMES[i]]
        o=cv2.remap(load(i),mx+np.float32(cx),my+np.float32(cy),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        g=RD['gain'][i]/np.clip(flat(i,mx,my),0.4,2.5)
        acc+=wt*o.astype(np.float32)*g; ws+=wt
    cov=ws>0
    if not COM.contains(cell):
        pm=np.zeros((TS,TS),np.uint8)
        for gm in (COM.geoms if hasattr(COM,'geoms') else [COM]):
            cv2.fillPoly(pm,[np.round(np.c_[(np.array(gm.exterior.coords)[:,0]-bb[0])/RES,(bb[3]-np.array(gm.exterior.coords)[:,1])/RES]).astype(np.int32)],255)
        cov&=pm>0
    if not cov.any(): return None,None
    out=np.zeros((TS,TS),np.uint8); out[cov]=np.clip(255.0*np.clip((acc[cov]/ws[cov]-TLO)/(THI-TLO),0,1)**GAM+0.5,1,255).astype(np.uint8)   # GAM<1 eclaircit les cliches sous-exposes
    return out,cov
IDXT={}
def save(z,x,y,img,cov):
    d='%s/%d/%d'%(OUT,z,x); os.makedirs(d,exist_ok=True)
    if cov.all(): cv2.imwrite('%s/%d.jpg'%(d,y),img,[cv2.IMWRITE_JPEG_QUALITY,QJ]); IDXT['%d/%d/%d'%(z,x,y)]=0
    else: cv2.imwrite('%s/%d.webp'%(d,y),cv2.merge([img,img,img,(cov*255).astype(np.uint8)]),[cv2.IMWRITE_WEBP_QUALITY,QJ]); IDXT['%d/%d/%d'%(z,x,y)]=1
def read(z,x,y):
    k='%d/%d/%d'%(z,x,y); p='%s/%s'%(OUT,k)
    if IDXT[k]==0: return cv2.imread(p+'.jpg',0),np.full((TS,TS),255,np.uint8)
    im=cv2.imread(p+'.webp',cv2.IMREAD_UNCHANGED); return im[:,:,0],im[:,:,3]
if __name__=='__main__':
    t0=time.time(); NT=2**NZ
    if os.path.exists(OUT): shutil.rmtree(OUT)
    mnx,mny,mxx,mxy=COM.bounds; tm=TS*RES
    blocks=[(x,y) for y in range(int((Y1-mxy)//tm),int((Y1-mny)//tm)+1) for x in range(int((mnx-X0)//tm),int((mxx-X0)//tm)+1)]
    if os.environ.get('ONLY'): blocks=[tuple(map(int,b.split('/'))) for b in os.environ['ONLY'].split(',')]
    def one(b):
        o,c=render(b[0]*TS,b[1]*TS)
        if o is not None: save(NZ,b[0],b[1],o,c)
    with ThreadPoolExecutor(int(os.environ.get('NT','3'))) as ex: list(ex.map(one,blocks))
    print('rendu',len(IDXT),'tuiles',round(time.time()-t0),'s',flush=True)
    for z in range(NZ-1,-1,-1):
        kids=[tuple(map(int,k.split('/')[1:])) for k in list(IDXT) if k.startswith('%d/'%(z+1))]
        for px,py in sorted({(x//2,y//2) for x,y in kids}):
            g=np.zeros((2*TS,2*TS),np.uint8); a=np.zeros((2*TS,2*TS),np.uint8)
            for dx in (0,1):
                for dy in (0,1):
                    if '%d/%d/%d'%(z+1,2*px+dx,2*py+dy) in IDXT:
                        im,al=read(z+1,2*px+dx,2*py+dy); g[dy*TS:(dy+1)*TS,dx*TS:(dx+1)*TS]=im; a[dy*TS:(dy+1)*TS,dx*TS:(dx+1)*TS]=al
            gf=cv2.resize(g.astype(np.float32)*(a>0),(TS,TS),interpolation=cv2.INTER_AREA); af=cv2.resize((a>0).astype(np.float32),(TS,TS),interpolation=cv2.INTER_AREA)
            cov=af>0.5
            if not cov.any(): continue
            img=np.zeros((TS,TS),np.uint8); img[cov]=np.clip(gf[cov]/af[cov]+0.5,1,255); save(z,px,py,img,cov)
    json.dump(IDXT,open(OUT+'/index.json','w'),separators=(',',':'))
    size=sum(os.path.getsize(os.path.join(r,f)) for r,_,fs in os.walk(OUT) for f in fs)
    print('termine',len(IDXT),'tuiles',round(size/2**20),'Mio',round(time.time()-t0),'s',flush=True)
