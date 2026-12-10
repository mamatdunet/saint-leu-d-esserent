# brouillon a 1 m a partir des affines, puis comparaison par blocs avec une reference (contours)
from blk import *
RES=1.0; Wd=int((RX1-RX0)/RES); Hd=int((RY1-RY0)/RES)
def feat(im):
    im=cv2.GaussianBlur(im.astype(np.float32),(0,0),1.5)
    gx=cv2.Sobel(im,cv2.CV_32F,1,0); gy=cv2.Sobel(im,cv2.CV_32F,0,1)
    g=np.sqrt(gx*gx+gy*gy); g=g/(cv2.GaussianBlur(g,(0,0),40)+5.0)
    return np.clip(g,0,4)
def blockmatch(dr,rf,valid,step,Tt,Sr):
    fd=feat(dr); fr=feat(rf); H,Wi=dr.shape; out=[]
    for y in range(Tt+Sr,H-Tt-Sr,step):
        for x in range(Tt+Sr,Wi-Tt-Sr,step):
            if valid[y-Tt:y+Tt,x-Tt:x+Tt].mean()<0.98: continue
            t=fd[y-Tt:y+Tt,x-Tt:x+Tt]
            if t.std()<0.15: continue
            s=fr[y-Tt-Sr:y+Tt+Sr,x-Tt-Sr:x+Tt+Sr]
            r=cv2.matchTemplate(s,t,cv2.TM_CCOEFF_NORMED); _,mx,_,loc=cv2.minMaxLoc(r)
            r2=r.copy(); cv2.circle(r2,loc,12,-1,-1); m2=r2.max(); lx,ly=loc; dx=dy=0.0
            if 0<lx<r.shape[1]-1 and 0<ly<r.shape[0]-1:
                a,b,c=r[ly,lx-1],r[ly,lx],r[ly,lx+1]; dx=0.5*(a-c)/(a-2*b+c+1e-9)
                a,b,c=r[ly-1,lx],r[ly,lx],r[ly+1,lx]; dy=0.5*(a-c)/(a-2*b+c+1e-9)
            out.append((x,y,lx+dx-Sr,ly+dy-Sr,mx,m2))
    return np.array(out)
def draft(sol):
    acc=np.zeros((Hd,Wd),np.uint8); ws=np.zeros((Hd,Wd),np.float32); best=np.full((Hd,Wd),-1,np.int16)
    for i,n in enumerate(NAMES):
        A=sol[i]; im=small(n); h,w=im.shape
        # px reduit -> px origine centre -> sol -> raster
        P=np.array([[S,0,(S-1)/2-CEN[n][0]],[0,S,(S-1)/2-CEN[n][1]],[0,0,1]])
        G=np.array([[A[0,0],A[0,1],A[0,2]+ORG[0]],[A[1,0],A[1,1],A[1,2]+ORG[1]],[0,0,1]])
        Rr=np.array([[1/RES,0,-RX0/RES],[0,-1/RES,RY1/RES],[0,0,1]])
        M2=(Rr@G@P)[:2]
        o=cv2.warpAffine(im,M2,(Wd,Hd),flags=cv2.INTER_AREA)
        fr=[v/S for v in T['fr'][n]]; wt=cv2.distanceTransform(mask(im,fr),cv2.DIST_L2,3)
        wo=cv2.warpAffine(wt,M2,(Wd,Hd),flags=cv2.INTER_LINEAR)
        u=wo>ws; acc[u]=o[u]; ws[u]=wo[u]; best[u]=i
    return acc,best
if __name__=='__main__':
    B=pickle.load(open(D+'/ba0.pkl','rb')); acc,best=draft(B['sol'])
    cv2.imwrite(D+'/draft.png',acc); np.save(D+'/draft_idx.npy',best)
    cv2.imwrite(D+'/draft_prev.jpg',cv2.resize(acc,None,fx=0.2,fy=0.2,interpolation=cv2.INTER_AREA))
    for tag in sys.argv[1:]:
        rf=cv2.resize(np.asarray(ref(tag)),(Wd,Hd),interpolation=cv2.INTER_AREA)
        m=blockmatch(acc,rf,(best>=0).astype(np.float32),100,100,180); np.save(D+'/gcp_raw_%s.npy'%tag,m)
        g=m[(m[:,4]>0.25)&(m[:,4]>1.25*m[:,5])]
        print(tag,'blocs',len(m),'retenus',len(g),'dx',np.median(g[:,2]),'dy',np.median(g[:,3]),'ecart-type',g[:,2].std(),g[:,3].std(),flush=True)
        vis=cv2.cvtColor(acc,cv2.COLOR_GRAY2BGR)
        for x,y,dx,dy,s,s2 in g: cv2.arrowedLine(vis,(int(x),int(y)),(int(x+dx),int(y+dy)),(0,0,255),5,tipLength=0.3)
        cv2.imwrite(D+'/gcp_vis_%s.jpg'%tag,cv2.resize(vis,None,fx=0.2,fy=0.2,interpolation=cv2.INTER_AREA))
