"""Joint anchors, twist of the arm, knuckle arcs and finger lengths for Pipra."""
from tammi3d.atelier.weave import *


def skeleton():
    bone('root',None,(0,1528,0),(0,1460,0))
    bone('hips','root',(0,946,0),(0,812,-2))
    bone('spine','hips',(0,812,-2),(0,699,0))
    bone('chest','spine',(0,699,0),(0,603,0))
    bone('neck','chest',(0,603,0),(0,534,14))
    bone('head','neck',(0,534,14),(0,235,0))
    for s, label in side.items():
        def j(name, parent, start, end):
            bone(label+name, parent if parent in B else label+parent,
                 [s*start[0],*start[1:]],[s*end[0],*end[1:]])
        j('Shoulder','chest',(35,647,0),(112,676,0))
        j('UpperArm','Shoulder',(112,676,0),(181,790,1))
        j('LowerArm','UpperArm',(181,790,1),(286,907,22))
        j('Hand','LowerArm',(286,907,22),(326,950,23))
        j('UpperLeg','hips',(113,946,-1),(113,1165,1))
        j('LowerLeg','UpperLeg',(113,1165,1),(113,1390,-8))
        j('Foot','LowerLeg',(113,1390,-8),(113,1460,76))
        j('Toes','Foot',(113,1460,76),(113,1490,144))


def hands(s, label):
    hand, arm = label+'Hand', label+'LowerArm'

    def place(u,t,z):
        # The palm flares out of the wrist, turning in a little toward the hip.
        return xyz(s*(286+.683*t+.729*u),907+.729*t-.683*u,
                   22+z-.345*u+.053*t)

    profile=prof([[-200,-16,10,16,-4],[-186,-16,28,28,-8],[-162,-13,32,31,-9],
                  [-135,-9,30,29,-6],[-110,-7,31,29,-4],[-82,-5,33,31,-3],
                  [-45,-3,28,24,0],[-10,-1,24,19,0],[3,-1,24,19,0],
                  [23,-4,34,20,1],[40,-4,36,19,1],[53,-1,31,15,0],[62,0,19,9,-1],[67,1,1,1,0]])
    a,v=uv(83,36,True)
    t=-200+267*v
    mid,w,d,z=profile(t)
    p=place(mid+w*sin(a*2*pi),t,z+d*cos(a*2*pi))
    blend=shifts(t,[label+'UpperArm',(arm,-155,31),(hand,5,22)])
    light=sat(mx(cos(a*2*pi-.34*s)*.90+.31,.34-.39*cos(a*2*pi+.53*s)))
    colour=mix('e79166','ffd6ad',light)
    colour=mul(colour,.88+.12*fade((t+155)/27))
    put('Forearm and palm '+label,p,colour,blend,True,normal='out',ink=2.8)
    for key,u0,u1,base,length,r in [
            ('Index',-22,-26,46,49,10.5), ('Middle',-6,-7,49,55,10.7),
            ('Ring',10,13,48,50,9.9), ('Little',24,35,43,43,9.1),
            ('Thumb',-23,-55,19,43,12.9)]:
        thumb=key=='Thumb'
        def centre(f):
            u=u0+(u1-u0)*f-(7 if thumb else 1.2)*sin(pi*f)
            return place(u,base+length*f, (-13 if thumb else -9)*f*f+(7 if thumb else 3))
        seg=[0.,.415,.723,1.]
        names=[label+key+part for part in (('Metacarpal','Proximal','Distal') if thumb
                                           else ('Proximal','Intermediate','Distal'))]
        parent=hand
        for name,a,b in zip(names,seg,seg[1:]):
            bone(name,parent,centre(a),centre(b))
            parent=name
        u,v=uv(24,16,True)
        t=v*1.25-.25
        mid=centre(t)
        tangent=norm(np.gradient(mid,axis=0))
        across=norm(np.cross(tangent,[0.,0.,1.]))
        toward=norm(np.cross(across,tangent))
        radius=r*(1.05-.207*t)*sqrt(sat(1-(mx(t-.846,0)/.155)**2))
        pt=mid+radius[...,None]*(across*sin(2*pi*u)[...,None]+toward*cos(2*pi*u)[...,None])
        weights=shifts(t,[hand,(names[0],.015,.167),(names[1],.415,.11),(names[2],.723,.11)])
        colour=mix('e9966c','ffd9b0',sat(mx(.48+.69*cos(2*pi*u),.27-.56*cos(2*pi*u+.41))))
        colour=mix(colour,'ffae87',.27*fade((t-.65)/.35))
        put('Digits '+label,pt,colour,weights,True,normal='out',ink=1.6)


def create():
    skeleton()
    lathe('Neck',[(521,0,3,37,39),(565,0,0,39,37),(600,0,0,43,38),
                  (631,0,0,44,45),(653,0,0,50,53),(677,0,0,46,44)],
          lambda x,y,z,a,t:mix('c67751','ffca95',fade((y-589)/43)*sat(cos(a)+.28)),
          'neck',m=34,n=45)
    for s,label in side.items():
        hands(s,label)
