# assemble des tuiles (niveau z) en reference a 0,5 m sur l'emprise de travail ; controle par correlation avec une autre reference
import sys,os,json,numpy as np,cv2
W=os.environ.get('TRAVAIL','travail')
RX0,RY0,RX1,RY1=651500,6899000,662000,6907000
def assemble(d,z,tag):
    idx=json.load(open(d+'/index.json')); res=0.125*2**(6-z); TS=2048; out=np.zeros((16000,21000),np.uint8)
    for k,t in idx.items():
        zz,x,y=map(int,k.split('/'))
        if zz!=z: continue
        im=cv2.imread('%s/%s.%s'%(d,k,'webp' if t else 'jpg'),cv2.IMREAD_UNCHANGED)
        if im.ndim==3: im=np.where(im[:,:,3]>0,im[:,:,0],0).astype(np.uint8)
        n=int(TS*res/0.5); im=cv2.resize(im,(n,n),interpolation=cv2.INTER_AREA)
        c0=int((650000+x*TS*res-RX0)/0.5); r0=int((RY1-(6910000-y*TS*res))/0.5)
        cc0=max(c0,0); rr0=max(r0,0); cc1=min(c0+n,21000); rr1=min(r0+n,16000)
        if cc1>cc0 and rr1>rr0: out[rr0:rr1,cc0:cc1]=im[rr0-r0:rr1-r0,cc0-c0:cc1-c0]
    np.save(W+'/ref/%s.npy'%tag,out); return out
def edges(a):
    a=cv2.GaussianBlur(a.astype(np.float32),(0,0),1.5); g=np.hypot(cv2.Sobel(a,cv2.CV_32F,1,0),cv2.Sobel(a,cv2.CV_32F,0,1)); return g/(cv2.blur(g,(61,61))+2)
def check(ta,tb,cell=600,sr=24):
    A=np.load(W+'/ref/%s.npy'%ta,mmap_mode='r'); B=np.load(W+'/ref/%s.npy'%tb,mmap_mode='r'); R=[]
    for r in range(sr,16000-cell-sr,cell):
        for c in range(sr,21000-cell-sr,cell):
            a=np.array(A[r:r+cell,c:c+cell]); b=np.array(B[r-sr:r+cell+sr,c-sr:c+cell+sr])
            if (a==0).mean()>0.05 or (b==0).mean()>0.05: continue
            m=cv2.matchTemplate(edges(b),edges(a),cv2.TM_CCOEFF_NORMED); _,mx,_,loc=cv2.minMaxLoc(m)
            if mx>0.12: R.append((c,r,(loc[0]-sr)*0.5,(loc[1]-sr)*0.5,mx))
    R=np.array(R); d=np.hypot(R[:,2],R[:,3])
    print(ta,'vs',tb,': cellules',len(R),'decalage median dx %.2f dy %.2f m | norme mediane %.2f p75 %.2f p90 %.2f'%(np.median(R[:,2]),np.median(R[:,3]),np.median(d),np.percentile(d,75),np.percentile(d,90)))
    return R
if __name__=='__main__':
    if sys.argv[1]=='a': assemble(sys.argv[2],int(sys.argv[3]),sys.argv[4])
    else: check(sys.argv[2],sys.argv[3])
