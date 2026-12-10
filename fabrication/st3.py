# appuis cliche par cliche sur une ou plusieurs references (nom:poids:rayon), puis compensation ; repete
import st2; from st2 import *
def go(src,dst,specs,rounds=2,zpw=1.0,minscore=0.3):
    out=pickle.load(open(D+'/'+src,'rb')); FS[0]=out.get('fs',1.0)
    for k in range(rounds):
        G=[]
        for tag,w,Sr in specs:
            g=collect(out['cams'],ref(tag),Sr=int(Sr) if k else int(Sr)*2,minscore=minscore); G+=[(a,b,c,float(w)) for a,b,c,_,_ in g]
            if float(w)>=0.99: cnt=np.bincount([IDX[x[0]] for x in g],minlength=NC)
        zc=out['cams'][:,5]; zp=np.full(NC,np.median(zc))
        out=run(out['cams'],gcps=G,zprior=zp,zpw=zpw,zw=ZW,stages=((10.,30),(3.,50)),gcp_w=GW,gcp_hub=25.)
        stats(out,'tour %d'%k); print('ecart appuis m: mediane %.2f p90 %.2f'%(np.median(out['gcp_err'])*GSD,np.percentile(out['gcp_err'],90)*GSD),flush=True)
        out['cnt']=np.bincount([IDX[x[0]] for x in G],minlength=NC); out['gcps']=G; out['fs']=FS[0]; pickle.dump(out,open(D+'/'+dst,'wb'))
if __name__=='__main__':
    go(sys.argv[1],sys.argv[2],[a.split(':') for a in sys.argv[3:]],rounds=int(os.environ.get('ROUNDS','2')),zpw=float(os.environ.get('ZPW','1.0')))
