# transforme DEMARCHE.md et SOURCES.md en pages du site (demarche.html, sources.html) : le dépôt GitHub est privé
import markdown,os,re
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
CSS="""body{margin:0;background:#f3f1ea;color:#1d2126;font:17px/1.6 Georgia,'Times New Roman',serif}
main{max-width:46rem;margin:0 auto;padding:1.5rem 1.2rem 4rem}
h1,h2,h3{font-family:system-ui,sans-serif;line-height:1.25}h1{font-size:1.9rem}h2{margin-top:2.4rem;border-top:1px solid #c9c5b8;padding-top:1.2rem}
a{color:#a8431c}img{max-width:100%;height:auto;display:block;margin:1rem 0}
table{border-collapse:collapse;display:block;overflow-x:auto;font:14px/1.4 system-ui,sans-serif;margin:1rem 0}
th,td{border:1px solid #c9c5b8;padding:.35rem .6rem;text-align:left;vertical-align:top}th{background:#e6e2d6}
code{font-size:.9em;background:#e6e2d6;padding:0 .25em;border-radius:3px}
nav{font:15px system-ui,sans-serif;margin-bottom:1.5rem}"""
for src,dst,titre in (('DEMARCHE.md','demarche.html','Comment ces cartes ont été fabriquées'),('SOURCES.md','sources.html','Sources de la visite')):
    h=markdown.markdown(open(os.path.join(R,src),encoding='utf-8').read(),extensions=['tables','fenced_code'])
    h=h.replace('href="SOURCES.md"','href="sources"').replace('href="DEMARCHE.md"','href="demarche"').replace('href="README.md"','href="./"')
    h=re.sub(r'<a href="http','<a target="_blank" rel="noopener" href="http',h)
    open(os.path.join(R,dst),'w',encoding='utf-8').write(f'<!doctype html>\n<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{titre} · Saint-Leu-d\'Esserent vu du ciel</title><style>{CSS}</style></head><body><main><nav><a href="./">← Retour à la carte</a></nav>\n{h}\n</main></body></html>\n')
    print(dst,len(h))
