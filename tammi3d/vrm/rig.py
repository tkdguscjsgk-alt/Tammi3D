"""Tammi 3D bind remap. GLB uses right-handed metres, positive Y up and positive Z forward."""
from functools import lru_cache
from collections import defaultdict
import numpy as np
from scipy.spatial.transform import Rotation
from .binary import schema
HIP_SHIFT=0.0066

def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def between(a,b):
    a,b=unit(np.asarray(a)),unit(np.asarray(b))
    if np.dot(a,b)<-.999999:
        return Rotation.from_rotvec(np.pi*unit(np.cross(a,np.eye(3)[np.argmin(abs(a))]))).as_matrix()
    return Rotation.from_quat(unit(np.r_[np.cross(a,b),np.dot(a,b)+1])).as_matrix()
def basis(fwd,side):
    x,z=unit(fwd),unit(np.cross(fwd,side))
    return np.column_stack((x,np.cross(z,x),z))
def quatmul(a,b):
    a,b=np.asarray(a),np.asarray(b)
    av,bv=a[..., :3],b[..., :3]
    return np.concatenate([np.cross(av,bv)+a[...,3:]*bv+b[...,3:]*av,a[...,3:]*b[...,3:]-np.sum(av*bv,axis=-1,keepdims=True)],axis=-1)
def world_space(nodes):
    parents={c:i for i,n in enumerate(nodes) for c in n.get('children',[])}
    @lru_cache(None)
    def world(i):
        n=nodes[i];m=np.eye(4)
        if 'matrix' in n:m=np.asarray(n['matrix']).reshape(4,4).T
        else:
            m[:3,:3]=Rotation.from_quat(n.get('rotation',[0,0,0,1])).as_matrix()@np.diag(n.get('scale',[1,1,1]))
            m[:3,3]=n.get('translation',[0,0,0])
        return world(parents[i])@m if i in parents else m
    return np.array([world(i) for i in range(len(nodes))]),parents

class Rig:
    def __init__(self,src):
        doc=src.j;ns=doc['nodes']
        world,self.parents=world_space(ns)
        names=[n.get('name',f'Joint_{i}') for i,n in enumerate(ns)]
        self.names=names
        self.rest=world.copy()
        self.joints=set()
        self.skin_data=[]
        # A saved pose can differ from the bind pose. Derive the rest frames from IBMs.
        for sk in doc['skins']:
            indexes=np.array(sk['joints'])
            inv=src.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
            assert np.all(np.isfinite(inv))
            self.skin_data.append((indexes,inv))
            for i,m in zip(indexes,np.linalg.inv(inv)):
                if i in self.joints:continue
                self.joints.add(i)
                self.rest[i]=m
        h=schema('humanoid.humanBones')
        valid=set(h['properties'])
        self.hum={k:i for i,k in enumerate(names) if k in valid and 'mesh' not in ns[i]}
        missing=set(h['required'])-self.hum.keys()
        if missing:raise ValueError('Missing humanoid bones '+str(missing))
        self.joints.update(self.hum.values())
        self.old=self.rest[:,:3,3].copy()
        self.new=self.old.copy()
        self.R=np.tile(np.eye(3),(len(ns),1,1))
        self.pos_rest={}
        self._align()
        self.q=Rotation.from_matrix(self.R).as_quat()
        t=self.new-np.einsum('ijk,ik->ij',self.R,self.old)
        self.dual=.5*quatmul(np.column_stack([t,np.zeros(len(t))]),self.q)
    def _align(self):
        p,q,R,h=self.old,self.new,self.R,self.hum
        if not p[h['leftUpperArm']][0]>p[h['rightUpperArm']][0]:
            raise ValueError('Expected GLB with +X on the left of the avatar')
        fixed=set()
        def align(name,r):
            if name in h:
                i=h[name];fixed.add(i);R[i]=r
        for side,sign in [('left',1),('right',-1)]:
            def at(k):return p[h[side+k]]
            lr=np.array([sign,0.,0.]);down=np.array([0.,-1.,0.]);front=np.array([0.,0.,1.])
            align(side+'UpperLeg',between(at('LowerLeg')-at('UpperLeg'),down))
            align(side+'LowerLeg',between(at('Foot')-at('LowerLeg'),down))
            foot=between((at('Toes')-at('Foot'))*[1,0,1],front) if side+'Toes' in h else np.eye(3)
            align(side+'Foot',foot)
            upper=between(at('LowerArm')-at('UpperArm'),lr)
            lower=between(at('Hand')-at('LowerArm'),lr)
            hand=lower
            if all(side+s+'Proximal' in h for s in ('Index','Middle','Ring','Little')):
                forward=(at('MiddleProximal')+at('RingProximal'))*.5-at('Hand')
                spread=at('IndexProximal')-at('LittleProximal')
                if np.linalg.norm(np.cross(forward,spread))>.00001:
                    hand=basis(lr,front)@basis(forward,spread).T
                    roll=Rotation.from_matrix(hand@lower.T).as_rotvec()@lr
                    lower=Rotation.from_rotvec(.28*roll*lr).as_matrix()@lower
            align(side+'UpperArm',upper);align(side+'LowerArm',lower);align(side+'Hand',hand)
        @lru_cache(None)
        def build(i):
            par=self.parents.get(i)
            if par is None:return
            build(par)
            q[i]=q[par]+R[par]@(p[i]-p[par])
            if i not in fixed:R[i]=R[par]
        for i in range(len(p)):build(i)
        # With thick padded hiking trousers and boots, check lateral clearance
        # after straightening. The central gusset remains bound to the pelvis.
        for side,sign in [('left',1),('right',-1)]:
            for segment in ('UpperLeg','LowerLeg','Foot','Toes'):
                if side+segment in h:
                    q[h[side+segment],0]+=sign*HIP_SHIFT
        for name,i in h.items():
            par=self.parents.get(i);pr=R[par] if par is not None else np.eye(3)
            delta=pr@R[i].T
            if np.linalg.norm(delta-np.eye(3))>1e-6:self.pos_rest[name]=Rotation.from_matrix(delta).as_quat().tolist()
    def read(self,src):
        self.parts=[]
        self.max_lost_weight=0
        for i,n in enumerate(src.j['nodes']):
            if 'mesh' not in n:continue
            mesh=src.j['meshes'][n['mesh']]
            name=n.get('name',mesh.get('name',f'Part {i}'))
            for j,pr in enumerate(mesh['primitives']):
                if pr.get('mode',4)!=4:raise ValueError('Non-triangle mesh '+name)
                a={k:src.acc(v) for k,v in pr['attributes'].items()}
                xyz=a['POSITION'].astype('f8')
                count=len(xyz)
                if 'skin' in n:
                    indexes,inv=self.skin_data[n['skin']]
                    js=[];ws=[]
                    for s in range(8):
                        if f'JOINTS_{s}' not in a:break
                        js.append(indexes[a[f'JOINTS_{s}']]);ws.append(a[f'WEIGHTS_{s}'].astype('f8'))
                    if not ws:raise ValueError('No skin assignments for '+name)
                    joints=np.hstack(js);weight=np.hstack(ws)
                    transform=self.rest[indexes]@inv
                    if np.max(abs(transform-transform[0]))>1e-4:raise ValueError('Inconsistent skin bases on '+name)
                    transform=transform[0]
                    if weight.shape[1]>4:
                        top=np.argsort(-weight,axis=1)[:,:4]
                        joints=np.take_along_axis(joints,top,axis=1)
                        weight=np.take_along_axis(weight,top,axis=1)
                        self.max_lost_weight=max(self.max_lost_weight,float(1-weight.sum(1).min()))
                    if np.min(weight.sum(1))<1e-6:raise ValueError('Unbound vertices '+name)
                    weight/=weight.sum(1,keepdims=True)
                else:
                    par=i
                    while par not in self.joints and par in self.parents:par=self.parents[par]
                    if par not in self.joints:raise ValueError('Unskinned geometry outside the skeleton '+name)
                    joints=np.full((count,4),par);weight=np.zeros((count,4));weight[:,0]=1.
                    transform=self.rest[i]
                xyz=xyz@transform[:3,:3].T+transform[:3,3]
                faces=(src.acc(pr['indices']) if 'indices' in pr else np.arange(count)).astype('i4').reshape(-1,3)
                if 'NORMAL' in a:norm=a['NORMAL'].astype('f8')@np.linalg.inv(transform[:3,:3])
                else:
                    v=xyz[faces];nf=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);norm=np.zeros_like(xyz)
                    for fi in faces.T:np.add.at(norm,fi,nf)
                names=mesh.get('extras',{}).get('targetNames',[])
                targets={}
                for k,m in enumerate(pr.get('targets',[])):
                    if 'POSITION' not in m:continue
                    key=names[k] if k<len(names) else 'Morph'+str(k)
                    delta=src.acc(m['POSITION']).astype('f8')@transform[:3,:3].T
                    if np.max(abs(delta))>1e-8:targets[key]=delta
                # Dual quaternion blending keeps sleeves full when lifting a lowered arm.
                qr=self.q[joints];qd=self.dual[joints]
                ref=qr[np.arange(count),np.argmax(weight,axis=1)]
                w=np.where(np.sum(ref[:,None,:]*qr,axis=-1)<0,-weight,weight)[...,None]
                qr=np.sum(qr*w,axis=1);qd=np.sum(qd*w,axis=1)
                den=np.linalg.norm(qr,axis=1,keepdims=True)
                qr/=den;qd/=den
                tr=quatmul(qd,qr*np.array([-1,-1,-1,1]))[:,:3]*2
                rot=Rotation.from_quat(qr)
                xyz=rot.apply(xyz)+tr;norm=unit(rot.apply(norm));norm[np.linalg.norm(norm,axis=1)<.5]=[0,0,1]
                targets={k:rot.apply(v) for k,v in targets.items()}
                color=a.get('COLOR_0')
                if color is not None and np.min(color[:,:3])>.99999 and 'COLOR_1' in a:color=a['COLOR_1']
                part_name=name+(f' [{j}]' if j else '')
                self.parts.append(dict(name=part_name,xyz=xyz,n=norm,weights=weight,joints=joints,f=faces,
                  color=color,uv={k:v for k,v in a.items() if k.startswith('TEXCOORD_')},mat=pr.get('material'),targets=targets))
        if not self.parts:raise ValueError('No geometry')
        self.lo=np.stack([m['xyz'].min(0) for m in self.parts]).min(0)
        self.hi=np.stack([m['xyz'].max(0) for m in self.parts]).max(0)
        self.height=float(self.hi[1]-self.lo[1])
        if self.height<.5 or self.height>3:raise ValueError('Expected metre units '+str(self.height))
        offset=np.array([0.,self.lo[1],0.])
        self.new-=offset
        for m in self.parts:m['xyz']-=offset
    def skeleton(self,out):
        keep=set(self.hum.values())
        for m in self.parts:keep.update(int(x) for x in np.unique(m['joints'][m['weights']>0]))
        hips=self.hum['hips']
        for i in list(keep):
            while i!=hips:
                if i not in self.parents:raise ValueError(f'Non-humanoid parent: {self.names[i]}')
                i=self.parents[i];keep.add(i)
        self.mapping={}
        def add(i):
            if i in self.mapping:return self.mapping[i]
            v=self.new[i].copy()
            if i!=hips:
                par=self.parents[i];parent=add(par);v-=self.new[par]
            idx=len(out.j['nodes'])
            self.mapping[i]=idx
            if i!=hips:out.j['nodes'][parent].setdefault('children',[]).append(idx)
            out.j['nodes'].append(dict(name=self.names[i],translation=np.round(v,9).tolist()))
            return idx
        for i in sorted(keep):add(i)
        out.j['scenes'][0]['nodes'].append(self.mapping[hips])
        js=list(self.mapping)
        lut=np.zeros(len(self.names),dtype='i4')
        lut[js]=np.arange(len(js))
        for part in self.parts:
            part['joints']=lut[part['joints']]
            part['joints'][part['weights']<=0]=0
        inverse=np.tile(np.eye(4),(len(js),1,1))
        inverse[:,:3,3]=-self.new[js]
        ib=out.acc(inverse.transpose(0,2,1).reshape(-1,16),'MAT4',role=None)
        out.j['skins']=[dict(name='Tammi 3D',joints=list(self.mapping.values()),skeleton=self.mapping[hips],inverseBindMatrices=ib)]
        self.bones={k:dict(node=self.mapping[i]) for k,i in self.hum.items()}
        self.axes={k:self.new[i].round(7).tolist() for k,i in self.hum.items()}
