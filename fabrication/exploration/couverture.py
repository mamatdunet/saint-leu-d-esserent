import json,collections
from shapely.geometry import shape
from shapely.ops import unary_union
com=shape(json.load(open('../commune.json'))['features'][0]['geometry'])
ds={f['properties']['dataset_identifier']:f['properties'] for f in json.load(open('datasets.json'))['features']}
im=json.load(open('images.json'))
G=collections.defaultdict(list)
for f in im: G[f['properties']['dataset_identifier']].append(f)
rows=[]
for k,fs in G.items():
    p=ds[k]
    if p['oblique'] or not p['resolution'] or p['resolution']>12500: continue
    u=unary_union([shape(f['geometry']).buffer(0) for f in fs])
    cov=u.intersection(com).area/com.area
    dates=sorted(set(f['properties']['date_cliche'] for f in fs))
    a=sum(shape(f['geometry']).area for f in fs)/len(fs)
    rows.append((p['dataset_idta'],k,len(fs),round(cov,2),dates,round(a**.5)))
for r in sorted(rows): print(*r)
