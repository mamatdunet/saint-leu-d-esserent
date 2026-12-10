import numpy as np,cv2,subprocess,os,sys,time
from concurrent.futures import ThreadPoolExecutor
W=os.environ.get('TRAVAIL','travail')   # dossier de travail (scans, references, resultats)
RX0,RY0,RX1,RY1=651500.0,6899000.0,662000.0,6907000.0
def wms(layer,bb,w,h,fn,fmt='image/jpeg'):
    if os.path.exists(fn) and os.path.getsize(fn)>3000: return
    u=f"https://data.geopf.fr/wms-r/wms?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS={layer}&STYLES=&CRS=EPSG:2154&BBOX={bb[0]},{bb[1]},{bb[2]},{bb[3]}&WIDTH={w}&HEIGHT={h}&FORMAT={fmt}"
    for k in range(4):
        r=subprocess.run(['curl','-s','-m','180','-o',fn,'-w','%{http_code}',u],capture_output=True,text=True).stdout
        if r=='200' and os.path.getsize(fn)>3000: return
        time.sleep(2)
    print('echec',fn,r,flush=True)
def ortho(layer,tag,res=0.5,ts=1000,fmt='image/jpeg',ext='jpg'):
    os.makedirs(f'{W}/ref/{tag}',exist_ok=True)
    jobs=[]
    for X in np.arange(RX0,RX1,ts):
        for Y in np.arange(RY0,RY1,ts):
            jobs.append((layer,(X,Y,X+ts,Y+ts),int(ts/res),int(ts/res),f'{W}/ref/{tag}/{int(X)}_{int(Y)}.{ext}',fmt))
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda a:wms(*a),jobs))
    Wd=int((RX1-RX0)/res); Hd=int((RY1-RY0)/res); out=np.zeros((Hd,Wd),np.uint8)
    for l,bb,w,h,fn,_ in jobs:
        im=cv2.imread(fn,0)
        if im is None: print('illisible',fn); continue
        c=int((bb[0]-RX0)/res); r=int((RY1-bb[3])/res); hh,ww=out[r:r+h,c:c+w].shape; out[r:r+h,c:c+w]=im[:hh,:ww]
    np.save(f'{W}/ref/{tag}.npy',out); cv2.imwrite(f'{W}/ref/{tag}_prev.jpg',cv2.resize(out,None,fx=0.08,fy=0.08,interpolation=cv2.INTER_AREA)); print(tag,out.shape,(out>0).mean(),flush=True)
def dem(layer='ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES',dr=5.0,ts=2500):
    os.makedirs(f'{W}/ref/dem',exist_ok=True)
    Wd=int((RX1-RX0)/dr); Hd=int((RY1-RY0)/dr); out=np.zeros((Hd,Wd),np.float32)
    for X in np.arange(RX0,RX1,ts):
        for Y in np.arange(RY0,RY1,ts):
            xe=min(X+ts,RX1); ye=min(Y+ts,RY1); w=int((xe-X)/dr); h=int((ye-Y)/dr); fn=f'{W}/ref/dem/{int(X)}_{int(Y)}.tif'
            wms(layer,(X,Y,xe,ye),w,h,fn,'image/geotiff')
            z=cv2.imread(fn,cv2.IMREAD_UNCHANGED)
            if z is None or z.shape!=(h,w): z=np.frombuffer(open(fn,'rb').read()[-w*h*4:],'<f4').reshape(h,w)
            c=int((X-RX0)/dr); r=int((RY1-ye)/dr); out[r:r+h,c:c+w]=z
    print('dem',out.shape,out.min(),out.max(),out.mean()); np.save(f'{W}/ref/dem.npy',out)
    v=np.clip((out-20)/130*255,0,255).astype(np.uint8); cv2.imwrite(f'{W}/ref/dem_prev.jpg',v)
if __name__=='__main__':
    ortho('ORTHOIMAGERY.ORTHOPHOTOS.1950-1965','o50',fmt='image/png',ext='png')
    ortho('HR.ORTHOIMAGERY.ORTHOPHOTOS','onow')
