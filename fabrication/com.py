# commun a toutes les etapes ; la mission est choisie par la variable M (m56, m68, m81...)
import cv2,numpy as np,json,os,pickle,sys
cv2.setNumThreads(1)
W=os.environ.get('TRAVAIL','travail')   # dossier de travail (scans, references, resultats)
M=os.environ.get('M','m56'); D=W+'/'+M
CFG={ # focale (mm), pas du scan (mm), reduction pour les calculs, marges du masque utile (g,d,h,b en fraction du cadre), coin a exclure
 'm56':dict(f=502.48,pix=0.021167,S=4.0,mg=(0.03,0.07,0.12,0.10),zpw=0.3,mark=280),
 'm68':dict(f=209.94,pix=0.021167,S=3.0,mg=(0.04,0.04,0.04,0.04)),
 'm81':dict(f=152.04,pix=0.021167,S=3.0,mg=(0.04,0.04,0.04,0.04)),
 'm93':dict(f=88.08,pix=0.021167,S=3.0,mg=(0.05,0.05,0.05,0.05),cadre=10809),   # cadre : cote du cadre en px du scan, pour les cliches sombres
}[M]
S=CFG['S']; FPX=CFG['f']/CFG['pix']
FP={int(k):v for k,v in json.load(open(D+'/all.json')).items()}
RX0,RY0,RX1,RY1=651500.0,6899000.0,662000.0,6907000.0
ORG=np.array([657000.,6902500.,0.])
DEM=np.load(W+'/ref/dem.npy'); DH,DW=DEM.shape
def demz(X,Y):
    X=np.asarray(X,float);Y=np.asarray(Y,float)
    r=np.clip((RY1-Y)/5.0-0.5,0,DH-1.001);c=np.clip((X-RX0)/5.0-0.5,0,DW-1.001)
    r0=r.astype(int);c0=c.astype(int);fr=r-r0;fc=c-c0
    return DEM[r0,c0]*(1-fr)*(1-fc)+DEM[r0,c0+1]*(1-fr)*fc+DEM[r0+1,c0]*fr*(1-fc)+DEM[r0+1,c0+1]*fr*fc
def small(n):
    f=D+'/small/%d.png'%n
    if not os.path.exists(f):
        os.makedirs(D+'/small',exist_ok=True)
        im=cv2.imread(D+'/src/%d.tif'%n,0); cv2.imwrite(f,cv2.resize(im,(int(round(im.shape[1]/S)),int(round(im.shape[0]/S))),interpolation=cv2.INTER_AREA))
    return cv2.imread(f,0)
def frame(im,thr=35):
    """cadre photo dans l'image reduite: (x0,x1,y0,y1)"""
    if CFG.get('cadre'): return CADRES[im.shape+(int(im[::97,::89].sum()),)]
    h,w=im.shape; b=cv2.blur(im,(9,9))
    col=np.median(b[h//4:3*h//4],0); row=np.median(b[:,w//4:3*w//4],1)
    def edges(v):
        ok=np.where(v>thr)[0]; return int(ok[0]),int(ok[-1])
    return (*edges(col),*edges(row))
def cadres_sombres():
    """cliches sous-exposes : seuil relatif, puis cote connu du cadre pour rattraper le bord mal vu (par mission d'origine)"""
    c=CFG['cadre']/S; R={}
    for n in sorted(FP):
        im=small(n); h,w=im.shape; b=cv2.blur(im,(9,9)); e=[]
        for v in (np.percentile(b[h//6:5*h//6],85,axis=0),np.percentile(b[:,w//6:5*w//6],85,axis=1)):
            lo=np.percentile(v,2); ok=np.where(v>lo+0.35*(np.median(v)-lo))[0]; e+=[int(ok[0]),int(ok[-1])]
        R[n]=(im.shape+(int(im[::97,::89].sum()),),e)
    for g in {n//1000 for n in R}:
        ns=[n for n in R if n//1000==g]; bon=[n for n in ns if abs(R[n][1][1]-R[n][1][0]-c)<8]
        m0=np.median([R[n][1][0] for n in bon]); m1=np.median([R[n][1][1] for n in bon])
        for n in ns:
            x0,x1,y0,y1=R[n][1]
            if abs(x1-x0-c)>=8:
                if abs(x0-m0)<=abs(x1-m1): x1=x0+c
                else: x0=x1-c
            R[n]=(R[n][0],(int(x0),int(round(x1)),y0,int(round(y0+c))))
    return {k:v for k,v in R.values()},{n:v[1] for n,v in R.items()}
def mask(im,fr):
    x0,x1,y0,y1=fr; a,b,c,d=CFG['mg']; w=x1-x0; h=y1-y0
    m=np.zeros(im.shape,np.uint8); m[int(y0+c*h):int(y1-d*h),int(x0+a*w):int(x1-b*w)]=255
    return m
def ref(tag):
    return np.load(W+'/ref/%s.npy'%tag,mmap_mode='r')

if CFG.get('cadre'): CADRES,CADRE_N=cadres_sombres()
