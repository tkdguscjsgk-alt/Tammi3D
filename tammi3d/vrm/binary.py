"""Packed glTF 2.0 streams. The only accepted inputs are local, self-contained files."""
from pathlib import Path
from io import BytesIO
import json,struct,hashlib
import numpy as np
from PIL import Image
D = Path(__file__).resolve().parent
DT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}
NCOMP={'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16,'SCALAR':1}
def schema(name):
    return json.loads((D/'roles.json').read_text(encoding="utf8"))[name]

class Input:
    def __init__(self,path):
        b=path.read_bytes()
        magic,version,length,n,tag=struct.unpack_from('<4sIII4s',b)
        assert magic==b'glTF' and version==2 and length==len(b) and tag==b'JSON'
        self.j=json.loads(b[20:20+n])
        length,typ=struct.unpack_from('<I4s',b,20+n)
        self.bin=b[28+n:]
        assert typ==b'BIN\0' and length==len(self.bin)
        assert not any('uri' in p for p in self.j.get('images',[])+self.j['buffers'])
    def block(self,i):
        v=self.j['bufferViews'][i];start=v.get('byteOffset',0)
        assert v.get('buffer',0)==0
        return self.bin[start:start+v['byteLength']]
    def read(self,i,typ,n,k,offset=0):
        view=self.j['bufferViews'][i]
        dtype=np.dtype(DT[typ]);stride=view.get('byteStride',dtype.itemsize*k)
        return np.ndarray((n,k),dtype,self.bin,view.get('byteOffset',0)+offset,(stride,dtype.itemsize)).copy()
    def acc(self,i):
        a=self.j['accessors'][i]
        nc=NCOMP[a['type']];t=a['componentType']
        arr=self.read(a['bufferView'],t,a['count'],nc,a.get('byteOffset',0)) if 'bufferView' in a else np.zeros((a['count'],nc),dtype=DT[t])
        if 'sparse' in a:
            s=a['sparse'];e=s['indices'];v=s['values']
            ids=self.read(e['bufferView'],e['componentType'],s['count'],1,e.get('byteOffset',0)).ravel()
            arr[ids]=self.read(v['bufferView'],t,s['count'],nc,v.get('byteOffset',0))
        if a.get('normalized'): arr=np.maximum(-1.,arr.astype('f')/np.iinfo(arr.dtype).max)
        return arr
class Result:
    def __init__(self):
        self.j=dict(asset=dict(version='2.0',generator='Tammi 3D / VRM 1.0'),scene=0,scenes=[dict(name='Tammi 3D',nodes=[])],nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[],extensionsUsed=['VRMC_vrm','KHR_materials_unlit'])
        self.bin=bytearray()
        self.texture_mapping={};self.image_mapping={};self.mat_mapping={};self.sampler_mapping={}
    def block(self,data,target=None):
        self.bin.extend(b'\0'*(-len(self.bin)%4))
        view=dict(buffer=0,byteOffset=len(self.bin),byteLength=len(data))
        if target:view['target']=target
        self.bin.extend(data);self.j['bufferViews'].append(view)
        return len(self.j['bufferViews'])-1
    def acc(self,arr,typ,enum=5126,limits=False,role=34962):
        a=np.asarray(arr,dtype=DT[enum]).reshape(-1,NCOMP[typ])
        if not np.all(np.isfinite(a)):raise ValueError('Non-finite data')
        v=self.block(a.tobytes(),role)
        acc=dict(bufferView=v,componentType=enum,count=len(a),type=typ)
        if limits:acc.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
        self.j['accessors'].append(acc)
        return len(self.j['accessors'])-1
    def image(self,name,mime,data):
        image=dict(bufferView=self.block(data),name=name,mimeType=mime)
        self.j.setdefault('images',[]).append(image)
        return len(self.j['images'])-1
    def texture(self,src,idx):
        if idx in self.texture_mapping:return self.texture_mapping[idx]
        source=src.j['textures'][idx]
        img=source['source']
        if img not in self.image_mapping:
            im=src.j['images'][img]
            data=src.block(im['bufferView'])
            # Some source PNGs carry an invalid pHYs pixel aspect ratio and
            # transfer metadata. Leave the compressed pixel stream unchanged.
            if im['mimeType']=='image/png':
                chunks=[data[:8]]
                i=8
                while i<len(data):
                    n=12+struct.unpack_from('>I',data,i)[0]
                    tag=data[i+4:i+8]
                    if tag not in (b'cICP',b'cHRM',b'gAMA',b'pHYs'):
                        chunks.append(data[i:i+n])
                    i+=n
                assert i==len(data)
                data=b''.join(chunks)
            self.image_mapping[img]=self.image(im.get('name',f'Texture {img}'),im['mimeType'],data)
        texture=dict(source=self.image_mapping[img])
        if 'sampler' in source:
            si=source['sampler']
            if si not in self.sampler_mapping:
                arr=self.j.setdefault('samplers',[])
                self.sampler_mapping[si]=len(arr)
                arr.append(src.j['samplers'][si])
            texture['sampler']=self.sampler_mapping[si]
        arr=self.j.setdefault('textures',[]);self.texture_mapping[idx]=len(arr);arr.append(texture)
        return self.texture_mapping[idx]
    def material(self,src,idx):
        if idx in self.mat_mapping:return self.mat_mapping[idx]
        mat=src.j['materials'][idx] if idx is not None else {}
        result={k:v for k,v in mat.items() if k in ('name','doubleSided','alphaMode','alphaCutoff')}
        result.setdefault('name','Tammi 3D')
        result['extensions']={'KHR_materials_unlit':{}}
        pbr=mat.get('pbrMetallicRoughness',{})
        tint=pbr.get('baseColorFactor',[1,1,1,1])
        tex=pbr.get('baseColorTexture')
        if not pbr and mat.get('emissiveTexture'):
            tex=mat['emissiveTexture'];tint=mat.get('emissiveFactor',[1.,1.,1.])+[1.]
        out={'baseColorFactor':np.clip(tint,0,1).tolist()}
        if tex is not None:
            spec=tex.copy();spec['index']=self.texture(src,tex['index'])
            if 'KHR_texture_transform' in spec.get('extensions',{}) and 'KHR_texture_transform' not in self.j['extensionsUsed']:
                self.j['extensionsUsed'].append('KHR_texture_transform')
            out['baseColorTexture']=spec
        result['pbrMetallicRoughness']=out
        self.mat_mapping[idx]=len(self.j['materials']); self.j['materials'].append(result)
        return self.mat_mapping[idx]
    def save(self,path):
        self.bin.extend(b'\0'*(-len(self.bin)%4))
        self.j['buffers']=[dict(byteLength=len(self.bin))]
        js=json.dumps(self.j,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode('utf8')
        js+=b' '*(-len(js)%4)
        glb=struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(self.bin),len(js),b'JSON')+js+struct.pack('<I4s',len(self.bin),b'BIN\0')+self.bin
        path.write_bytes(glb)
