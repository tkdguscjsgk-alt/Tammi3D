"""Surface and rig authoring in source pixels. X from center, Y down, Z toward the viewer."""
from pathlib import Path
import math
import numpy as np
from numpy import sqrt,pi,sin,cos,exp,arctan2,abs,minimum as mn,maximum as mx
from scipy.interpolate import PchipInterpolator as P,CubicSpline as CS
from scipy.spatial.transform import Rotation
V = {}
B = {}
INK = {}
SIZE = [1024,1536,512,780,920]


def begin(width=1024,height=1536,origin=512,spine=780,hips=920):
    """Set the source canvas, horizontal center and the two torso blends."""
    V.clear()
    B.clear()
    INK.clear()
    SIZE[:] = [width,height,origin,spine,hips]


def rgb(c):
 return np.asarray(list(bytes.fromhex(c)) if isinstance(c,str) else c,dtype=float)
def sat(t):return np.clip(t,0,1)
def fade(t):
 t=sat(t);return t*t*(3-2*t)
def bell(t):return exp(-t*t)
def mix(a,b,q):return rgb(a)+(rgb(b)-rgb(a))*np.asarray(q)[...,None]
def mul(a,q):return rgb(a)*np.asarray(q)[...,None]
def xyz(*a):return np.stack(np.broadcast_arrays(*a),axis=-1)
def norm(p):return p/mx(1.e-12,np.linalg.norm(p,axis=-1,keepdims=True))
def roll(A):return np.moveaxis(A,-1,0)
def prof(rows):
 f=P(np.asarray(rows)[:,0],np.asarray(rows)[:,1:])
 return lambda y:roll(f(np.clip(y,f.x[0],f.x[-1])))
def uv(m=20,n=32,wrap=False):return np.meshgrid(np.linspace(0,1,n,endpoint=not wrap),np.linspace(0,1,m))
def tex(x,y):return xyz((SIZE[2]+x)/SIZE[0],y/SIZE[1])
def rect(w,h,a,b):return (w*cos(a),h*sin(b))
def bone(n,p,a,b):B[n]={'parent':p,'a':list(a),'b':list(b)}
def shifts(y,ks):
 w={ks[0]:1.}
 for key,h,r in ks[1:]:
  q=fade((y-h+r)/(2*r))
  w={k:v*(1-q) for k,v in w.items()};w[key]=q
 return w
side={1:'left',-1:'right'}
def body(y):return shifts(y,['chest',('spine',SIZE[3],.050*SIZE[1]),('hips',SIZE[4],.038*SIZE[1])])
def put(name,p,col,w='head',wrap=False,morph=None,uv=None,normal=None,faces=None,reverse=False,ink=None):
 if ink is not None: INK[name]=ink
 p=np.asarray(p);z=p.shape[:-1];pts=p.reshape(-1,3)
 if callable(w):w=w(*roll(p))
 if isinstance(w,str):w={w:1}
 weights={k:np.broadcast_to(val,z).ravel().astype(np.float32) for k,val in w.items()}
 if faces is None:
  a=np.arange(len(pts)).reshape(z)
  f=np.stack([a[:-1],np.roll(a[:-1],-1,axis=1),np.roll(a[1:],-1,axis=1),a[1:]],axis=2)
  faces=(f if wrap else f[:,:-1]).reshape(-1,4)
 F=np.asarray(faces,np.int32)
 if normal is not None:
  a,b,c=pts[F[:,0]],pts[F[:,1]],pts[F[:,2]]
  fn=np.cross(b-a,c-a)
  out=(a-pts.mean(0) if isinstance(normal,str) else normal)
  # y image-space points down, reflect for right-handed export
  if np.sum(fn*out)>0: reverse=not reverse
 if reverse:F=F[:,::-1]
 D=V.setdefault(name,{'p':[],'f':[],'c':[],'w':{},'m':{},'uv':[],'n':0})
 ix=D['n'];D['n']+=len(pts)
 D['p'].append(pts.astype('f'));D['f'].append(F+ix)
 D['c'].append(np.broadcast_to(rgb(col),p.shape).reshape(-1,3))
 if uv is not None:D['uv'].append(uv.reshape(-1,2))
 for k,a in weights.items():D['w'].setdefault(k,[]).append((ix,a))
 for k,val in (morph or {}).items():D['m'].setdefault(k,[]).append((ix,val.reshape(-1,3)-pts))
def flush():
 models={}
 for name,d in V.items():
  n=d['n']
  def stack(a,sh):
   r=np.zeros(sh,'f')
   for i,v in a:r[i:i+len(v)]=v
   return r
  vs=np.vstack(d['p']);c=np.rint(np.clip(np.vstack(d['c']),0,255)).astype('u1')
  tex=np.vstack(d['uv']).astype('f') if d['uv'] else None
  if tex is not None and len(tex)!=n: raise ValueError(f"{name}: missing UVs")
  if not np.isfinite(vs).all() or not np.isfinite(c).all(): raise ValueError(f"{name}: invalid values")
  w={k:stack(v,n) for k,v in d['w'].items()}
  if not all(k in B for k in w):raise ValueError(f'{name}: missing bones {w.keys()-B.keys()}')
  if not np.isfinite(sum(w.values())).all() or abs(sum(w.values())-1).max()>.001 or any(a.min() < -.00001 for a in w.values()): raise ValueError(f'{name}: invalid weights')
  models[name]=[vs,np.vstack(d['f']),c,w,{k:stack(v,vs.shape) for k,v in d['m'].items()},tex]
 print(len(B),'bones',len(models),'meshes',sum(len(m[0]) for m in models.values()),'points')

 return models
def ring(rows,m=32,n=48,expo=1):
 # (y, centre x, centre d, radius x, radius d)
 a,t=uv(m,n,True);y=rows[0][0]+t*(rows[-1][0]-rows[0][0]);a*=2*pi
 x,d,w,h=prof(rows)(y)
 sp=lambda z: np.sign(z)*abs(z)**expo
 return x+sp(sin(a))*w,y,d+sp(cos(a))*h,a,t
def lathe(name,rows,colour,w='head',m=24,n=36,expo=1):
 x,y,d,a,t=ring(rows,m,n,expo)
 if callable(colour):cc=colour(x,y,d,a,t)
 else:cc=mul(colour,.79+.19*mx(0,cos(a+.55))+.095*sin(pi*t))
 put(name,xyz(x,y,d),cc,w,True,normal='out')
def drop(name,c,r,col,w='head',axes=None,m=12,n=18):
 u,t=uv(m,n,True);a=u*2*pi;p=(t-.5)*(pi-.003);q=xyz(cos(p)*sin(a),sin(p),cos(p)*cos(a));pt=q*np.array(r)
 if axes is not None:pt=pt@np.array(axes);q=q@np.array(axes)
 l=sat(q@np.array([-.32,-.65,.68]))
 clr=col(q,u,t) if callable(col) else mix(mul(col,.71+.31*l), 'fff7dc',.35*l**20)
 put(name,np.asarray(c)+pt,clr,w,True,normal='out')
def spline(path,sz=32):
 path=np.asarray(path,float);t=np.cumsum(np.r_[0,np.linalg.norm(np.diff(path[:,:3],axis=0),axis=1)])
 return CS(t/t[-1],path,bc_type='natural')(np.linspace(0,1,sz))
def pipe(name,path,col,w='head',m=24,n=10,up=(0,0,1),ratio=1.,outline=.0):
 center=spline(path,m)
 q=center[:,:3];r=mx(.018,center[:,3,None,None]);v=norm(np.gradient(q,axis=0));h=norm(np.cross(v,up));i=norm(np.cross(h,v))
 for j in range(1,len(h)):
  if (h[j]*h[j-1]).sum()<0:h[j]*=-1;i[j]*=-1
 u,t=uv(m,n,True);a=2*pi*u;xx=sin(a);zz=cos(a)
 dr=h[:,None]*xx[...,None]+ratio*i[:,None]*zz[...,None];p=q[:,None]+r*dr
 if callable(col):color=col(xx,t,zz,p)
 else:color=mul(col,.8+.20*sat(zz)+.115*bell((xx+.37)/.27)*sat(zz)-outline*abs(xx)**10)
 put(name,p,color,w,True,normal='out')
def metal(q,u,t):
 a=q@[-.47,-.54,.7]
 c=mix('773611','e49537',sat(a*1.35+.7));c=mix(c,'fff2ad',sat(.7*bell((a-.22)/.22)+bell((a-.86)/.13)))
 return mix(c,'fffdf0',bell((a-1)/.04))
