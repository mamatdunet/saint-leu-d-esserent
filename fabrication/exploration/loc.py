# localisation grossiere d'un cliche : correlation de contours avec essai des rotations, echelles et miroir
from blk import *
def ed(a,s=1.2):
    a=cv2.GaussianBlur(a.astype(np.float32),(0,0),s); g=np.hypot(cv2.Sobel(a,cv2.CV_32F,1,0),cv2.Sobel(a,cv2.CV_32F,0,1)); return g/(cv2.blur(g,(41,41))+1)
def locate(n,tag='onow',R=2200,gs=2.0,native=0.345,scales=(0.30,0.34,0.38,0.42),step=6):
    REF=ref(tag); c=GC[n]; r0=int((RY1-(c[1]+R))/0.5); c0=int((c[0]-R-RX0)/0.5); k=int(gs/0.5)
    rc=np.asarray(REF[max(r0,0):r0+int(2*R/0.5),max(c0,0):c0+int(2*R/0.5)]); rc=cv2.resize(rc,(rc.shape[1]//k,rc.shape[0]//k),interpolation=cv2.INTER_AREA); fr=ed(rc)
    im=small(n); cx,cy=CEN[n]/S; best=(0,)
    for mir in (0,1):
        for sc in scales:        # m par pixel du petit cliche
            for ang in range(0,360,step):
                f=sc/gs; a=np.deg2rad(ang); ca,sa=np.cos(a)*f,np.sin(a)*f; T=240
                A=np.array([[ca,-sa],[sa,ca]])@np.diag([-1.0 if mir else 1.0,1.0]); M=np.c_[A,[T/2,T/2]-A@[cx,cy]]
                t=cv2.warpAffine(im,M,(T,T),flags=cv2.INTER_AREA); m=cv2.matchTemplate(fr,ed(t),cv2.TM_CCOEFF_NORMED); _,mx,_,loc=cv2.minMaxLoc(m)
                if mx>best[0]: best=(mx,mir,sc,ang,loc[0]+T/2,loc[1]+T/2); 
    mx,mir,sc,ang,x,y=best; X=max(c0,0)*0.5+RX0+x*gs; Y=RY1-max(r0,0)*0.5-y*gs
    return dict(n=n,score=round(float(mx),3),miroir=mir,echelle=sc,angle=ang,X=round(X),Y=round(Y),dX=round(X-c[0]),dY=round(Y-c[1]))
if __name__=='__main__':
    for n in map(int,sys.argv[2:]): print(locate(n,sys.argv[1]),flush=True)
