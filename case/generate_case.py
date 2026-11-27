"""Generate a two-piece ventilated wolf enclosure using only NumPy/Matplotlib.

Millimetres. The STL uses a 0.2 mm manufacturing grid, not an exact CAD B-rep.
No network requests, installers, slicer automation, or printer communication.
"""
from pathlib import Path
import os, json, struct
import numpy as np

ROOT = Path(__file__).resolve().parent
os.environ.setdefault('MPLCONFIGDIR', str(ROOT / '.mpl-cache'))
import matplotlib
matplotlib.use('Agg')
from matplotlib.path import Path as PolygonPath
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

STEP = 0.2
PCB_WIDTH, PCB_LENGTH = 18.0, 22.52
PCB_BOTTOM, PCB_THICKNESS = 8.0, 1.6
BASE_HEIGHT, FLOOR, LID_THICKNESS = 15.0, 1.6, 1.6
LIP_HEIGHT, LIP_WALL, FIT_GAP = 2.4, 1.2, 0.30
OUTLINE = np.array([[-7,-20],[7,-20],[16,-10],[17,9],[16,24],
                    [6,16],[-6,16],[-16,24],[-17,9],[-16,-10]],float)
INNER = np.array([[-6.2,-18.4],[6.2,-18.4],[14.4,-9.3],[15.4,8.9],
                  [14.6,20.9],[6.5,14.4],[-6.5,14.4],[-14.6,20.9],
                  [-15.4,8.9],[-14.4,-9.3]],float)

def inset(poly, distance):
    result=[]
    for i,p in enumerate(poly):
        u=p-poly[i-1];u=u/np.linalg.norm(u)
        v=poly[(i+1)%len(poly)]-p;v=v/np.linalg.norm(v)
        a=p+distance*np.array([-u[1],u[0]])
        b=p+distance*np.array([-v[1],v[0]])
        result.append(a+u*np.linalg.solve(np.column_stack((u,-v)),b-a)[0])
    return np.array(result)

X0,Y0=-18.0,-21.0
xx=np.arange(X0,18,STEP)+STEP/2
yy=np.arange(Y0,25,STEP)+STEP/2
X,Y=np.meshgrid(xx,yy,indexing='ij')

def inside(poly):
    return PolygonPath(poly).contains_points(np.column_stack((X.ravel(),Y.ravel()))).reshape(X.shape)

def box2(x,y,w,h):return (abs(X-x)<w/2)&(abs(Y-y)<h/2)

def geometry(part):
    height=BASE_HEIGHT if part=='base' else LID_THICKNESS+LIP_HEIGHT
    zz=np.arange(0,height,STEP)+STEP/2
    Z=zz[None,None,:]
    outer,inner=inside(OUTLINE),inside(INNER)
    if part=='base':
        volume=outer[:,:,None]&((Z<FLOOR)|(~inner[:,:,None]))
        # Four pads support the underside inside the 15.24 mm GPIO row spacing.
        for x in (-4.8,4.8):
            for y in (-9.0,9.0):
                volume|=box2(x,y,2.4,2.4)[:,:,None]&(Z<PCB_BOTTOM)
        # Guides allow 0.4 mm clearance at each nominal PCB edge.
        for x in (-9.8,9.8):
            for y in (-5.0,4.0):
                volume|=box2(x,y,0.8,3.0)[:,:,None]&(Z<PCB_BOTTOM+PCB_THICKNESS)
        for y in (-(PCB_LENGTH/2+0.8),PCB_LENGTH/2+0.8):
            volume|=box2(0,y,4,0.8)[:,:,None]&(Z<PCB_BOTTOM)
        # USB cable opening: wide, open-top access; actual connector fit unverified.
        volume&=~((abs(X[:,:,None])<7)&(Y[:,:,None]<-10.4)&(Z>=8.0))
        for y in (-6,-2,2,6,10):
            volume&=~(box2(0,y,6,1.6)[:,:,None]&(Z<FLOOR))
        for y in (-6,-1,4,9):
            vent=(abs(X)>13)&(abs(Y-y)<1.0)
            volume&=~(vent[:,:,None]&(Z>=3.2)&(Z<6.4))
    else:
        lip_outer=inset(INNER,FIT_GAP)
        lip_inner=inset(lip_outer,LIP_WALL)
        lip=inside(lip_outer)&~inside(lip_inner)
        volume=(outer[:,:,None]&(Z<LID_THICKNESS))|(lip[:,:,None]&(Z>=LID_THICKNESS))
        eye=np.array([[2,3.6],[11,6],[11,4.2],[3,1.8]])
        holes=inside(eye)|inside(eye*np.array([-1,1]))
        # Broad finger/tool access window for BOOT/RESET on common board variants.
        holes|=box2(0,-8,20,8)
        for y in (9.0,12.0):holes|=box2(0,y,12,1.6)
        volume&=~(holes[:,:,None]&(Z<LID_THICKNESS))
    return volume

def mesh(volume):
    quads=[]
    for axis in range(3):
        padding=[(0,0)]*3;padding[axis]=(1,1)
        diff=np.diff(np.pad(volume.astype(np.int8),padding),axis=axis)
        a,b=(axis+1)%3,(axis+2)%3
        for sign in (-1,1):
            cells=np.argwhere(diff==-sign).astype(np.int16)
            corners=np.repeat(cells[:,None,:],4,axis=1)
            corners[:,1,a]+=1;corners[:,2,a]+=1
            corners[:,2,b]+=1;corners[:,3,b]+=1
            if sign<0:corners=corners[:,[0,3,2,1],:]
            quads.append(corners)
    q=np.concatenate(quads)
    vertices,indices=np.unique(q.reshape(-1,3),axis=0,return_inverse=True)
    indices=indices.reshape(-1,4)
    faces=np.concatenate((indices[:,[0,1,2]],indices[:,[0,2,3]])).astype(np.int32)
    vertices=vertices.astype(float)*STEP+np.array([X0,Y0,0])
    return vertices,faces

def validate(vertices,faces,expected_volume):
    edges=np.concatenate((faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]))
    edges.sort(axis=1)
    _,counts=np.unique(edges,axis=0,return_counts=True)
    assert np.all(counts==2), f'Non-manifold/boundary edges: {np.count_nonzero(counts!=2)}'
    # Every shared edge must occur once in each direction (consistent winding).
    directed=np.concatenate((faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]))
    _,directed_counts=np.unique(directed,axis=0,return_counts=True)
    assert np.all(directed_counts==1),'Inconsistent winding'
    tris=vertices[faces]
    signed=np.einsum('ij,ij->i',tris[:,0],np.cross(tris[:,1],tris[:,2])).sum()/6
    assert signed>0 and abs(signed-expected_volume)<0.01
    # Connected components: each individual exported part must be one solid.
    parent=np.arange(len(vertices))
    def find(a):
        while parent[a]!=a:parent[a]=parent[parent[a]];a=parent[a]
        return a
    for a,b in edges:
        a,b=find(a),find(b)
        if a!=b:parent[b]=a
    components=len({find(i) for i in range(len(vertices))})
    assert components==1, f'Disconnected part: {components}'
    return dict(watertight=True,consistentWinding=True,connectedComponents=components,
                volumeMm3=round(signed,2),triangles=len(faces),
                boundsMm=np.round([vertices.min(0),vertices.max(0)],3).tolist())

def save_stl(path,vertices,faces):
    triangles=vertices[faces].astype(np.float32)
    normals=np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
    normals/=np.linalg.norm(normals,axis=1)[:,None]
    data=np.zeros(len(faces),dtype=[('normal','<f4',(3,)),('vertices','<f4',(3,3)),('attr','<u2')])
    data['normal']=normals;data['vertices']=triangles
    with path.open('wb') as f:
        f.write(b'RF5 WolfLab / mm / 0.2 mm manufacturing grid'.ljust(80,b' '))
        f.write(struct.pack('<I',len(faces)));f.write(data.tobytes())

def preview(volumes):
    fig,axes=plt.subplots(1,3,figsize=(13,5),facecolor='#101619')
    for ax in axes:
        ax.set_facecolor('#101619');ax.set_aspect('equal');ax.tick_params(colors='#9aada8')
        for spine in ax.spines.values():spine.set_color('#40514a')
    for ax,part,z in [(axes[0],'lid',0),(axes[1],'base',8)]:
        ax.imshow(volumes[part][:,:,z].T,origin='lower',extent=[X0,18,Y0,25],
                  cmap=matplotlib.colors.ListedColormap(['#101619','#a9b7ae']),interpolation='nearest')
        ax.set_title('TAPA / ojos = ventilacion' if part=='lid' else 'BASE / soportes y entrada de aire',color='#edbc6a',fontsize=11)
        if part=='base':
            ax.add_patch(Rectangle((-PCB_WIDTH/2,-PCB_LENGTH/2),PCB_WIDTH,PCB_LENGTH,
                                  fill=False,edgecolor='#59d49d',linestyle='--',linewidth=1.3))
            ax.text(0,-16,'USB-C',ha='center',color='#59d49d',fontsize=9)
        ax.set_xlabel('mm',color='#9aada8')
    ax=axes[2];ax.set_xlim(-21,21);ax.set_ylim(-22,26)
    ax.add_patch(Polygon(OUTLINE,closed=True,fill=False,edgecolor='#edbc6a',linewidth=2))
    ax.add_patch(Rectangle((-PCB_WIDTH/2,-PCB_LENGTH/2),PCB_WIDTH,PCB_LENGTH,
                          facecolor='#24634b',edgecolor='#72edbd',alpha=.8))
    ax.annotate('',(-18,-20),(-18,24),arrowprops={'arrowstyle':'<->','color':'#9aada8'})
    ax.text(-19,2,'44 mm',rotation=90,color='#9aada8',ha='center',va='center')
    ax.set_title('PLACA NOMINAL 22.52 x 18 mm',color='#edbc6a',fontsize=11)
    ax.text(0,-16,'Altura ensamblada: 16.6 mm',ha='center',color='#9aada8',fontsize=8)
    fig.suptitle('RF5 WOLFLAB / WOLF VENT / prototipo sin ajuste fisico verificado',color='white',fontsize=13)
    fig.tight_layout();fig.savefig(ROOT/'case_preview.png',dpi=160,facecolor=fig.get_facecolor());plt.close(fig)

def main():
    volumes={};meshes={};report={}
    for part in ('base','lid'):
        volumes[part]=geometry(part);v,f=mesh(volumes[part]);meshes[part]=(v,f)
        report[part]=validate(v,f,float(volumes[part].sum())*STEP**3)
        save_stl(ROOT/('case_base.stl' if part=='base' else 'case_tapa.stl'),v,f)
    v1,f1=meshes['base'];v2,f2=meshes['lid']
    v1=v1+[-24,0,0];v2=v2+[24,0,0]
    save_stl(ROOT/'case.stl',np.concatenate((v1,v2)),np.concatenate((f1,f2+len(v1))))
    report.update(gridMm=STEP,units='mm',physicalFitVerified=False,thermalPerformanceMeasured=False,
                  printLayoutObjects=2,printLayoutBoundsMm=[82,44,15],nozzleAssumedMm=0.4,
                  pcbNominalMm=[PCB_LENGTH,PCB_WIDTH,PCB_THICKNESS],assembledHeightMm=16.6,
                  lidClearancePerSideMm=FIT_GAP,preview='case_preview.png')
    (ROOT/'mesh_validation.json').write_text(json.dumps(report,indent=2)+'\n')
    preview(volumes);print(json.dumps(report,indent=2))

if __name__=='__main__':main()
