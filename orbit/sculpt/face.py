"""The character's eyes and expression surfaces follow the cheek curvature."""
import numpy as np

from .mesh import loft, oval, sample, tube, unit, smooth


def head(s, body):
    cy, rx, ry, rz = body["head"]
    eye, gap, ew, eh = body["eyes"]
    ink, skin = s.colors["ink"], s.colors["skin"]
    sections = np.array([
        [-1., .008, .008], [-.84, .602, .641], [-.42, .944, .96], [-.08, 1., 1.],
        [.32, .97, .976], [.61, .79, .83], [.84, .51, .61], [.96, .24, .31], [1., .008, .01]
    ])
    theta = np.linspace(-np.pi/2+.001, np.pi/2-.001, 52)
    sections = np.vstack([[-1., .001, .001], [-.986, .196, .201],
                          [-.94, .406, .42], sections[1:-1], [.988, .139, .189], [1., .001, .001]])
    edge = np.arange(80)*2*np.pi/80
    shell = sample(sections, np.sin(theta))
    x = rx*shell[:, 0, None]*np.sin(edge)
    z = rz*shell[:, 1, None]*np.cos(edge)
    scalp = np.stack([x, np.broadcast_to(cy+ry*np.sin(theta)[:, None], x.shape), z], axis=-1)
    s.add("Face", scalp, "head", skin, outline=1.65)

    def surface(x, y):
        widths = sample(sections, (y-cy)/ry)
        radial = np.maximum(widths[..., 0]*rx, .01)
        return widths[..., 1]*rz*np.sqrt(unit(1-(x/radial)**2))

    def curved(name, p, color, *, outline=0, moves=None, shade=True):
        def bend(q):
            v = q.copy()
            v[..., 2] += surface(q[..., 0], q[..., 1])
            return v
        s.add(name, bend(p), "head", color, outline=outline, shade=shade,
              morph={label: bend(v) for label, v in (moves or {}).items()})

    if body["ears"]:
        for sign in (-1, 1):
            y = min(cy+.44*ry, eye+.15*ry)
            ear = oval([sign*rx*.91, y, 8., rx*.157, .185*ry, .12*rz])
            s.add("Ear rim", ear, "head", skin, outline=1.2)
            pinna = oval([sign*rx*.966, y, .108*rz+6, .077*rx, .113*ry, .049*rz])
            s.add("Inner ear", pinna, "head", skin*[.88, .71, .69], outline=0)
            d = [[sign*rx*k, y+h*ry, .144*rz+6, w*rx] for k, h, w in
                 [(.916, -.017, .002), (.974, -.069, .009), (1.016, -.036, .006), (1.023, .018, .002)]]
            s.add("Ear crease", tube(d), "head", skin*[.56, .42, .47], outline=0)

    if body["hair"]:
        # A full back mass, tapered locks and sideburns. The front edge
        # pulls above the brows instead of wrapping a sphere over the eyes.
        u = np.linspace(.0, 1., 46)[:, None]
        hairline = -.407 + 1.13*smooth((.79-np.cos(edge))/1.025)
        # One continuous shell follows the skull to the changing hairline,
        # then turns inward to finish just below the scalp.
        arc = -.5*np.pi+.001+(np.arcsin(hairline)+.5*np.pi-.001)*u
        h = np.sin(arc)
        width = sample(sections, h)
        volume = 1.-.13*smooth((u-.902)/.098)
        x = rx*1.066*volume*width[..., 0]*np.sin(edge)
        z = rz*1.092*volume*width[..., 1]*np.cos(edge)-.037*rz
        coat = np.stack([x, cy+ry*(1.052*h-.015), z], axis=-1)
        s.add("Hair / crown", coat, "head", "hair", outline=1.8)
        for index in range(-1, 2):
            zc = -.986+abs(index)*.045
            waves = [[cy+ry*h, rx*(index*.149+dx), rz*(zc+dz), rx*w, rz*thick]
                     for h, dx, dz, w, thick in [
                         (-.28, -.13, .09, .05, .04), (.15, -.071, -.037, .222, .15),
                         (.5, .013, .085, .19, .14), (.711, .039, .188, .154, .122),
                         (.884+.053*index, .009, .374, .006, .008)]]
            s.add("Hair / wisps", loft(waves, n=26), "head", "hair", outline=1.12)
        for sign in (-1, 1):
            for i in range(4):
                x = .30 + .179*i
                center = -rz*np.sqrt(max(.02, 1-x*x))
                waves = [
                    [cy+ry*h, sign*rx*(x+dx), center*(1-h*.31)*(.88+.12*float(unit(1+h*2))), rx*w, rz*k]
                    for h, w, k, dx in [
                        (-.49, .014, .03, -.095), (-.14, .20, .18, -.018),
                        (.31, .17, .18, .04), (.58, .12, .12, .017),
                        (.89-.055*i, .002, .002, -.10),
                    ]
                ]
                s.add("Hair / nape", loft(waves, n=24), "head", "hair", outline=1.)
            locks = [[cy+ry*h, sign*rx*w, rz*d, rx*a, rz*b]
                     for h, w, d, a, b in [
                         (-.67, .68, .31, .056, .14), (-.38, .883, .33, .16, .24),
                         (-.04, .947, .41, .085, .123), (.22, .861, .55, .005, .004)]]
            s.add("Hair / temples", loft(locks, n=28), "head", "hair", outline=1.2)
        for i, (start, end, length) in enumerate([
                (-.59, -.83, -.13), (-.4, -.68, -.28), (-.26, -.16, -.23),
                (-.136, .288, -.19), (.137, .634, -.29), (.38, .831, -.16)]):
            fringe = []
            for f, w, d in [(0., .04, .035), (.32, .241, .128), (.7, .182, .117), (.91, .081, .057), (1., .002, .002)]:
                x = rx*(start+(end-start)*f)
                y = cy+ry*(-.9+(length+.90)*f)
                fringe.append([y, x, float(surface(x, y))+rz*.022, rx*w, rz*d])
            s.add("Hair / forelock", loft(fringe, n=30), "head", "hair", outline=1.05)

    if not body["face"]:
        return
    # Each eye has a sculpted almond, iris, lid, lashes, glints and brow.
    ew, eh = min(ew, .84*gap), min(eh, .255*ry)
    for sign in (-1, 1):
        blink = "blinkLeft" if sign == 1 else "blinkRight"
        cx = sign*gap

        def eye_surface(tag, shape, paint, lid=False, shade=False):
            p = shape.copy()
            p[..., 0] += cx
            p[..., 1] += eye
            x = (p[..., 0]-cx)/ew
            arc = eye + eh*(.01-.16*x*x)
            closed = p.copy()
            if lid:
                closed[..., 1] = arc + .47*(p[..., 1]-eye+eh*.72-.52*eh*x*x)
                closed[..., 2] = p[..., 2]
            else:
                closed[..., 1] = arc + .004*(p[..., 1]-eye)
                closed[..., 2] = -.9
            curved(tag, p, paint, shade=shade, moves={blink: closed})

        def iris(name, dims, shade, use_shade=False):
            eye_surface(name, oval(dims, n=24), shade, shade=use_shade)

        base = oval([0, 0, 1., ew, .88*eh, .85], n=38)
        base[..., 1] *= 1-.22*(base[..., 0]/ew)**2
        eye_surface("Eyes / sclera", base, [255., 246., 225.])
        iris("Eyes / limbal ring", [-sign*ew*.049, 0., 2.1, .63*ew, .848*eh, .8], ink)
        iris("Eyes / iris", [-sign*ew*.049, .06*eh, 3.1, .555*ew, .747*eh, .64], "iris", True)
        iris("Eyes / iris light", [-sign*ew*.045, .407*eh, 4., .354*ew, .271*eh, .49],
             s.colors["iris"]*.64 + [90., 63., 31.])
        iris("Eyes / pupil", [-sign*ew*.067, -.119*eh, 4.8, .326*ew, .515*eh, .6], ink*.49)
        iris("Eyes / glint", [-.213*ew, -.307*eh, 5.58, .151*ew, .177*eh, .37], [255., 255., 253.])
        iris("Eyes / glimmer", [.131*ew, .202*eh, 5.45, .063*ew, .068*eh, .48], [255., 247., 216.])
        upper = [[sign*ew*x, eh*y, 5.85, max(.09, eh*r)]
                 for x, y, r in [(-1.01, -.10, .018), (-.71, -.561, .063),
                                  (-.24, -.778, .102), (.37, -.755, .114),
                                  (.82, -.51, .117), (1.04, -.283, .071), (1.272, -.38, .006)]]
        eye_surface("Eyes / lash", tube(upper, ratio=.54), ink, lid=True)
        lower = [[sign*ew*x, eh*y, 2.51, max(.07, eh*r)]
                 for x, y, r in [(.26, .79, .005), (.693, .545, .034), (.936, .284, .017)]]
        eye_surface("Eyes / lower lid", tube(lower), ink)
        brow = [[sign*(gap+ew*x), eye+eh*y, 1.7, max(.14, eh*r)]
                for x, y, r in [(-.87, -1.332, .031), (-.41, -1.514, .095),
                                 (.18, -1.56, .072), (.96, -1.291, .011)]]
        eyebrow = tube(brow, ratio=.73)
        curved("Brows", eyebrow, "hair", moves={"happy": eyebrow-[0, eh*.116, 0.]})
        for i in range(3):
            x = cx+sign*ew*(.21+.316*i)
            y = eye + 1.135*eh
            cheek = tube([[x-1.66, y+2.55, .96, .52], [x, y, .99, 1.],
                          [x+1.74, y-2.65, .96, .56]])
            curved("Blush", cheek, skin*[1.12, .71, .70], shade=False)

    # Nose and smile are real volumes laid along the face surface.
    nose_y = min(cy+.48*ry, eye+.176*ry)
    curved("Nose", oval([0., nose_y, 1., .041*rx, .032*ry, .047*rz]), skin*[1., .93, .89])
    mouth_y = min(cy+.65*ry, eye+.36*ry)
    for name, dimensions, paint in [
        ("Lip", [0, 0, 1.25, .178, .082, 1.], [82, 36, 37]),
        ("Tongue", [0, .021, 2.53, .134, .048, .9], [237, 121, 111]),
    ]:
        d = np.array(dimensions) * [1, ry, 1, rx, ry, 1]
        p = oval(d, n=30)
        p[..., 1] += (mouth_y - .038*ry*(p[..., 0]/(.18*rx))**2)
        happy = (p-[0., mouth_y, 0.])*[1.157, 1.1, 1.] + [0., mouth_y, 0.]
        opened = (p-[0., mouth_y, 0.])*[.77, 1.56, 1.] + [0., mouth_y+ry*.029, 0.]
        curved(name, p, paint, shade=False, moves={"happy": happy, "aa": opened})
