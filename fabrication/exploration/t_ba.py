from blk import *
B=pickle.load(open(D+'/ba0.pkl','rb'))
out=run(B['cams'],zpw=1.0,zprior=np.full(NC,np.median(B['cams0'][:,5])),zw=float(sys.argv[1]),stages=((10.,100),(3.,100)))
print('h',np.round(out['cams'][:,5]).astype(int).tolist())
z=out['X'][:,2]; zd=demz(out['X'][:,0],out['X'][:,1]); print('Z-relief mediane',np.median(z-zd),'mad',np.median(np.abs(z-zd)),'p90',np.percentile(np.abs(z-zd),90))
pickle.dump(out,open(D+'/ba_t.pkl','wb'))
