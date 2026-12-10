import st2; from st2 import *
B=pickle.load(open(D+'/ba0.pkl','rb')); sol=B['sol']
cams=np.array([cam_from_ground(GRID@A[:,:2].T+A[:,2]+ORG[:2]) for A in sol])
for tag in sys.argv[1:]:
    G=collect(cams,ref(tag),res=1.0,step=80,Tt=100,Sr=90,minscore=0.2)
    for n in NAMES:
        d=np.array([[g[3],g[4]] for g in G if g[0]==n])
        if len(d)>2: print(tag,n,len(d),'mediane',np.round(np.median(d,0)).tolist(),'mad',np.round(np.median(np.abs(d-np.median(d,0)),0)).tolist())
    pickle.dump(G,open(D+'/g_%s.pkl'%tag,'wb'))
