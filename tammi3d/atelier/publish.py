"""Write the actual authored quads, skin, UVs and expressions to a standalone GLB."""
from .weave import *
import struct
import json
def embedded_image(key):
 data=Path(key).read_bytes()
 if str(key).lower().endswith('.png'):
  # Preserve the complete image stream unchanged, omit optional capture metadata.
  chunks=[data[:8]];i=8
  while i<len(data):
   size=int.from_bytes(data[i:i+4],'big')+12
   if data[i+4:i+8] in (b'IHDR',b'PLTE',b'IDAT',b'tRNS',b'IEND'):chunks.append(data[i:i+size])
   i+=size
  data=b''.join(chunks)
 return data
def write(models,output,animate=None,art=None,*,floor=1528,scale=.001,name="Character",line=1.85):
 def coord(a):
  return (np.asarray(a,dtype=float)*[1.,-1.,1.]+[0,floor,0])*scale
 gl=dict(asset=dict(version='2.0',generator='Tammi 3D · Atelier'),extensionsUsed=['KHR_materials_unlit'],scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],skins=[],materials=[],buffers=[],bufferViews=[],accessors=[])
 buf=bytearray();nodes=gl['nodes'];scene=gl['scenes'][0]['nodes'];morphs={}
 def put(b,target=None):
  d=dict(buffer=0,byteOffset=len(buf),byteLength=len(b))
  if target:d['target']=target
  gl['bufferViews'].append(d);buf.extend(b);buf.extend(b'\x00'*(-len(buf)%4));return len(gl['bufferViews'])-1
 def att(x,ty='VEC3',bounds=False,dt='<f4',nm=False,tgt=34962):
  a=np.ascontiguousarray(x,dtype=dt)
  d=dict(bufferView=put(a.tobytes(),tgt),type=ty,componentType={'<f4':5126,'u1':5121,'<u2':5123,'<u4':5125}[dt],count=len(a))
  if bounds:d.update(min=a.reshape(len(a),-1).min(0).tolist(),max=a.reshape(len(a),-1).max(0).tolist())
  if nm:d['normalized']=True
  gl['accessors'].append(d);return len(gl['accessors'])-1
 ix={n:i for i,n in enumerate(B)}
 J={k:coord(d['a']) for k,d in B.items()}
 for k,d in B.items():
  node=dict(name=k,translation=(J[k]-J.get(d['parent'],0)).tolist())
  ch=[ix[a] for a,b in B.items() if b['parent']==k]
  if ch:node['children']=ch
  if not d['parent']:scene.append(len(nodes))
  nodes.append(node)
 mats=np.tile(np.eye(4),(len(j:=list(J)),1,1));mats[:,3,:3]=-np.array(list(J.values()))
 gl['skins']=[dict(name=name,inverseBindMatrices=att(mats,'MAT4',tgt=None),joints=list(ix.values()),skeleton=0)]
 gl['images']=[];gl['textures']=[];gl['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)]
 byfile={}
 for key in dict.fromkeys((art or {}).values()):
  if key in byfile:continue
  idx=len(gl['images']);byfile[key]=idx
  gl['images'].append(dict(name='Surface '+str(idx),bufferView=put(embedded_image(key)),mimeType='image/png' if str(key).lower().endswith('.png') else 'image/jpeg'))
  gl['textures'].append(dict(source=idx,sampler=0))
 # Back-facing, independently tinted contour shells follow the same bones and morphs.
 models=dict(models)
 for label,(v,F,c,w,d,uv) in list(models.items()):
  if label.endswith(' contours'):continue
  thick=INK.get(label,line)
  if not thick:continue
  def extrude(v):
   a,b,e,g=[v[F[:,i]] for i in range(4)]
   n=-np.cross(e-a,g-b)
   normal=np.zeros_like(v)
   for i in range(4):np.add.at(normal,F[:,i],n)
   return v+norm(normal)*thick
  edge=extrude(v)
  contours={key:extrude(v+dp)-edge for key,dp in d.items()}
  colour=np.broadcast_to([51.,25.,21.],c.shape)
  models[label+' contours']=(edge,F[:,::-1],colour,w,contours,None)
 for name,(v,F,c,w,d,uv) in models.items():
  p=coord(v);ww=np.stack(list(w.values()),axis=1)
  I=np.argsort(-ww,axis=1)[:,:4];weights=np.zeros((len(p),4));ids=np.zeros_like(weights)
  weights[:,:I.shape[1]]=np.take_along_axis(ww,I,axis=1);weights/=weights.sum(1,keepdims=True)
  ids[:,:I.shape[1]]=np.array([ix[k] for k in w])[I];ids[weights==0]=0
  f=np.vstack((F[:,[0,1,2]],F[:,[0,2,3]]))
  a,b,e=p[f[:,0]],p[f[:,1]],p[f[:,2]];fn=np.cross(b-a,e-a)
  normal=np.zeros_like(p)
  for i in range(3):np.add.at(normal,f[:,i],fn)
  normal=norm(normal);normal[np.linalg.norm(normal,axis=1)<.96]=[0.,0.,1.]
  A=dict(POSITION=att(p,bounds=True),NORMAL=att(normal),JOINTS_0=att(ids,'VEC4',dt='u1'),WEIGHTS_0=att(weights,'VEC4'))
  if np.any(c!=255):
   l=c.astype('f')/255.;cc=np.where(l<=.04045,l/12.92,((l+.055)/1.055)**2.4)
   A['COLOR_0']=att(np.c_[np.rint(cc*65535),np.full(len(cc),65535)],'VEC4',dt='<u2',nm=True)
  mat=dict(name=name,doubleSided=not name.endswith(' contours'),pbrMetallicRoughness=dict(metallicFactor=0.,roughnessFactor=.93),extensions={'KHR_materials_unlit':{}})
  if uv is not None:
   A['TEXCOORD_0']=att(uv,'VEC2')
   mat['pbrMetallicRoughness']['baseColorTexture']={'index':byfile[art[name]]}
  gl['materials'].append(mat)
  prim=dict(attributes=A,indices=att(f.ravel(),'SCALAR',False,'<u2' if len(p)<65535 else '<u4',False,34963),material=len(gl['materials'])-1)
  mesh={'name':name,'primitives':[prim]}
  if d:
   prim['targets']=[dict(POSITION=att(np.asarray(q)*[scale,-scale,scale],bounds=True)) for q in d.values()]
   mesh['weights']=[0.]*len(d);mesh['extras']={'targetNames':list(d)}
   morphs[len(nodes)]=list(d)
  node={'name':name,'skin':0,'mesh':len(gl['meshes'])}
  scene.append(len(nodes));nodes.append(node);gl['meshes'].append(mesh)
 if animate:
  times,rot,expKeys=animate()
  anim=dict(name='Hello',channels=[],samplers=[])
  time=att(times,'SCALAR',True,tgt=None)
  def chan(n,path,vs,form):
   sample=dict(input=time,output=att(vs,form,tgt=None),interpolation='LINEAR')
   anim['channels'].append(dict(target=dict(node=n,path=path),sampler=len(anim['samplers'])))
   anim['samplers'].append(sample)
  for k,q in rot.items():chan(ix[k],'rotation',q,'VEC4')
  for n,labels in morphs.items():
   vals=np.stack([expKeys.get(k,np.zeros_like(times)) for k in labels],axis=1)
   if vals.any():chan(n,'weights',vals.ravel(),'SCALAR')
  gl['animations']=[anim]
 if not gl['images']:
  del gl['textures'],gl['images'],gl['samplers']
 gl['buffers']=[dict(byteLength=len(buf))]
 js=json.dumps(gl,separators=(',',':'),ensure_ascii=False).encode('utf8');js+=b' '*(-len(js)%4)
 output.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(buf),len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
 print(output,output.stat().st_size)
