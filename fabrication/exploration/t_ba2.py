from blk import *
B=pickle.load(open(D+'/ba2.pkl','rb')); G=[(a,b,c) for a,b,c,_,_ in B['gcps']]
out=run(B['cams'],gcps=G,zpw=float(sys.argv[2]),zprior=np.full(NC,np.median(B['cams'][:,5])),zw=float(sys.argv[1]),stages=((10.,80),(3.,80)),gcp_w=0.3,gcp_hub=20.)
print('h',np.round(out['cams'][:,5]).astype(int).tolist())
z=out['X'][:,2]; zd=demz(out['X'][:,0],out['X'][:,1]); print('Z-relief mediane',np.median(z-zd),'mad',np.median(np.abs(z-zd-np.median(z-zd))),'p10,p90',np.percentile(z-zd,[10,90]))
pickle.dump(out,open(D+'/ba_t2.pkl','wb'))
