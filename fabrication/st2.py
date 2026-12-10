# calage : appuis du brouillon -> cameras -> compensation, puis appuis cliche par cliche a 50 cm
import blk; from blk import *; from draft import feat,blockmatch,RES as DRES
from scipy.interpolate import RBFInterpolator; from scipy.spatial import cKDTree
GSD=float(os.environ.get('GSD','0.11'))
def filt(m,minscore=0.25,ratio=1.25,k=8,tol=6.0):
    g=m[(m[:,4]>minscore)&(m[:,4]>ratio*m[:,5])]
    for _ in range(3):
        d,ii=cKDTree(g[:,:2]).query(g[:,:2],k=k+1); g=g[np.linalg.norm(g[:,2:4]-np.median(g[ii[:,1:],2:4],axis=1),axis=1)<tol]
    return g
def collect(cams,REF,res=0.5,step=120,Tt=120,Sr=40,minscore=0.3,rr=0.5):
    gcps=[]; stats=[]
    for i,n in enumerate(NAMES):
        f=footprint(cams[i]); mn=np.maximum(np.floor(f.min(0)/10)*10-40,[RX0,RY0]); mx=np.minimum(np.ceil(f.max(0)/10)*10+40,[RX1,RY1])
        if (mx-mn).min()<400: stats.append((n,-1)); continue
        o,valid,nd=ortho(n,cams[i],(mn[0],mn[1],mx[0],mx[1]),res)
        rc=np.asarray(REF[int((RY1-mx[1])/rr):int((RY1-mn[1])/rr),int((mn[0]-RX0)/rr):int((mx[0]-RX0)/rr)])
        if rc.shape!=o.shape: rc=cv2.resize(rc,(o.shape[1],o.shape[0]),interpolation=cv2.INTER_AREA)
        v=(valid&(cv2.erode((rc>0).astype(np.uint8),np.ones((7,7),np.uint8))>0)).astype(np.float32)
        m=blockmatch(o,rc,v,step,Tt,Sr)
        if len(m)==0: stats.append((n,0)); continue
        g=m[(m[:,4]>minscore)&(m[:,4]>1.2*m[:,5])&(np.abs(m[:,2])<Sr-2)&(np.abs(m[:,3])<Sr-2)]
        for x,y,dx,dy,s,s2 in g:
            GX=mn[0]+(x+0.5)*res; GY=mx[1]-(y+0.5)*res
            px=project(cams[i][None],np.array([[GX-ORG[0],GY-ORG[1],float(demz(GX,GY))]]))[0]
            TX=GX+dx*res; TY=GY-dy*res; gcps.append((n,px,np.array([TX,TY,float(demz(TX,TY))]),dx*res,-dy*res))
        stats.append((n,len(g)))
    d=np.array([[g[3],g[4]] for g in gcps]); print(dict(stats)); print('appuis',len(gcps),'decalage median',np.median(d,0),'p90',np.percentile(np.linalg.norm(d,axis=1),90),flush=True)
    return gcps
def refine(out,REF,rounds,mincnt=15,gcp_w=0.3):
    for k,Sr in enumerate(rounds):
        G=collect(out['cams'],REF,Sr=Sr)
        cnt=np.bincount([IDX[g[0]] for g in G],minlength=NC); good=np.where(cnt>=mincnt)[0]
        zc=out['cams'][:,5]; zp2=np.array([zc[good[np.argmin(np.abs(good-i))]] for i in range(NC)]); zw_=np.where(cnt>=mincnt,0.02,5.0)
        if CFG.get('zpw'): zp2=np.full(NC,np.median(zc[good])); zw_=np.where(cnt>=mincnt,CFG['zpw'],5.0)
        out=run(out['cams'],gcps=[(a,b,c) for a,b,c,_,_ in G],zprior=zp2,zpw=zw_,stages=((10.,25),(3.,40)),gcp_w=gcp_w,gcp_hub=20.)
        print('ecart appuis m: mediane',np.median(out['gcp_err'])*GSD,'p90',np.percentile(out['gcp_err'],90)*GSD)
        print('hauteur',np.round(out['cams'][:,5]).astype(int).tolist(),flush=True)
        out['cnt']=cnt; out['gcps']=G
    return out
def stats(out,tag=''):
    z=out['X'][:,2]; zd=demz(out['X'][:,0],out['X'][:,1]); print(tag,'liaisons px: mediane %.2f p90 %.2f | Z-relief mediane %.1f mad %.1f | hauteurs %d..%d'%(np.median(out['tie_err']),np.percentile(out['tie_err'],90),np.median(z-zd),np.median(np.abs(z-zd-np.median(z-zd))),out['cams'][:,5].min(),out['cams'][:,5].max()),flush=True)
ZW=0.05; GW=float(os.environ.get('GW','0.03'))
if __name__=='__main__':
    tag=sys.argv[1]; REF=ref(tag)
    B=pickle.load(open(D+'/ba0.pkl','rb')); sol=B['sol']; idx=np.load(D+'/draft_idx.npy')
    g=filt(np.load(D+'/gcp_raw_%s.npy'%tag)); print('appuis gardes',len(g))
    gx=RX0+(g[:,0]+0.5)*DRES; gy=RY1-(g[:,1]+0.5)*DRES; tx=gx+g[:,2]*DRES; ty=gy-g[:,3]*DRES
    rbf=RBFInterpolator(np.c_[gx,gy],np.c_[g[:,2],-g[:,3]]*DRES,kernel='thin_plate_spline',smoothing=len(g)*20.0)
    gcps=[]
    for X,Y,TX,TY,cx,cy in zip(gx,gy,tx,ty,g[:,0].astype(int),g[:,1].astype(int)):
        i=idx[cy,cx]; A=sol[i]; p=np.linalg.solve(A[:,:2],np.array([X,Y])-ORG[:2]-A[:,2])
        gcps.append((NAMES[i],p,np.array([TX,TY,float(demz(TX,TY))])))
    best=None
    for fs in [float(v) for v in os.environ.get('FSCAN','1.0').split(',')]:
        FS[0]=fs; cams=[]
        for A in sol:
            gr=GRID@A[:,:2].T+A[:,2]+ORG[:2]; cams.append(cam_from_ground(gr+rbf(gr)))
        cams=np.array(cams); zp=np.full(len(cams),np.median(cams[:,5]))
        out=run(cams,gcps=gcps,zprior=zp,zpw=0.3,zw=ZW,stages=((60.,25),(10.,40),(3.,60)),gcp_w=GW,gcp_hub=40.,verbose=1)
        stats(out,'focale x%.3f'%fs); c=np.median(out['tie_err'])
        if best is None or c<best[0]: best=(c,fs,out)
    FS[0]=best[1]; out=best[2]; out['fs']=FS[0]; pickle.dump(out,open(D+'/ba1.pkl','wb'))
