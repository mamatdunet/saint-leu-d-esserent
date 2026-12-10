# 1956 : la croix noire gravee au centre du cliche donne le point principal
from com import *
from concurrent.futures import ThreadPoolExecutor
T=pickle.load(open(D+'/ties.pkl','rb')); NAMES=sorted(T['pts'])
L=195; th=5; tp=np.full((2*L+40,2*L+40),1.0,np.float32); c=L+20
tp[c-th:c+th+1,c-L:c+L+1]=0; tp[c-L:c+L+1,c-th:c+th+1]=0
def find(n):
    im=cv2.imread(D+'/src/%d.tif'%n,0); h,w=im.shape; R=1800
    reg=im[h//2-R:h//2+R,w//2-R:w//2+R].astype(np.float32)
    r=cv2.matchTemplate(reg,tp,cv2.TM_CCOEFF_NORMED); _,mx,_,loc=cv2.minMaxLoc(r)
    cx=w//2-R+loc[0]+c; cy=h//2-R+loc[1]+c
    return n,cx,cy,mx,im[cy-250:cy+250,cx-250:cx+250].copy(),im[cy-100:cy+900,cx-900:cx+100].copy()
with ThreadPoolExecutor(4) as ex: Rr=list(ex.map(find,NAMES))
cen={}; 
for n,cx,cy,mx,cr,_ in Rr: cen[n]=(float(cx),float(cy)); print(n,cx,cy,round(mx,2),[round(v) for v in T['fr'][n]])
cv2.imwrite(D+'/cross_all.jpg',np.vstack([np.hstack([cv2.resize(r[4],(125,125)) for r in Rr[i:i+12]]+[np.zeros((125,125),np.uint8)]*(12-len(Rr[i:i+12]))) for i in range(0,len(Rr),12)]))
cv2.imwrite(D+'/circ_all.jpg',np.vstack([np.hstack([cv2.resize(r[5],(250,250)) for r in Rr[i:i+8]]+[np.zeros((250,250),np.uint8)]*(8-len(Rr[i:i+8]))) for i in range(0,len(Rr),8)]))
T['cen']=cen
for n in NAMES:
    cx,cy=cen[n]; f=T['fr'][n]; T['fr'][n]=[max(cx-7050,60.),min(cx+7050,14850.),max(cy-7050,f[2]),min(cy+7050,f[3])]
pickle.dump(T,open(D+'/ties.pkl','wb'))
