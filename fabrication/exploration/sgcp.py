# appuis directs cliche par cliche : points SIFT entre le cliche (pre-redresse par son affine) et une mosaique de reference
import st2; from st2 import *
tag=sys.argv[1]; REF=ref(tag); B=pickle.load(open(D+'/ba0.pkl','rb')); sol=B['sol']; res=float(os.environ.get('RES','0.5')); MG=float(os.environ.get('MG','150'))
sift=cv2.SIFT_create(8000,contrastThreshold=0.02); cl=cv2.createCLAHE(3.0,(8,8)); bf=cv2.BFMatcher()
gcps=[]; cams=[]; nb={}
for i,n in enumerate(NAMES):
    A=sol[i]; gr=GRID@A[:,:2].T+A[:,2]+ORG[:2]; mn=np.floor(gr.min(0)/10)*10-MG; mx=np.ceil(gr.max(0)/10)*10+MG
    mn=np.maximum(mn,[RX0,RY0]); mx=np.minimum(mx,[RX1,RY1]); w=int((mx[0]-mn[0])/res); h=int((mx[1]-mn[1])/res)
    # sol : pixel centre -> sol ; matrice petit cliche -> grille de reference
    cx,cy=CEN[n]; P=np.array([[S,0,-cx],[0,S,-cy],[0,0,1.]]); G=np.array([[1/res,0,(ORG[0]-mn[0])/res],[0,-1/res,(mx[1]-ORG[1])/res],[0,0,1.]])@np.vstack([A,[0,0,1]])@P
    im=small(n); o=cv2.warpAffine(im,G[:2],(w,h),flags=cv2.INTER_AREA)
    rc=np.asarray(REF[int((RY1-mx[1])/0.5):int((RY1-mx[1])/0.5)+int(h*res/0.5),int((mn[0]-RX0)/0.5):int((mn[0]-RX0)/0.5)+int(w*res/0.5)]); rc=cv2.resize(rc,(w,h),interpolation=cv2.INTER_AREA)
    k1,d1=sift.detectAndCompute(cl.apply(o),(o>0).astype(np.uint8)*255); k2,d2=cv2.SIFT_create(20000,contrastThreshold=0.02).detectAndCompute(cl.apply(rc),(rc>0).astype(np.uint8)*255)
    if d1 is None or d2 is None or len(k1)<20 or len(k2)<20: nb[n]=0; cams.append(cam_from_ground(gr)); continue
    mm=[a for a,b in bf.knnMatch(d1,d2,k=2) if a.distance<0.8*b.distance]
    p1=np.float32([k1[m.queryIdx].pt for m in mm]); p2=np.float32([k2[m.trainIdx].pt for m in mm]); ok=np.linalg.norm(p1-p2,axis=1)<(MG+50)/res; p1=p1[ok]; p2=p2[ok]
    Mx,inl=(None,None) if len(p1)<6 else cv2.estimateAffine2D(p1,p2,method=cv2.RANSAC,ransacReprojThreshold=4.0/res,maxIters=5000)
    ni=0 if inl is None else int(inl.sum()); nb[n]=ni
    if ni<12: cams.append(cam_from_ground(gr)); continue
    q=inl.ravel()>0; Gi=np.linalg.inv(G)
    sm=np.c_[p1[q],np.ones(q.sum())]@Gi.T; px=sm[:,:2]*S-CEN[n]
    TX=mn[0]+p2[q][:,0]*res; TY=mx[1]-p2[q][:,1]*res; TZ=demz(TX,TY)
    for a,b,c,d in zip(px,TX,TY,TZ): gcps.append((n,a,np.array([b,c,float(d)])))
    # sol corrige par l'affine estimee
    gg=np.c_[(gr[:,0]-mn[0])/res,(mx[1]-gr[:,1])/res,np.ones(len(gr))]@np.vstack([Mx,[0,0,1]]).T
    cams.append(cam_from_ground(np.c_[mn[0]+gg[:,0]*res,mx[1]-gg[:,1]*res]))
print('appuis par cliche',nb,flush=True); print('decalages',{n:np.round(c[3:5]+ORG[:2]-GC[n]).astype(int).tolist() for n,c in zip(NAMES,cams)})
cams=np.array(cams); zp=np.full(NC,np.median(cams[:,5])); print('hauteurs initiales',np.round(cams[:,5]).astype(int).tolist())
if len(gcps)==0: sys.exit('aucun appui')
out=run(cams,gcps=gcps,zprior=zp,zpw=float(os.environ.get('ZPW','0.05')),zw=ZW,stages=((60.,25),(10.,40),(3.,60)),gcp_w=GW,gcp_hub=40.,verbose=1)
stats(out,'direct'); print('ecart appuis m: mediane %.2f p90 %.2f'%(np.median(out['gcp_err'])*GSD,np.percentile(out['gcp_err'],90)*GSD))
out['fs']=FS[0]; pickle.dump(out,open(D+'/ba1.pkl','wb'))
