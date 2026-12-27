"""Pipra's face. Dimensions were read off the 1024 x 1536 drawing."""
from tammi3d.atelier.weave import *

profile = prof([
    [232,1,17,16], [263,104,119,-93], [303,154,154,-122],
    [361,177,168,-145], [418,183,166,-150], [457,180,163,-145],
    [494,170,157,-123], [524,154,146,-110], [550,130,131,-80],
    [571,99,111,-56], [586,59,89,-17], [594,28,64,18], [596,1,42,41],
])


def cheek(x, y):
    r, near, far = profile(y)
    q = sat(abs(x) / r)
    depth = (near+far)*.5 + .5*(near-far)*sqrt(mx(0,1-q**2.43))
    # Hollow eye sockets, full cheeks, a little bridge and a rounded snub nose.
    return (depth - 3.2*bell((abs(x)-84)/42)*bell((y-445)/42)
            + 6*bell((abs(x)-108)/36)*bell((y-515)/32)
            + 5*bell(x/16)*bell((y-469)/30)
            + 10*bell((x+2)/13)*bell((y-494)/10))


def plane(x, y, lift=1.):
    return xyz(x, y, cheek(x,y)+lift)


def shell():
    u,v = uv(133,164,True)
    a = 2*pi*u
    y = 414 - 182*cos(v*pi)
    w,fore,back = profile(y)
    x = w*sin(a)
    z = np.where(cos(a)>=0,cheek(x,y),(fore+back)/2+(fore-back)*cos(a)*.5)
    light = sat(.72*cos(a)-.32*sin(a)+.48*bell((y-473)/91))
    skin = mix('d6815a','ffdab5',sat(light*.87+.17))
    skin = mix(skin,'fff2df',.18*bell(x/112)*bell((y-498)/136))
    skin = mix(skin,'f59a71',.33*bell((abs(x)-116)/47)*bell((y-514)/28))
    skin = mix(skin,'e8875e',.29*bell((x+2)/14)*bell((y-497)/7))
    skin = mix(skin,'c66446',.29*sat((378-y+.0013*x*x)/33))
    put('Cheeks and jaw',xyz(x,y,z),skin,wrap=True,normal='out',ink=3.6)
    for s,label in side.items():
        drop('Ear '+label,[s*173,493,10],[32,44,26],
             lambda q,u,t:mix('de7b4d','ffdab6',sat(.55+q[...,2]*.47-.18*q[...,1])))
        INK['Ear '+label]=2.7
        drop('Ear concha',[s*182,495,31],[14,24,8],
             lambda q,u,t:mix('ffb07f','c86945',sat(1.-1.07*t)))
        INK['Ear concha']=0
        pipe('Ear fold',[(s*174,484,37,.4),(s*182,480,39,2),(s*191,488,40,.3)],'9e452d')
        INK['Ear fold']=0
        # Bent inner cartilage is visible around the silhouette in profile.
        u,v=uv(18,46,True)
        z=10+v*15.8*sin(2*pi*u)
        ey=493+v*27*cos(2*pi*u)
        ex=s*(173+32*sqrt(mx(0,1-((ey-493)/44)**2-((z-10)/26)**2))+1)
        tint=mix('de7e56','fcbb8b',sat(.22+(ey-491)/32))
        put('Ear shell in profile',xyz(ex,ey,z),mix(tint,'ffc595',fade((v-.62)/.4)),
            wrap=True,normal=(s,0,0),ink=0)
        t=np.linspace(-1.,1.12,18)
        z=10+13*sin(t)
        ey=495-21*cos(t)
        ex=s*(173+32*sqrt(mx(0,1-((ey-493)/44)**2-((z-10)/26)**2))+2.6)
        pipe('Ear / inside edge',np.column_stack([ex,ey,z,.3+1.45*bell(t/.75)]),
             'a65436',m=21,n=7,up=(s,0,0))
        INK['Ear / inside edge']=0


def eyes(s,label):
    # A patch ending at the skin on all sides. Only the moving eye uses UVs.
    key='blink'+label.title()
    name='Chestnut iris '+label
    u,v = uv(45,60)
    inner = 47 if s==-1 else 46
    x = s*(inner+111*u)
    left = [[47,429,463],[56,411,489],[72,399,506],[86,396,510],
            [106,401,505],[122,415,489],[136,437,477],[149,442,462],[158,433,446]]
    right = [[46,428,466],[58,408,489],[74,399,505],[88,396,510],
             [106,402,505],[124,419,488],[135,439,476],[146,441,459],[157,433,446]]
    hi,lo = prof(left if s==-1 else right)(abs(x))
    y = hi+(lo-hi)*v
    shut = 464-10*sin(pi*u)+3*(u-.5)
    put(name,plane(x,y,1.35+2.6*sin(pi*u)*sin(pi*v)),'ffffff',uv=tex(x,y),
        normal=(0,0,1),morph={key:plane(x,shut+(v-.5)*.14,-1.1)},ink=0)
    u,v=uv(12,47)
    x=s*(42+92*u)
    y=460-14*sin(pi*u)+3*u+(v-.5)*(1.+7*sin(pi*u)**.6)
    put('Closed lash '+label,plane(x,y,-6.),'341c17',normal=(0,0,1),
        morph={key:plane(x,y,2.)},ink=0)
    x=s*(55+86*u)
    y=364-13*sin(pi*u)+4*u+(v-.5)*(.3+13.5*sin(pi*u)**.55)
    put('Brow '+label,plane(x,y,1.65),'261d24',normal=(0,0,1),
        morph={'happy':plane(x,y-5,1.55),'sad':plane(x,y+17*u-9,1.55),
               'angry':plane(x,y-19*u+17,1.55)},ink=0)
    r,t=uv(16,50,True)
    x=s*(109+25*t*cos(r*2*pi))
    y=526+14.7*t*sin(r*2*pi)
    put('Apricot flush',plane(x,y,1.1),mix('ff8d62','ff8053',t),wrap=True,ink=0)
    return name


def smile():
    u,v=uv(24,46)
    for name,w,h,y0,lift,paint in [
        ('Smile edge',34,49,518,1.77,'381914'),
        ('Smile inside',29,41,522,2.46,'af4734'),
        ('Smile tongue',23,26,537,3.35,'ff9674')]:
        a=2*u-1
        x = w*a*(1-.10*v)
        y = y0 + 3*a*a + v*h*mx(.001,1-a*a)**.57
        if name=='Smile tongue':
            y+=4*a*a*(1-v)
            paint=mix('ff8364','ffa583',v)
        targets={}
        for key,sx,sy in [('happy',1.14,1.04),('aa',.97,1.11),('ee',1.06,.55),
                          ('ih',.85,.53),('oh',.57,1.11),('ou',.40,.63),('closed',1.,.042)]:
            targets[key]=plane(x*sx,537+(y-537)*sy+4.5*(1-sy)*(1-a*a),
                               lift if key!='closed' or name=='Smile edge' else -.8)
        put(name,plane(x,y,lift),paint,morph=targets,normal=(0,0,1),ink=0)
    u,v=uv(13,25,True)
    x=-2+4.25*v*cos(2*pi*u)
    y=494+5*v*sin(2*pi*u)
    put('Nose tip',plane(x,y,1.2),mix('ad542b','8d391f',v),wrap=True,ink=0)


def create():
    shell()
    art={eyes(s,label):'source.png' for s,label in side.items()}
    smile()
    return art
