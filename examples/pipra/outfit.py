"""Pipra's acorn tunic. Pattern pieces use the original drawing's pixel grid."""
from tammi3d.atelier.weave import *

CONTOUR='391f18'
GOLD='fcae27'
RUSSET='ab5823'
CLOTH='385433'
SAGE='acc645'
CREAM='ffe9c2'

def skin(x,y,z):
    return body(y)

def power(a,p):
    return np.sign(a)*abs(a)**p

def stroke(tag,path,colour=CONTOUR,r=1.45,bind=skin,up=(0,0,1)):
    INK[tag]=0
    q=np.asarray(path)
    pipe(tag,np.column_stack([q,np.broadcast_to(r,len(q))]),colour,bind,m=len(q),n=6,up=up)

def loop(tag,q,colour=CONTOUR,r=1.4,bind=skin):
    stroke(tag,np.vstack((q,q[0])),colour,r,bind,(0,1,0))

def dash(tag,q,bind=skin,colour='ffca76',pitch=12,r=.81):
    INK[tag]=0
    q=np.asarray(q)
    d=np.cumsum(np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1)])
    n=max(2,int(d[-1]/pitch))
    t=np.arange(n)/n
    t=(t[:,None]+np.array([.12,.74])/n)*d[-1]
    paths=xyz(*(np.interp(t,d,c) for c in q.T))
    for path in paths:
        pipe(tag,np.column_stack([path,[r,r]]),colour,bind,m=2,n=5,up=(0,1,.01))

def hard(tag,c,r,bind=skin,back=False):
    INK[tag+" / gold"]=0
    INK[tag+" / seat"]=.8
    x,y,d=c
    k=-1 if back else 1
    drop(tag+' / seat',(x,y,d),(r+1.7,r+1.7,r*.32),CONTOUR,bind,m=7,n=18)
    drop(tag+' / gold',(x,y,d+k*r*.22),(r,r,r*.37),lambda q,u,t:metal(q*[1,1,k],u,t),bind,m=12,n=20)

def clasp(tag,c,w,h,bind=skin,turn=0):
    INK[tag+' / bevel']=.8
    INK[tag+' / tongue']=1
    # A polished rectangular brass loop bent around a hide insert.
    u,t=uv(15,56,True)
    a=u*2*pi
    b=t*2*pi
    qx,qy=power(sin(a),.4),power(cos(a),.4)
    x=(w+h*.22*cos(b))*qx
    y=(h+h*.22*cos(b))*qy
    z=h*.19*sin(b)
    co,si=cos(turn),sin(turn)
    p=xyz(x*co-y*si,y*co+x*si,z)+c
    glow=.73+.21*sat(sin(b))+.22*bell((b-1.07)/.41)
    col=mix(mul('ef9a20',glow),'fff3b8',.73*bell((qx+.34+qy*.72)/.27)*sat(sin(b)))
    put(tag+' / bevel',p,col,bind,True,normal='out')
    for e in [0,7]:loop(tag+' / bevel edge',p[e],CONTOUR,1.47,bind)
    x,y,z=c
    pipe(tag+' / tongue',[[x-w*co,y-w*si,z,2.9],[x-w*.65*co,y-w*.65*si,z+4,3],[x+4*co,y+4*si,z+5,2]],'e99c26',bind,n=10,m=12)

def bodice():
    rows=[(596,28,30),(620,58,55),(650,108,76),(688,120,88),(747,114,86),(814,104,81),(852,110,85),(874,117,89)]
    f=prof(rows)
    u,t=uv(68,112,True)
    a=2*pi*u
    y=596+278*t
    w,r=f(y)
    q=power(sin(a),.87)
    d=power(cos(a),.87)
    x=w*q
    z=r*d
    shade=1.01+.06*cos(a+.32)-.22*abs(q)**3-.07*bell((t-.88)/.1)
    col=mul(CLOTH,shade)
    col=mix(col,'203822',.73*fade((abs(q)-.60-1.65*abs(t-.74))/.022))
    col=mix(col,'213c25',.65*fade((.35-t-.08*abs(q))/.04))
    col=mix(col,'223727',.74*fade((abs(q)-.36-1.59*abs(t-.92))/.02))
    put('Waistcoat / darts',xyz(x,y,z),col,skin,True,normal='out')
    def surface(x,y):
        w,r=f(y)
        return r*mx(0,1-abs(x/w)**2.3)**(1/2.3)
    for k in (1,-1):
        v=np.linspace(650,855,41)
        x=v*0-12
        stroke('Waistcoat / fly',xyz(x,v,(surface(x,v)+.73)*k),'263e24',1.41)
    for y in [704,746]:
        hard('Tunic snaps',(9,y,surface(9,y)+1.25),14)
    # Fitted linen collar. Each lobe starts at the neck, lies on the shirt
    # and turns under into the shoulder seam as it goes round the back.
    u,t=uv(40,136,True)
    a=u*2*pi
    side=sin(a)
    front=cos(a)
    arc=15*bell((abs(side)-.53)/.25)
    y=589+t*(59+22*sat(-front)+arc+9*sat(front)*bell(side/.13)-9*side**2)
    wx,depth=f(y)
    radius=wx+7+7*bell((t-.67)/.44)
    depth=depth+7+3*bell((t-.77)/.29)
    x=power(side,.85)*radius
    z=power(front,.85)*depth
    z+=9*sat(front)*sin(pi*t)
    col=mix('ffeacb','e2ae7b',.28*abs(side)**2+.26*bell(t/.26))
    linen=xyz(x,y,z)
    put('Linen / roll',linen,col,skin,True,normal='out')
    loop('Linen / neckline',linen[0],CONTOUR,1.85)
    loop('Linen / hem',linen[-1],CONTOUR,1.97)
    dash('Linen / topstitch',linen[-4]+xyz(side[-4],0,front[-4])*1.15,colour='cf9056',pitch=9,r=.78)
    stroke('Linen / fold',linen[:,0],CONTOUR,1.65)
    x=np.linspace(-102,102,43)
    y=698-25*(x/102)**2
    stroke('Waistcoat / yoke',xyz(x,y,-surface(x,y)-1),'223925',1.61)
    dash('Waistcoat / topstitch',xyz(x,y+4,-surface(x,y+4)-1.5),colour='818651')

def tails():
    # One continuous flared coat, opening below the belt.
    def wrap(u,t,off=0):
        alpha=(.025+.134*t)*t
        a=alpha+u*(2*pi-2*alpha)
        r=108+105*t
        depth=84+37*t
        pleat=(2.2*cos(9*a+.21)-1.5*sin(5*a-.31))*t*t
        q=power(sin(a),.89)
        x=(r+pleat+off)*q
        y=850+(185-37*abs(q)**2+.8*pleat)*t
        z=(depth+pleat+off)*power(cos(a),.89)
        return xyz(x,y,z)
    u,v=uv(48,144)
    p=wrap(u,v)
    d=1+.06*cos(2*pi*u+.38)-.19*abs(sin(2*pi*u))**3-.08*bell((v-.055)/.23)
    d-=.13*fade((abs(sin(2*pi*u))-.59-1.2*abs(v-.12))/.03)*v
    d-=.1*fade((.008-abs(u-.5))/.006)*v
    put('Peplum / split tails',p,mul(CLOTH,d),skin,normal='out')
    a,t=uv(8,144)
    trim=wrap(a,.89+.11*t,1.6)
    put('Peplum / chartreuse border',trim,mul(SAGE,.79+.18*abs(cos(a*2*pi))+.13*bell((t-.21)/.32)),skin,normal='out')
    stroke('Peplum / hemline',trim[-1],CONTOUR,2.15,up=(0,1,0))
    stroke('Peplum / welt',trim[0],'5b641f',1,up=(0,1,0))
    for sideA in (0,1):
        u,v=uv(47,8)
        q=wrap(abs(sideA-u*(.015-.005*v)),v,3.32)
        put('Peplum / vent',q,mul(SAGE,.94+.09*cos(pi*u)),skin,normal=[0,0,1])
        stroke('Peplum / vent edge',q[:,0],CONTOUR,2.02)
    for aa,tt,bc in [(.068,.825,1),(.932,.82,-1),(.50,.788,1)]:
        for k in [1,-1]:
            u,v=uv(21,11)
            w=.011*sin(pi*v)**.83
            s=aa+k*(.003+.024*v+w*(u*2-1))
            g=tt-v*(.164+.06*(k==bc))-.016*(u*2-1)*sin(pi*v)
            p=wrap(s,g,3+2.7*sin(pi*u)*sin(pi*v))
            col=mul(SAGE,.81+.25*sin(pi*u)+.12*sat(2*u-1))
            put('Peplum / sprig',p,col,skin,normal=[0,0,1 if aa!=.5 else -1])
            stroke('Peplum / vein',p[:,5],'eff17f',1*sin(pi*v[:,0])+.06)

def waist():
    rows=[(814,0,0,103,79),(815,0,0,115,90),(820,0,0,119,92),(854,0,0,123,95),(860,0,0,120,94),(862,0,0,108,79)]
    x,y,z,a,t=ring(rows,22,76,.83)
    y+=10*cos(a)**2
    p=xyz(x,y,z)
    c=mul('945022',.91+.10*cos(a+.31)+.06*sin(t*pi)-.11*abs(sin(a))**4)
    put('Leather / waist',p,c,skin,True,normal='out')
    for i in [2,-3]:
        loop('Leather / belt edges',p[i],CONTOUR,2.06)
    for k in [5,-6]:
        dash('Leather / belt stitch',p[k]+xyz(sin(a[k]),0,cos(a[k]))*1.1,pitch=12,r=.89)
    clasp('Belt buckle',(-4,849,99),29,20)
    for k in [-1,1]:
        lathe('Belt / keepers',[(821,k*76,73,7,6),(826,k*76,74,10,10),(863,k*76,75,10,9),(866,k*76,74,6,4)],'68321b',skin,m=10,n=16,expo=.52)
        hard('Belt / back rivets',(k*22,852,-102),5.6,back=True)
    drop('Belt / back tab',(0,850,-95),(38,17,8),'69351f',skin)

def sleeves(k,side_name):
    ux,uy=.517,.856
    def b(x,y,z):
        dist=ux*(x*k-112)+uy*(y-676)
        m=fade((dist+49)/72)
        return {'chest':1-m,side_name+'UpperArm':m}
    def loc(l,w,d):
        return xyz(k*(112+ux*l+uy*w),676+uy*l-ux*w,d)
    u,v=uv(50,70,True)
    a=u*2*pi
    r=prof([(-59,2,1),(-50,31,31),(-27,51,58),(5,61,66),(52,66,76),(74,69,74),(98,55,59),(111,41,45)])
    l=-59+170*v
    w,h=r(l)
    pleat=sin(a*8+v*2)*5.1*bell((v-.89)/.175)
    p=loc(l,sin(a)*(w+pleat),cos(a)*(h+pleat))
    c=mul('ffb936',1+.06*cos(a+.3)-.16*abs(sin(a))**3-.11*fade((v-.717)/.17))
    c=mix(c,'c47318',.62*fade((-.03-14*abs(a-.32-.28*v)+v)/.37)*fade((v-.45)/.2))
    c=mix(c,'d67d1f',.77*fade((-sin(a)-.73-1.52*abs(v-.85))/.046))
    put('Sleeves / lantern',p,c,b,True,normal='out')
    for f in [-1,1]:
        for i in [-1,1]:
            v=np.linspace(.58,.956,18)
            l=-59+170*v
            w,h=r(l)
            a=.48*i+(.88-v)*i*.69
            if f<0:a=pi-a
            pleat=sin(a*8+v*2)*5.1*bell((v-.89)/.175)
            path=loc(l,sin(a)*(w+pleat+1.1),cos(a)*(h+pleat+1.1))
            stroke('Sleeves / fold',path,'b46217',.19+2.65*fade((v-.64)/.283),b)
    u,t=uv(10,56,True)
    a=2*pi*u
    l=np.array([90,91,93,100,115,121,123,124,122,115])[:,None]
    r=np.array([54,59,60.5,61,60,60,58,54,36,23])[:,None]
    p=loc(l+3*cos(a)**2,r*sin(a),r*1.08*cos(a))
    col=mix(mul('ffb327',.92+.08*cos(a)),'6a3519',fade((t-.68)/.2))
    put('Sleeves / facing',p,col,b,True,normal='out')
    for i in [3,6]:loop('Sleeves / facing piping',p[i],CONTOUR,2.11,b)
    dash('Sleeves / topstitch',loc(104,r[3]*sin(a[3])*1.02,r[3]*1.1*cos(a[3])),b,colour='ffdb69')


def legs(k,n):
    thigh=n+'UpperLeg'
    shin=n+'LowerLeg'
    foot=n+'Foot'
    def hose(x,y,z):
        return shifts(y,[thigh,(shin,1165,62)])
    x,y,z,a,t=ring([(999,112,0,43,45),(1078,110,-2,54,64),(1158,113,2,49,58),(1212,118,1,52,58),(1287,121,-1,46,54),(1354,125,-6,43,51)],38,48,.89)
    v=xyz(k*x,y,z)
    col=mul('393950',.96+.07*cos(a+.44)-.22*abs(sin(a))**4-.28*fade((1139-y)/47))
    fold=fade((y-1161)/80)*fade((1267-y)/45)
    col=mix(col,'28283f',.68*fold*fade((.245-abs(sin(a)+.49+.0028*(y-1165)))/.061))
    put('Stocking / '+n,v,col,hose,True,normal='out')
    # Rolled shorts
    x,y,z,a,t=ring([(889,56,0,50,62),(933,65,0,61,73),(991,81,0,79,83),(1059,97,-1,84,92),(1093,100,0,82,91)],46,62,.69)
    c=mul('b25d28',1-.13*abs(sin(a))**2+.062*cos(a-.2)-.24*fade((1056-y-15*sin(a))/28))
    c=mix(c,'793820',.39*fade((.23-abs(sin(a)-.46)-.003*abs(y-1071))/.029))
    put('Breeches / '+n,xyz(k*x,y,z),c,thigh,True,normal='out')
    x,y,z,a,t=ring([(1057,100,1,86,91),(1060,101,0,90,99),(1071,102,0,93,99),(1104,103,0,93,98),(1113,103,0,90,96),(1116,103,0,50,56)],27,56,.75)
    p=xyz(k*x,y-9*sin(a),z)
    col=mul('bc6a33',.92+.09*cos(a)-.13*abs(sin(a))**2+.1*bell((t-.148)/.07))
    put('Breeches / cuff '+n,p,col,thigh,True,normal='out')
    for i in [3,-4]:loop('Breeches / hem '+n,p[i],CONTOUR,1.92,thigh)
    dash('Breeches / stitch '+n,p[7]+xyz(k*sin(a[7]),0,cos(a[7]))*1.18,thigh,'ee9146',12,.96)
    # Ankle boots, with a folded shearling cuff
    x,y,z,a,t=ring([(1316,125,-4,56,63),(1353,126,-4,66,70),(1383,129,-4,61,66),(1424,131,4,57,76),(1452,133,27,66,94),(1469,137,33,74,100),(1491,139,34,77,104),(1500,139,31,76,102)],50,58,.73)
    col=mul('b7662b',.92+.092*cos(a)-.145*abs(sin(a))**3+.095*bell((sin(a)+.24)/.31)*bell((y-1457)/42))
    col=mix(col,'7b391c',.79*fade((1437-y+9*sin(a))/34))
    col=mix(col,'e39a52',.83*bell((y-1462+4*sin(a))/3.42)*bell((a-5.97)/.29))
    def shoe(x,y,z):return shifts(y,[shin,(foot,1392,46)])
    put('Boot / leather '+n,xyz(k*x,y,z),col,shoe,True,normal='out')
    for i in [-1,1]:
        path=xyz(k*x[:,i*18],y[:,i*18],z[:,i*18])
        stroke('Boot / quarter '+n,path,'7d3a1e',1.81,shoe)
    x,y,z,a,t=ring([(1491,139,36,77,103),(1495,139,35,79,106),(1501,139,35,79,106),(1524,139,35,78,104),(1527,139,35,75,99),(1528,139,35,.1,.1)],23,54,.682)
    c=mul('673d29',.84+.11*cos(a)+.14*bell((y-1498)/3))
    p=xyz(k*x,y,z)
    put('Boot / sole '+n,p,c,foot,True,normal='out')
    loop('Boot / welt '+n,p[4],CONTOUR,1.88,foot)
    dash('Boot / linen thread '+n,p[7]+xyz(k*sin(a[7]),0,cos(a[7]))*2.4,foot,'e1a673',12,1.18)
    x,y,z,a,t=ring([(1304,127,-5,49,54),(1306,127,-5,63,71),(1319,127,-5,72,76),(1350,128,-4,73,77),(1363,128,-4,79,82),(1369,128,-4,79,82),(1374,128,-4,65,67)],28,64,.764)
    y+=6*sin(a)+3*sin(a*3)
    p=xyz(k*x,y,z)
    c=mul(CREAM,.87+.12*cos(a+.31)+.043*sin(pi*t))
    c=mix(c,'daa376',.51*fade((sin(a)-.42-1.65*abs(t-.81))/.034))
    put('Boot / shearling '+n,p,c,shin,True,normal='out')
    loop('Boot / fleece hem '+n,p[-3],CONTOUR,1.6,shin)
    x,y,z,a,t=ring([(1372,129,-5,60,67),(1376,129,-5,67,73),(1407,130,-5,67,74),(1411,130,-5,60,67)],16,56,.78)
    p=xyz(k*x,y+6*sin(a),z)
    put('Boot / ankle strap '+n,p,mul('8f481c',.9+.14*cos(a)),shoe,True,normal='out')
    for i in [2,-3]:loop('Boot / buckle edge '+n,p[i],CONTOUR,1.48,shoe)
    clasp('Boot buckle '+n,(k*129,1390,72),20,20,shoe,.12*k)
    pipe('Boot / tab '+n,[[k*129,1362,-85,10],[k*129,1330,-84,11],[k*129,1306,-78,10],[k*129,1307,-59,8]],'81421d',shin,ratio=.36)
    hard('Boot rivets '+n,(k*129,1348,-89),5,shin,True)

def sling():
    # Contoured leather ribbon round the shoulder to the opposite hip.
    paths=[
        [[-74,633,-25],[-74,631,0],[-76,644,33],[-70,665,73],[-57,697,85],[-34,740,90],[-10,781,88],[25,822,98],[47,857,102],[78,895,87],[108,929,88]],
        [[-74,633,5],[-74,636,-22],[-76,653,-60],[-65,691,-81],[-40,729,-88],[12,790,-90],[53,836,-98],[86,868,-88],[124,891,-60],[150,907,-20],[155,914,18],[146,917,55],[141,918,80]]
    ]
    for i,path in enumerate(paths):
        q=spline(path,104)
        x,y,z=q.T
        if i:
            normal=norm(xyz(fade((y-836)/56),0,z/82))
            normal[0]=[0,0,-1]
            normal[:14]=[0,0,-1]
            sideways=norm(np.cross(np.gradient(q,axis=0),normal))
        else:
            normal=np.array([0,0,1])+q*0
            sideways=norm(np.cross(np.gradient(q,axis=0),normal))
        if i:sideways[0]=sideways[1]
        for k in range(1,len(q)):
            if sideways[k]@sideways[k-1]<0:sideways[k]*=-1
        u,t=uv(104,14)
        p=q[:,None]+(u[...,None]-.5)*39*sideways[:,None]
        p+=normal[:,None]*(1.65*sin(pi*u[...,None]))
        x,y,z=np.moveaxis(p,-1,0)
        radius=108+105*np.clip((y-850)/160,0,1)
        depth=84+37*np.clip((y-850)/170,0,1)
        mag=(abs(x/radius)**2.245+abs(z/depth)**2.245)**(1/2.245)
        press=fade((y-860)/26)*mx(0,1.046/mag-1)
        p[...,0]*=1+press
        p[...,2]*=1+press
        c=mul('aa5c29',.925+.13*sin(pi*u)-.17*abs(2*u-1)**8+.04*sin(t*31))
        put('Sling / full grain',p,c,skin,normal=[0,0,(-1)**i])
        for j in [0,-1]:
            stroke('Sling / dyed edges',p[:,j],CONTOUR,1.94)
        for j in [2,-3]:
            dash('Sling / stitch',p[:,j]+normal*1.25,pitch=11,r=.98)
    clasp('Sling / sliding clasp',(-25,760,94),24,21,skin,-.595)

def bag():
    # All-gusset pouch. The flap, button and blossom share one tilted local frame.
    frame=Rotation.from_euler('zyx',[-9,15,-3],degrees=True).as_matrix()
    def Q(x,y,z):
        return np.array([143,955,89])+xyz(x,y,z)@frame.T
    def ovalp(tag,p,r,c):
        drop('Satchel / '+tag,Q(*p),r,c,skin,axes=frame.T,m=14,n=25)
    for i,rows in enumerate([
        [(-85,0,0,32,18),(-74,0,0,58,30),(-46,0,0,69,35),(38,0,0,72,35),(68,0,0,63,30),(80,0,0,41,20),(83,0,0,5,2)],
        [(-79,0,23,41,9),(-61,0,25,64,14),(-25,0,28,66,15),(41,0,28,67,14),(65,0,27,57,12),(76,0,20,33,8),(79,0,16,6,6)],
        [(-85,0,9,38,5),(-79,0,28,59,13),(-59,0,37,65,15),(-21,0,42,62,13),(5,0,43,51,11),(15,0,44,28,8),(17,0,46,11,6)]
    ]):
        x,y,z,a,t=ring(rows,38,54,.68)
        p=Q(x,y,z)
        col=mul(['77381c','aa5c25','a45422'][i],.91+.11*cos(a)-.13*abs(sin(a))**4+.074*sin(4*t))
        col=mix(col,'723619',.41*fade((sin(a)-.37-2*abs(t-.78))/.035))
        put('Satchel / '+['gusset','front','flap'][i],p,col,skin,True,normal='out')
        if i>0:
            stroke('Satchel / edges',p[:,13],CONTOUR,1.38)
            stroke('Satchel / edges',p[:,-13],CONTOUR,1.38)
            q=np.linspace(-1,1,33)
            dash('Satchel / saddle stitches',Q(q*56,[0,64,1][i]-18*abs(q)**3,[0,42,55][i]-6*abs(q)**3),pitch=10,r=1.22)
    ovalp('clasp tab',(0,18,47),(17,26,9),'75371d')
    hard('Satchel / stud',Q(0,26,56),11)
    for i in range(5):
        a=i*2*pi/5
        q=Q(14*sin(a),-31-14*cos(a),56)
        drop('Satchel / blossom',q,(10,14,6),'ffc23c',skin,axes=Rotation.from_euler('z',a).as_matrix().T@frame.T,m=14,n=20)
    ovalp('flower eye',(0,-31,62),(8,8,4),'7e4019')

def create():
    INK.update({"Peplum / sprig":1,"Peplum / chartreuse border":0,"Peplum / vent":0,"Satchel / blossom":1.4,"Satchel / flower eye":.6})
    bodice()
    tails()
    waist()
    lathe('Breeches / yoke',[(872,0,0,92,60),(914,0,-4,104,73),(1012,0,-3,122,78),(1034,0,-3,87,63),(1050,0,-3,48,38),(1057,0,-3,4,6)],'9b4a22',skin,m=31,n=51)
    for k,n in side.items():
        legs(k,n)
        sleeves(k,n)
    sling()
    bag()
