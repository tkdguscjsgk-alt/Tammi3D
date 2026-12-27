"""Pipra's citrus blossom hat and midnight bob, measured in the source drawing.

The hat is a pair of continuous fitted shells. Creases, edging and felt
highlights are sampled straight from those surfaces, including the back.
"""
from tammi3d.atelier.weave import INK, bell, cos, fade, mix, mul, pi, pipe, prof, put, roll, sat, sin, sqrt, uv, xyz
import numpy as np


def lift(a):
    # Raised front edge frames the eyes. Keep the ear and the side curls visible.
    k=cos(a)
    return 165*(1.003-.5*(k+sqrt(k*k+.014)))+6*sin(a)**2


def scallop(a):
    return (sqrt(sin(a*6)**2+.008)-.089)**.81


# Arc length, radius and vertical fall of the folded brim.
_crown = prof([
    [0,.18,108],[.08,68,115],[.19,129,131],[.31,189,158],
    [.45,249,184],[.58,289,215],[.68,308,235],[.74,312,245],
    [.81,307,252],[.88,292,255],[.94,264,251],[1.,182,238]])


def shell(a,t):
    r,y = _crown(t)
    h = lift(a)
    ridge = scallop(a)
    drape = fade((t-.031)/.74)
    fold = (1-ridge)*fade((t-.39)/.44)
    k = bell(sin(6*a)/.158)*fade((t-.39)/.35)
    r -= (fold*3+k*2.8)
    y += h*drape+(ridge*22-5)*fade((t-.59)/.29)-1.3*k
    return xyz(r*sin(a),y,r*cos(a)*(.934-.063*cos(a)))


def tip(a):
    return .245+.153*(scallop(a)+.035)


def calyx(a,t):
    u = t*tip(a)
    p = shell(a,u)
    pad = (4+6*scallop(a))*fade(t*2.65)*(1-.96*fade((t-.86)/.175))
    return p+xyz(sin(a)*.56,-1.,cos(a)*.56)*pad[...,None]


def hat():
    u,t=uv(68,336,True)
    a=u*2*pi
    p=shell(a,t)
    warmth = .22+.78*fade((cos(a+.51)+.97)/1.73)
    crease = bell(sin(a*6)/.23)*fade((t-.41)/.31)
    light = .88+.12*warmth-.06*crease+.034*bell((t-.55)/.092)
    c=mul('ffb32e',light)
    c=mix(c,'c36b16',.87*fade((t-.614-.035*scallop(a)+.017*sin(a))/.028))
    c=mix(c,'833b13',.83*fade((t-.849)/.079))
    c=mix(c,'793813',.83*bell(sin(a*6)/.065)*fade((t-.54)/.18))
    c=mul(c,1-.033*bell((t-tip(a)-.02)/.027))
    put('Blossom | folded panels',p,c,wrap=True,normal='out')
    # Taper each panel seam before reaching the stitched edge.
    for j in range(12):
        u,v=uv(48,6)
        t=.525+v*.365
        a=j*pi/6+(u-.5)*.0175*fade((.032+v)/.38)
        p=shell(a,t)+xyz(sin(a),-.32+v,cos(a))*1.65
        put('Blossom | panel seam',p,mul('75360e',.98-.22*v),reverse=True)
    u,v=uv(5,312,True)
    a=u*2*pi
    t=.882+v*.023
    p=shell(a,t)+xyz(sin(a),1,cos(a))*1.4
    put('Blossom | shadow hem',p,'522514',wrap=True,reverse=True)
    # The calyx is a second real shell with a rolled, stitched scallop.
    u,v=uv(41,336,True)
    a=u*2*pi
    p=calyx(a,v)
    c=mul('ffbc35',.92+.08*fade((cos(a+.67)+.91)/1.88)+.033*scallop(a))
    c=mix(c,'c87320',.82*fade((v-.84)/.095))
    put('Blossom | upper florets',p,c,wrap=True,normal='out')
    u,v=uv(6,396,True)
    a=u*2*pi
    p=calyx(a,.942+v*.052)+xyz(.65*sin(a),-.86,.65*cos(a))*1.16
    put('Blossom | petal binding',p,'7b3614',wrap=True,reverse=True)
    for j in range(12):
        # Tiny paired stitches and a sliver of sunlight in each petal.
        for shift,len_,dy in [(-.103,.075,.0),(-.003,.04,.013)]:
            u,v=uv(7,10)
            a=(j+.5)*pi/6+shift+(u-.5)*len_+.011*v
            t=.47+dy+.035*v-.008*u+.011*abs(u-.5)
            p=shell(a,t)+xyz(sin(a),-1,cos(a))*.97
            put('Blossom | glaze',p,mul('ffd578',.916+.074*sat(cos(a))),reverse=True)
        for offset in [-.09,0,.09]:
            u,v=uv(6,9)
            a=(j+.5)*pi/6+offset+(u-.5)*.05
            t=.743+.019*v-.010*scallop(a)
            p=shell(a,t)+xyz(sin(a),.73,cos(a))*1.26
            put('Blossom | stitches',p,'ffcc74',reverse=True)


# A folded leaf with one ridge on each side. The two boundaries meet exactly.
_blade=prof([[0,72,3,.22,.1],[.15,57,12,26,9],[.38,57,24,49,16],
             [.57,65,33,50,19],[.75,64,25,36,17],[.92,55,14,12,7],[1,48,5,.28,.2]])


def blade(t,s,sign,offset=0.):
    y,z,r,h=_blade(t)
    thickness=sqrt(sat(1-s*s))
    return xyz(26+t*232,y+r*s,z+h*sign*thickness-r*.19*abs(s)+offset*sign)


def sprig():
    pipe('Sprig | bark',[[1,132,0,15],[3,93,2,18],[15,59,1,16],
                         [29,55,0,13],[57,70,2,7]],'864125',m=48,n=30)
    pipe('Sprig | sliver',[[0,95,18,.18],[5,78,18,2.7],[16,61,17,.31]],'d88242',m=16,n=8)
    u,v=uv(60,68,True)
    s=sin(2*pi*u)
    p=blade(v,s,np.sign(cos(2*pi*u)))
    c=mix('89a62d','a8c332',fade((.06-s)/.18))
    c=mul(c,1-.16*fade((abs(s)-.73)/.23)-.10*fade((.29-v)/.24))
    put('Sprig | leaf',p,c,wrap=True,normal='out')
    for sign in [1,-1]:
        def vein(t,s):
            put('Sprig | veins',blade(t,s,sign,1.14),'43621c',normal=[0,0,sign])
        u,v=uv(58,6)
        t=.036+.91*v
        vein(t, (u-.5)*(.47-.41*v)-.056*sin(pi*v))
        for x,d,length in [(.17,1,.25),(.41,-1,.27),(.58,1,.18)]:
            u,v=uv(31,7)
            t=x+v*length
            s=d*(.78*v**1.25-.046)+(u-.5)*(.24-.22*v)
            vein(t,s)


def locks():
    def curl(name,color,rows,thickness=2,mirror=False,angle=0):
        # Each tapered lock has its own centreline, width, depth and specular window.
        base={'HairBase':'22203b','HDeep':'302e49','HNight':'403c5e','HLav':'474362'}[color]
        u,v=uv(43,36,True)
        t=(.5-.5*cos(v*pi))
        b=2*pi*u
        h0,h1=rows[0][0],rows[-1][0]
        y=h0+t*(h1-h0)
        if angle:
            d,w,r=prof(rows)(y)
            x=w*sin(b)
            z=d+cos(b)*r
            # Sweep the valley between locks gently toward the nape.
            a=angle*pi/180+.061*sin(pi*t*1.21)-.072*t**3
            pos=xyz(x*cos(a)+z*sin(a),y,z*cos(a)-x*sin(a))
        else:
            x,z,w,r=prof(rows)(y)
            pos=xyz(x+w*sin(b),y,z+cos(b)*r)
        # The curls are drawn on a 1000-unit height study.
        pos*=1.52
        for sign in ([1,-1] if mirror else [1]):
            p=pos*np.array([sign,1,1])
            x,y,z=roll(p)
            # Tuck loose hair behind both ears without changing the frontal contour.
            tuck=fade((abs(x)-145)/58)*bell((y-499)/76)*fade((z+176)/119)
            p[...,2]-=57*tuck
            az=np.arctan2(x,z)
            h=264+lift(az)
            lit=.91+.135*sat(cos(b+.39))+.058*bell((t-.55)/.22)
            lit*=1-.19*fade((y-h-64)/-37)*fade((y-h+22)/58)
            lit*=1-.25*fade((t-.79)/.105)-.13*bell((abs(sin(b))-.91)/.12)
            c=mul(base,lit)
            c=mix(c,'211a35',.6*fade((.2-cos(b))/.5))
            if color!='HairBase':
                # Broken, curved ribbons of reflected sky across the fringe.
                mid=h+32+10*cos(6*az)+23*cos(b)
                q=fade((14-abs(y-mid))/5)*fade((cos(b-.07)-.62)/.22)
                q*=fade((.85-t)/.25)*(.39+.61*fade((cos(az)+.24)/.93))
                c=mix(c,'857da3',q*.59)
            put(name,p,c,wrap=True,normal='out',ink=thickness*1.46)

    # Each section gives height, center, width and depth. Radial rows use a single center radius.
    curl('Hair / navy underlayer','HairBase',[
        [113,0,-14,7,6],[148,0,-25,88,69],[218,0,-38,146,94],
        [279,0,-54,153,97],[339,0,-68,122,65],[372,0,-65,115,63],
        [390,0,-63,46,34],[394,0,-60,7,9]],2.35)
    for i,a in enumerate([180,157,134,111]):
        # upper to lower curls sweeping in toward the nape
        curl('Hair / radial curl '+str(i),['HNight','HDeep','HNight','HDeep'][i],[
            [167,90,9,9],[216,122,31,33],[280,135,41,41],
            [327,138,42,45],[359,136,39,43],[379-i*3,126,30,34],
            [395-i*4,108,19,22],[401-i*4,98,8,9],[402-i*4,90,.6,.5]],1.8,i>0,a)
    for i,a in enumerate([168,143,119,97]):
        y=340-i*4
        curl('Hair / choppy layers '+str(i),'HNight' if i%2 else 'HLav',[
            [197,111,16,12],[246,147,33,19],[286,161,41,22],
            [y-23,163,38,21],[y,157,23,18],[y+17,148,17,12],
            [y+25,141,8,6],[y+28,136,.7,.7]],1.55,True,a)
    curl('Hair / side kick','HNight',[
        [215,130,-43,8,7],[255,139,-46,27,39],[301,161,-43,35,54],
        [329,175,-32,30,38],[351,179,-20,20,26],[362,183,-4,10,14],
        [368,185,3,4,7],[370,186,7,.5,.6]],2.5,True)
    curl('Hair / long side curl','HDeep',[
        [223,111,-27,14,9],[286,135,-25,37,47],[325,143,-48,38,46],
        [361,144,-36,35,53],[383,135,-29,24,35],[394,125,-27,16,20],
        [399,116,-25,4,6],[400,113,-23,.5,.5]],2.4,True)
    curl('Hair / beneath ear','HNight',[
        [267,95,-44,15,10],[330,91,-40,27,40],[368,99,-19,32,40],
        [390,91,12,32,36],[403,76,24,24,23],[410,69,21,12,14],
        [411,65,20,.5,.6]],2.2,True)
    curl('Hair / upper sweeping side','HNight',[
        [139,73,12,2,8],[178,97,33,50,43],[220,121,48,51,49],
        [253,135,54,36,42],[277,129,59,27,37],[294,122,65,18,24],
        [305,112,67,7,10],[308,106,69,.6,.6]],2.55,True)
    curl('Hair / brow curl','HDeep',[
        [142,48,54,5,3],[178,65,79,38,34],[209,89,83,31,35],
        [246,106,77,24,35],[263,110,73,13,17],[270,119,67,.5,.64]],2.3,True)
    curl('Hair / opening lock','HNight',[
        [136,14,72,1,1],[161,30,83,32,31],[193,52,102,32,37],
        [218,80,102,28,32],[239,93,96,27,26],[250,108,88,19,15],
        [255,119,79,9,6],[256,126,75,.3,.5]],2.45)
    curl('Hair / left face frame','HNight',[
        [146,-23,65,3,3],[169,-39,95,31,32],[197,-64,101,32,31],
        [226,-94,98,25,25],[250,-101,97,19,17],[264,-103,90,12,10],
        [271,-95,88,.5,.5]],2.25)
    curl('Hair / midnight fringe','HDeep',[
        [140,22,91,5,2],[171,18,112,31,31],[206,7,119,31,30],
        [237,10,120,22,22],[257,17,119,13,11],[266,26,118,5,5],
        [269,30,117,.5,.5]],2.5)
    curl('Hair / central flick','HNight',[
        [141,-15,90,4,3],[172,-14,111,34,33],[202,-21,122,31,37],
        [227,-20,126,29,34],[253,-12,123,26,27],[267,-4,120,17,16],
        [274,1,116,9,10],[277,6,114,.5,.5]],2.45)



def create():
    locks()
    hat()
    sprig()
    for label in ("Blossom | panel seam", "Blossom | shadow hem", "Blossom | petal binding",
                  "Blossom | glaze", "Blossom | stitches", "Sprig | veins", "Sprig | sliver"):
        INK[label]=0
    INK.update({"Blossom | folded panels":4.25,"Blossom | upper florets":3.3,
                "Sprig | bark":4.35,"Sprig | leaf":4.02})
