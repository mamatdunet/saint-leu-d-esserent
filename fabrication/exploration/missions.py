import json,subprocess,urllib.parse,collections,sys
bbox="653286,6900567,660211,6905298,EPSG:2154"
def get(tn,extra="",start=0,count=5000):
    u=f"https://data.geopf.fr/wfs/ows?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature&TYPENAMES={tn}&BBOX={bbox}&OUTPUTFORMAT=application/json&SRSNAME=EPSG:2154&COUNT={count}&STARTINDEX={start}"+extra
    r=subprocess.run(['curl','-s','-m','180',u],capture_output=True).stdout
    return json.loads(r)
ds=get('pva:dataset'); print('datasets',len(ds['features']),ds.get('numberMatched'))
json.dump(ds,open('datasets.json','w'))
im=[];s=0
while True:
    d=get('pva:image',start=s); im+=d['features']; print(len(im),d.get('numberMatched'),file=sys.stderr)
    if len(d['features'])<5000: break
    s+=5000
json.dump(im,open('images.json','w'))
