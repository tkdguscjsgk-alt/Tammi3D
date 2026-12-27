"""Convert weighted mesh and morph data into VRM nodes."""
import re
from collections import defaultdict
import numpy as np
from .binary import schema

def assign_geometry(src,out,rig):
    by_key=defaultdict(list);ann=[]
    ids={rig.names[k]:v for k,v in rig.mapping.items()}
    heads={ids[k] for k in ids if k in ('head','leftEye','rightEye','jaw') }
    for part in rig.parts:
        name,xyz,norm,f,w,j,uv,c=[part[k] for k in ['name','xyz','n','f','weights','joints','uv','color']]
        material=out.material(src,part['mat'])
        mat=out.j['materials'][material]
        geom=dict(POSITION=out.acc(xyz,'VEC3',limits=True),NORMAL=out.acc(norm,'VEC3'),
                  JOINTS_0=out.acc(j,'VEC4',5121 if j.max()<256 else 5123),
                  WEIGHTS_0=out.acc(w,'VEC4'))
        texture=mat['pbrMetallicRoughness'].get('baseColorTexture')
        if texture is not None:
            key='TEXCOORD_'+str(texture.get('texCoord',0))
            if key not in uv:raise ValueError('Missing '+key+' in '+name)
            geom[key]=out.acc(uv[key],'VEC2')
        if c is not None:
            # Keep the linear modulation expected by KHR_materials_unlit. The base texture is untouched.
            geom['COLOR_0']=out.acc(np.clip(c,0,1),'VEC'+str(c.shape[1]))
        indices=out.acc(f,'SCALAR',5123 if f.max()<65535 else 5125,False,34963)
        prim=dict(attributes=geom,material=material,indices=indices)
        mesh=dict(name=name,primitives=[prim])
        node=len(out.j['nodes']);targets=part['targets']
        if targets:
            mesh['extras']={'targetNames':list(targets)}
            mesh['weights']=[0.]*len(targets);prim['targets']=[]
            for idx,(key,v) in enumerate(targets.items()):
                by_key[key].append(dict(node=node,index=idx,weight=1.))
                prim['targets'].append(dict(POSITION=out.acc(v,'VEC3',limits=True)))
        out.j['nodes'].append(dict(name=name,mesh=len(out.j['meshes']),skin=0))
        out.j['meshes'].append(mesh)
        out.j['scenes'][0]['nodes'].append(node)
        attached=set(j[w>0].tolist())
        kind='thirdPersonOnly' if attached.issubset(heads) else ('auto' if attached&heads else 'both')
        ann.append(dict(node=node,type=kind))
    return by_key,ann

def make_expressions(by_key):
    valid=set(schema('expressions')['properties']['preset']['properties'])
    norm=lambda k:re.sub('[^a-zA-Z0-9]','',k).lower()
    presets={norm(k):k for k in valid}
    presets.update(blinkl='blinkLeft',blinkr='blinkRight',eyeblinkleft='blinkLeft',eyeblinkright='blinkRight',
                   smile='happy',a='aa',i='ih',u='ou',e='ee',o='oh')
    p={};custom={}
    for key,binds in by_key.items():
        canonical=key if key in valid else presets.get(norm(key))
        if canonical and canonical not in p and (canonical==key or canonical not in by_key):
            obj=dict(isBinary=False,morphTargetBinds=binds)
            if canonical.startswith('blink'):obj['overrideLookAt']='blend'
            if canonical in ('happy','angry','sad'):obj['overrideMouth']='blend'
            p[canonical]=obj
        else:
            custom[key]=dict(isBinary=False,morphTargetBinds=binds)
            if key=='closed':custom[key]['overrideMouth']='blend'
    if {'blinkLeft','blinkRight'}<=p.keys() and 'blink' not in p:
        p['blink']=dict(isBinary=False,morphTargetBinds=p['blinkLeft']['morphTargetBinds']+p['blinkRight']['morphTargetBinds'],overrideLookAt='blend')
    p.setdefault('neutral',dict(isBinary=False))
    expr=dict(preset=p)
    if custom:expr['custom']=custom
    return expr
