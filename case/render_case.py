"""Orthographic exploded preview from the actual binary STL meshes."""
from pathlib import Path
import os,struct
import numpy as np
ROOT=Path(__file__).resolve().parent
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.mpl-cache'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

view=np.array([1.,-1.5,1.8]);view/=np.linalg.norm(view)
right=np.array([1.5,1.,0]);right/=np.linalg.norm(right)
up=np.cross(view,right)
polys=[];depths=[];colors=[]
for filename,is_lid in [('case_base.stl',False),('case_tapa.stl',True)]:
    with (ROOT/filename).open('rb') as f:
        f.read(80);count=struct.unpack('<I',f.read(4))[0]
        data=np.frombuffer(f.read(),dtype=[('n','<f4',(3,)),('v','<f4',(3,3)),('a','<u2')])
    assert len(data)==count and count%2==0
    q=count//2
    quad=np.concatenate((data['v'][:q],data['v'][q:,2:3]),axis=1).astype(float)
    normals=data['n'][:q].copy()
    if is_lid:
        quad*=np.array([-1,1,-1]);quad[:,: ,2]+=28.6
        normals*=np.array([-1,1,-1])
    visible=normals@view>0.01;quad=quad[visible];normals=normals[visible]
    projected=np.stack((quad@right,quad@up),axis=-1)
    light=np.array([-.3,-.4,1]);light/=np.linalg.norm(light)
    brightness=.57+.34*np.clip(normals@light,0,1)
    base_color=np.array([.70,.76,.73]) if is_lid else np.array([.40,.47,.47])
    polys.append(projected);depths.append(quad.mean(axis=1)@view)
    colors.append(brightness[:,None]*base_color)
p=np.concatenate(polys);d=np.concatenate(depths);c=np.concatenate(colors);order=np.argsort(d)
fig,ax=plt.subplots(figsize=(8,8),facecolor='#101619');ax.set_facecolor('#101619')
ax.add_collection(PolyCollection(p[order],facecolors=c[order],edgecolors='none',antialiased=False))
ax.autoscale();ax.margins(.12);ax.set_aspect('equal');ax.axis('off')
ax.set_title('RF5 WOLFLAB  /  WOLF VENT',color='#efbd70',fontsize=17,pad=18)
fig.text(.5,.06,'Vista explosionada de las mallas STL reales\n34 x 44 x 16.6 mm ensamblada | encaje fisico pendiente',ha='center',color='#b5c5be',fontsize=10)
fig.savefig(ROOT/'case_exploded.png',dpi=150,facecolor=fig.get_facecolor());plt.close(fig)
print('Vista 3D generada desde STL')
