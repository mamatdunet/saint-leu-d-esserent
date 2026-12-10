# luminosite : vignettage moyen par sens de vol, puis un gain par cliche (zones communes)
from blk import *
B=pickle.load(open(D+'/'+sys.argv[1],'rb')); CAMS=B['cams']; FS[0]=B.get('fs',1.0)
SZ=128; Q=2*HALF/0.95/SZ   # grille film centree sur le point principal
def film(n):
    im=small(n).astype(np.float32); cx,cy=CEN[n]
    M=np.float32([[Q/S,0,(cx-SZ/2*Q)/S],[0,Q/S,(cy-SZ/2*Q)/S]])
    o=cv2.warpAffine(cv2.blur(im,(int(Q/S),int(Q/S))),M,(SZ,SZ),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
    u=(np.arange(SZ)+0.5-SZ/2)*Q; U,V=np.meshgrid(u,u); return o,inside(n,U,V),U,V
FT=[footprint(c) for c in CAMS]; DV=np.array([f[1]-f[0] for f in FT]); ax=np.argmax(np.abs(np.median(np.abs(DV),0))); grp=(DV[:,ax]<0).astype(int); print('groupes',np.bincount(grp))
ff=[]
for g in (0,1):
    acc=np.zeros((SZ,SZ)); cnt=np.zeros((SZ,SZ))
    for i,n in enumerate(NAMES):
        if grp[i]!=g: continue
        o,v,U,V=film(n); m=o[v].mean(); acc+=np.where(v,np.log(np.maximum(o,1)/m),0); cnt+=v
    if cnt.max()<3: ff.append([1,0,0,0,0,0,0]); continue
    ok=cnt>=max(3,cnt.max()*0.5); a=U/HALF; b=V/HALF; r2=a*a+b*b
    BAS=np.stack([np.ones_like(a),a,b,a*a,a*b,b*b,r2*r2],-1)
    co=np.linalg.lstsq(BAS[ok],np.exp(acc[ok]/cnt[ok]),rcond=None)[0]; ff.append(co.tolist()); fit=BAS@co
    print('groupe',g,'vignettage min/max',fit[ok].min(),fit[ok].max())
def flat(g,u,v):
    co=ff[g]; a=u/HALF; b=v/HALF; r=a*a+b*b
    return co[0]+co[1]*a+co[2]*b+co[3]*a*a+co[4]*a*b+co[5]*b*b+co[6]*r*r
# gains : moyennes sur les recouvrements a 4 m
res=4.0; Wd=int((RX1-RX0)/res); Hd=int((RY1-RY0)/res); L=[]
for i,n in enumerate(NAMES):
    f=footprint(CAMS[i]); mn=np.maximum(np.floor(f.min(0)/res)*res-8,[RX0,RY0]); mx=np.minimum(np.ceil(f.max(0)/res)*res+8,[RX1,RY1])
    o,valid,nd=ortho(n,CAMS[i],(mn[0],mn[1],mx[0],mx[1]),res)
    # coordonnees film pour le vignettage
    x0,y0,x1,y1=mn[0],mn[1],mx[0],mx[1]; GX,GY=np.meshgrid(x0+(np.arange(o.shape[1])+0.5)*res,y1-(np.arange(o.shape[0])+0.5)*res)
    uv=project(np.tile(CAMS[i],(GX.size,1)),np.c_[GX.ravel()-ORG[0],GY.ravel()-ORG[1],demz(GX.ravel(),GY.ravel())])
    fl=flat(grp[i],uv[:,0],uv[:,1]).reshape(o.shape)
    L.append((int((x0-RX0)/res),int((RY1-y1)/res),cv2.blur(o.astype(np.float32),(5,5))/np.clip(fl,0.4,2.5),valid))
rows=[];rhs=[]
for i in range(NC):
    for j in range(i+1,NC):
        ci,ri,oi,vi=L[i]; cj,rj,oj,vj=L[j]
        c0=max(ci,cj); r0=max(ri,rj); c1=min(ci+oi.shape[1],cj+oj.shape[1]); r1=min(ri+oi.shape[0],rj+oj.shape[0])
        if c1-c0<20 or r1-r0<20: continue
        a=oi[r0-ri:r1-ri,c0-ci:c1-ci]; b=oj[r0-rj:r1-rj,c0-cj:c1-cj]; m=vi[r0-ri:r1-ri,c0-ci:c1-ci]&vj[r0-rj:r1-rj,c0-cj:c1-cj]&(a>8)&(b>8)
        if m.sum()<400: continue
        w=np.sqrt(m.sum())/50; rows.append((i,j,w)); rhs.append(np.log(np.median(b[m])/np.median(a[m]))*w)
A=np.zeros((len(rows)+NC,NC)); y=np.zeros(len(rows)+NC)
for k,(i,j,w) in enumerate(rows): A[k,i]=w; A[k,j]=-w; y[k]=rhs[k]
A[len(rows):]=np.eye(NC)*0.05
gain=np.exp(np.linalg.lstsq(A,y,rcond=None)[0]); print('gains',gain.min(),gain.max(),'paires',len(rows))
pickle.dump(dict(ff=ff,grp=grp.tolist(),gain=gain.tolist()),open(D+'/radio.pkl','wb'))
