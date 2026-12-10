# calage initial d'une bande isolee : appuis par correlation a 1 m, cliche par cliche, filtres par coherence
import st2; from st2 import *
B=pickle.load(open(D+'/ba0.pkl','rb')); sol=B['sol']
cams=np.array([cam_from_ground(GRID@A[:,:2].T+A[:,2]+ORG[:2]) for A in sol]); G=[]
for tag in sys.argv[1:]:
    g=pickle.load(open(D+'/g_%s.pkl'%tag,'rb'))
    for n in NAMES:
        gn=[x for x in g if x[0]==n]
        if len(gn)<5: continue
        d=np.array([[x[3],x[4]] for x in gn]); md=np.median(d,0); mad=np.median(np.abs(d-md),0)
        if mad.max()>8: continue
        G+=[(x[0],x[1],x[2]) for x,dd in zip(gn,d) if np.all(np.abs(dd-md)<3*mad+4)]
print('appuis gardes',len(G),np.bincount([IDX[x[0]] for x in G],minlength=NC).tolist())
zp=np.full(NC,np.median(cams[:,5]))
out=run(cams,gcps=G,zprior=zp,zpw=0.05,zw=ZW,stages=((60.,25),(10.,40),(3.,60)),gcp_w=GW,gcp_hub=40.,verbose=1)
stats(out,'bande'); print('ecart appuis m: mediane %.2f p90 %.2f'%(np.median(out['gcp_err'])*GSD,np.percentile(out['gcp_err'],90)*GSD))
out['fs']=FS[0]; pickle.dump(out,open(D+'/ba1.pkl','wb'))
