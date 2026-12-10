import json,sys,os,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
W=os.environ.get('TRAVAIL','travail')   # dossier de travail (scans, references, resultats)
im=json.load(open(W+'/images.json'))
def go(key,d):
    fs=[f for f in im if f['properties']['dataset_identifier']==key]
    meta={}
    for f in fs:
        p=f['properties']; g=f['geometry']; c=g['coordinates'][0] if g['type']=='Polygon' else g['coordinates'][0][0]
        meta[p['numero_image']]=dict(id=p['image_identifier'],date=p['date_cliche'],ori=p['orientation'],c=c,x=p['x'],y=p['y'])
    json.dump(meta,open(f'{W}/{d}/all.json','w'))
    def one(n):
        dst=f'{W}/{d}/src/{n}.tif'
        if os.path.exists(dst) and os.path.getsize(dst)>1e6: return
        u=f"https://data.geopf.fr/telechargement/download/pva/{key}/{meta[n]['id']}.tif"
        for k in range(4):
            r=subprocess.run(['curl','-s','-m','900','-o',dst+'.part','-w','%{http_code}',u],capture_output=True,text=True).stdout
            if r=='200': os.replace(dst+'.part',dst); return
        print('ECHEC',d,n,r,flush=True)
    with ThreadPoolExecutor(3) as ex: list(ex.map(one,sorted(meta)))
    print(d,'ok',len(meta),flush=True)
go(sys.argv[1],sys.argv[2])
