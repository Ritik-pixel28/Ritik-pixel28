"""Inlines the pixel scene, sprite and project art into docs/index.html. Run from repo root."""
import base64, os, re
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def uri(p): return 'data:image/png;base64,'+base64.b64encode(open(os.path.join(R,p),'rb').read()).decode()
s=open(os.path.join(R,'docs/index.src.html')).read()
def rep(m):
    k=m.group(1)
    if k=='sheet': return uri('assets/scene/ritik-sheet.png')
    if k.startswith('art-'): return uri(f'assets/art/{k[4:]}.png')
    return uri(f'assets/scene/{k}.png')
s=re.sub(r'__([a-z\-]+)__',rep,s)
open(os.path.join(R,'docs/index.html'),'w').write(s); print('docs/index.html', len(s)//1024,'KB')
