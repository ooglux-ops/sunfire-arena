# Turn a tree's modelled leaves into one textured quad per leaf (affine-fitted UVs), keeping every Nth leaf and enlarging it.
# usage: leafcards.py tree.gltf keep_every scale  -> rewrites gltf+bin in place (new bin file)
import json,sys,numpy as np,os
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
g=sys.argv[1];N=int(sys.argv[2]);S=float(sys.argv[3]);d=os.path.dirname(os.path.abspath(g))
j=json.load(open(g));binp=os.path.join(d,j['buffers'][0]['uri']);b=open(binp,'rb').read()
def acc(i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];ct={5126:np.float32,5125:np.uint32,5123:np.uint16}[a['componentType']];n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    o=v.get('byteOffset',0)+a.get('byteOffset',0);arr=np.frombuffer(b,ct,a['count']*n,o).astype(np.float64 if ct==np.float32 else np.int64)
    return arr.reshape(-1,n) if n>1 else arr
out=bytearray();views=[];accs=[]
def add(arr,typ,ct,target):
    global out
    while len(out)%4:out+=b'\0'
    raw=arr.astype({5126:np.float32,5125:np.uint32}[ct]).tobytes();views.append({'buffer':0,'byteOffset':len(out),'byteLength':len(raw),'target':target});out+=raw
    a={'bufferView':len(views)-1,'componentType':ct,'count':len(arr),'type':typ}
    if typ=='VEC3':a['min']=arr.min(0).tolist();a['max']=arr.max(0).tolist()
    accs.append(a);return len(accs)-1
rng=np.random.default_rng(7)
for m in j['meshes']:
  for p in m['primitives']:
    ix=acc(p['indices']);P=acc(p['attributes']['POSITION']);NN=acc(p['attributes']['NORMAL']);UV=acc(p['attributes']['TEXCOORD_0'])
    if 'leaves' in j['materials'][p['material']]['name']:
        t=ix.reshape(-1,3);n=len(P)
        r=np.concatenate([t[:,0],t[:,1]]);c=np.concatenate([t[:,1],t[:,2]])
        k,lab=connected_components(coo_matrix((np.ones(len(r)),(r,c)),shape=(n,n)),directed=False)
        order=np.argsort(lab,kind='stable');bounds=np.searchsorted(lab[order],np.arange(k+1))
        keep=rng.permutation(k)[:k//N]
        np_,nn_,uv_,ii=[],[],[],[]
        for L in keep:
            vs=order[bounds[L]:bounds[L+1]]
            if len(vs)<3:continue
            X=P[vs];U=UV[vs];c0=X.mean(0);Y=X-c0
            _,_,vt=np.linalg.svd(Y,full_matrices=False);e1,e2,nrm=vt[0],vt[1],vt[2]
            q=np.stack([Y@e1,Y@e2,np.ones(len(vs))],1)
            A,*_=np.linalg.lstsq(q,U,rcond=None)
            lo,hi=q[:,:2].min(0),q[:,:2].max(0)
            cs=np.array([[lo[0],lo[1]],[hi[0],lo[1]],[hi[0],hi[1]],[lo[0],hi[1]]])
            cuv=np.c_[cs,np.ones(4)]@A
            pts=c0+S*(cs[:,0:1]*e1+cs[:,1:2]*e2)
            nv=NN[vs].mean(0);nv/=np.linalg.norm(nv)+1e-9
            base=len(np_)
            np_+=pts.tolist();nn_+=[nv.tolist()]*4;uv_+=cuv.tolist();ii+=[base,base+1,base+2,base,base+2,base+3]
        print('leaves',k,'kept',len(np_)//4)
        P,NN,UV,ix=np.array(np_),np.array(nn_),np.array(uv_),np.array(ii)
    p['attributes']={'POSITION':add(P,'VEC3',5126,34962),'NORMAL':add(NN,'VEC3',5126,34962),'TEXCOORD_0':add(UV,'VEC2',5126,34962)}
    p['indices']=add(ix,'SCALAR',5125,34963)
j['bufferViews']=views;j['accessors']=accs;nb=os.path.join(d,'cards.bin');open(nb,'wb').write(out);j['buffers']=[{'uri':'cards.bin','byteLength':len(out)}]
json.dump(j,open(g,'w'));print('ok',len(out))
