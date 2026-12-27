"""Bind a Tammi 3D GLB to a VRM 1.0 T-pose."""
import numpy as np
from PIL import Image
from io import BytesIO
from . import rig, convert
from .binary import Input, Result

class TammiRig(rig.Rig):
    def _align(self):
        super()._align()
        # A chunky shoe must not cross the centreline when the knees straighten.
        # Retain the source foot spacing when it is wider than the hips.
        for side,sign in [('left',1),('right',-1)]:
            hip=self.hum[side+'UpperLeg']
            ankle=self.hum[side+'Foot']
            width=max(sign*self.old[hip,0],sign*self.old[ankle,0])
            shift=sign*width-self.new[hip,0]
            for key in ('UpperLeg','LowerLeg','Foot','Toes'):
                if side+key in self.hum:self.new[self.hum[side+key],0]+=shift

def save_avatar(source,target,thumbnail=None):
    name=source.stem
    src=Input(source)
    out=Result()
    body=TammiRig(src)
    body.read(src)
    # Rigid boots do not flex. Omit optional unweighted toe endpoints.
    used={int(j) for m in body.parts for j in np.unique(m['joints'][m['weights']>0])}
    for toe in ('leftToes','rightToes'):
        if toe in body.hum and body.hum[toe] not in used:body.hum.pop(toe)
    body.skeleton(out)
    keymap,annotations=convert.assign_geometry(src,out,body)
    expressions=convert.make_expressions(keymap)
    # Some expressive displays use the same pixels for emotions, blink and vowels.
    # Blending a closed eye with a second full closure would turn it inside out.
    preset=expressions['preset']
    def nodes(key):
        return {b['node'] for b in preset.get(key,{}).get('morphTargetBinds',[])}
    eyes=nodes('blink')|nodes('blinkLeft')|nodes('blinkRight')
    vowels=set().union(*(nodes(k) for k in ('aa','ih','ou','ee','oh')))
    for key in ('happy','sad','angry','surprised','relaxed'):
        if nodes(key)&eyes:preset[key]['overrideBlink']='blend'
        if nodes(key)&vowels:preset[key]['overrideMouth']='blend'
    for key in ('blink','blinkLeft','blinkRight'):
        if nodes(key)&vowels:preset[key]['overrideMouth']='blend'
    meta=dict(name=name,version='1.0',authors=['Local creator'],licenseUrl='https://vrm.dev/licenses/1.0/',
              avatarPermission='onlyAuthor',commercialUsage='personalNonProfit',allowRedistribution=False,modification='prohibited',
              creditNotation='required',allowExcessivelyViolentUsage=False,allowExcessivelySexualUsage=False,
              allowPoliticalOrReligiousUsage=False,allowAntisocialOrHateUsage=False)
    if thumbnail:
        payload=thumbnail.read_bytes()
        with Image.open(BytesIO(payload)) as im:
            if im.width!=im.height or im.format not in ('JPEG','PNG'):raise ValueError('Expected square PNG or JPEG thumbnail')
            mime=Image.MIME[im.format];im.verify()
        meta['thumbnailImage']=out.image(name+' · Portrait',mime,payload)
    vrm=dict(specVersion='1.0',meta=meta,humanoid=dict(humanBones=body.bones),expressions=expressions,firstPerson=dict(meshAnnotations=annotations))
    out.j['extensions']={'VRMC_vrm':vrm}
    out.j['asset']['generator']='Tammi 3D · VRM 1.0'
    out.j['scenes'][0]['name']=out.j['skins'][0]['name']=name
    out.save(target)
    return dict(bones=len(body.hum),axes=body.axes,rest=body.pos_rest,height=body.height,
                triangles=sum(len(p['f']) for p in body.parts),textures=len(out.texture_mapping),springs=0,
                expressions=[k for group in expressions.values() for k in group],max_lost_weight=body.max_lost_weight)
