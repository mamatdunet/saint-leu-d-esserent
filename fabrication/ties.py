# points de liaison SIFT entre cliches voisins
import itertools; from com import *
from concurrent.futures import ThreadPoolExecutor
NAMES=sorted(n for n in FP if os.path.exists(D+'/src/%d.tif'%n))
def feats(n):
    im=small(n); fr=frame(im); m=mask(im,fr)
    sift=cv2.SIFT_create(nfeatures=12000,contrastThreshold=0.025)
    cl=cv2.createCLAHE(3.0,(8,8)).apply(im)
    k,d=sift.detectAndCompute(cl,m)
    d=d/(d.sum(1,keepdims=True)+1e-7); d=np.sqrt(d).astype(np.float32)
    return n,np.float32([q.pt for q in k])*S+(S-1)/2,d,[v*S for v in fr]
def match(a,b):
    fl=cv2.FlannBasedMatcher(dict(algorithm=1,trees=4),dict(checks=64))
    m=fl.knnMatch(F[a][1],F[b][1],k=2); g=[x for x,y in m if x.distance<0.75*y.distance]
    if len(g)<30: return a,b,len(g),0,None
    pa=np.float32([F[a][0][x.queryIdx] for x in g]); pb=np.float32([F[b][0][x.trainIdx] for x in g])
    # focale longue, terrain presque plan : homographie large puis fondamentale
    Fm,inl=cv2.findFundamentalMat(pa,pb,cv2.FM_RANSAC,6.0,0.999)
    if Fm is None: return a,b,len(g),0,None
    inl=inl.ravel().astype(bool)
    Hm,inh=cv2.findHomography(pa,pb,cv2.RANSAC,60.0)
    if Hm is not None: inl&=inh.ravel().astype(bool)
    ia=np.array([x.queryIdx for x in g])[inl]; ib=np.array([x.trainIdx for x in g])[inl]
    return a,b,len(g),int(inl.sum()),(ia,ib)
if __name__=='__main__':
    with ThreadPoolExecutor(int(os.environ.get('NT','4'))) as p: R=list(p.map(feats,NAMES))
    F={n:(pts,d) for n,pts,d,fr in R}; FR={n:fr for n,pts,d,fr in R}
    print('points',{n:len(F[n][0]) for n in NAMES},flush=True)
    cen={n:np.array(FP[n]['c'])[:-1].mean(0) for n in NAMES}; size=np.sqrt(np.mean([cv2.contourArea(np.float32(FP[n]['c'])) for n in NAMES]))
    jobs=[(a,b) for a,b in itertools.combinations(NAMES,2) if np.linalg.norm(cen[a]-cen[b])<0.85*size]
    print('paires candidates',len(jobs),'taille',round(size),flush=True)
    with ThreadPoolExecutor(int(os.environ.get('NT','4'))) as p: R=list(p.map(lambda j:match(*j),jobs))
    pairs={}
    for a,b,ng,ni,r in R:
        if r is not None and ni>=25: pairs[(a,b)]=r
    print('paires gardees',len(pairs),'liaisons',sum(len(v[0]) for v in pairs.values()))
    deg={n:sum(1 for k in pairs if n in k) for n in NAMES}; print('degre',deg)
    pickle.dump(dict(pts={n:F[n][0] for n in F},pairs=pairs,fr=FR),open(D+'/ties.pkl','wb'))
