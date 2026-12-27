"""Proportional skeleton and garment construction in the recipe's rest coordinates."""
import numpy as np

from .mesh import loft, norm, smooth, tube
from .face import head


def fingers(s, label, sign, wrist, arm_radius, direction):
    r = arm_radius
    hand = label+"Hand"
    v = norm(direction)
    x = norm(np.cross(v, [0., 0., 1.]))*sign
    z = norm(np.cross(x, v))*sign

    def point(a, b, c):
        return wrist+r*(a*x+b*v+c*z)

    # Wrist, thenar muscle and knuckle arch in local hand space.
    rows = [[height, dx, depth, width, thick] for height, width, thick, dx, depth in [
        (-.26, .29, .23, 0, 0), (-.06, .413, .346, 0, 0), (.31, .565, .338, -.071, .019),
        (.56, .591, .297,-.025,0), (.777,.557,.254,0.,-.012), (.927, .50, .161, .009, -.032), (1.06, .207, .081, 0., -.06)]]
    p = loft(rows, n=28)
    palm = wrist + ((p[..., 0, None]*x + p[..., 1, None]*v + p[..., 2, None]*z)*r)
    # The reflected local frame has the opposite winding.
    if sign < 0:
        palm = palm[:, ::-1]
    influence = smooth((palm-wrist) @ v/(r*.49) + .36)
    s.add("Palm", palm, {label+"LowerArm": 1-influence, hand: influence}, "glove", outline=.94)
    for i, (finger, length, dx) in enumerate([
            ("Index", .87, -.388), ("Middle", 1.02, -.119),
            ("Ring", .905, .149), ("Little", .716, .399), ("Thumb", .912, -.42)]):
        thumb = finger == "Thumb"

        def pos(t):
            if thumb:
                return point(dx-.49*t-.073*np.sin(t*np.pi), .329+.842*t, .071+.174*t+.063*np.sin(t*np.pi))
            return point(dx*(1+.395*t)+.034*t*t, .745+length*t, .016-.19*t*t+.061*np.sin(t*np.pi))

        fractions = [0., .42, .727, 1.]
        names = ("Metacarpal", "Proximal", "Distal") if thumb else ("Proximal", "Intermediate", "Distal")
        joints = [label+finger+k for k in names]
        parent = hand
        for joint, t in zip(joints, fractions):
            s.joint(joint, parent, pos(t))
            parent = joint
        width = r*(.174 if thumb else (.123 if i == 3 else .146))
        points = [[*pos(t), a*width] for t, a in [
            (-.065, .75), (.02, 1.06), (.32, .956), (.42,.965), (.62,.843), (.732, .886),
            (.919, .753), (.97, .535), (1., .085)]]
        part = tube(points, n=14)
        a = ((part-pos(0)) @ norm(pos(1)-pos(0))) / np.linalg.norm(pos(1)-pos(0))
        w1 = smooth((a+.085)/.26)
        w2 = smooth((a-.30)/.225)
        w3 = smooth((a-.595)/.23)
        weights = {hand: 1-w1, joints[0]: w1*(1-w2), joints[1]: w1*w2*(1-w3), joints[2]: w1*w2*w3}
        s.add(finger, part, weights, "glove", outline=.71)


def arm(s, body, label, sign):
    sx, sy, ex, ey, wx, wy, radius = body["arm"]
    reach = body["sleeve"]
    shoulder, elbow, wrist = np.array([
        [sx*sign, sy, 0.], [ex*sign, ey, 0.], [wx*sign, wy, 16.]])
    upper, lower, hand = (label+k for k in ("UpperArm", "LowerArm", "Hand"))
    s.joint(label+"Shoulder", "chest", [sx*.22*sign, sy-15, 0])
    s.joint(upper, label+"Shoulder", shoulder)
    s.joint(lower, upper, elbow)
    s.joint(hand, lower, wrist)

    def at(t):
        if t < .5:
            return shoulder + 2*t*(elbow-shoulder)
        return elbow + (2*t-1)*(wrist-elbow)

    def add(tag, path, paint, ink=1.35, ratio=1.):
        p = tube([[*at(t), radius*w] for t, w in path], ratio, n=24)
        # Radial distance to the elbow plane blends a short interval.
        h = smooth((p-elbow) @ norm(wrist-shoulder)/(radius*1.56)+.5)
        s.add(tag, p, {upper: 1-h, lower: h}, paint, outline=ink)

    add("Arm", [(-.048, .32), (.05, .7), (.36, .68), (.52, .67), (.64, .661),
                (.875, .538), (.98, .404), (1.095, .269)], "skin", 1.05)
    if reach > .03:
        add("Sleeve", [(-.111, .34), (-.052, .856), (0., 1.02), (reach*.32, 1.064),
                       (reach*.61, .92), (reach*.831, 1.01), (reach*.963, .892), (reach, .867)],
            "sleeve", 1.47)
        cuff = min(18/(np.linalg.norm(wrist-shoulder)+.001), reach*.72)
        add("Sleeve facing", [(reach-cuff, .964), (reach-cuff*.82, 1.017),
                              (reach-cuff*.11, 1.025), (reach+cuff*.09, .962)],
            "trim", .89)
    fingers(s, label, sign, wrist, radius, wrist-elbow)


def leg(s, body, label, sign):
    x, knee, ankle, radius = body["leg"]
    x *= sign
    hip = body["torso"][1]
    boot = body["boots"]
    upper, lower, foot = (label+k for k in ("UpperLeg", "LowerLeg", "Foot"))
    s.joint(upper, "hips", [x, hip, 0.])
    s.joint(lower, upper, [x, knee, 3.])
    s.joint(foot, lower, [x, ankle, -6.])
    s.joint(label+"Toes", foot, [x, ankle+(1000-ankle)*.67, 1.31*radius])
    fit = ankle - boot*(ankle-knee)
    rows = [[y, x, z, radius*w, radius*w*1.115] for y, w, z in [
        (hip-radius*.43, .38, -4.), (hip+radius*.068, .795, -3.),
        (hip+.244*(knee-hip), 1.087, -1.5),
        (hip+.46*(knee-hip), 1.08, -.5), (knee, .93, 3.),
        (knee+.32*(ankle-knee), 1.017, 0), (knee+.68*(ankle-knee), .91, -2.),
        (ankle-.063*(ankle-knee), .794, -6.), (ankle+.08*(1000-ankle), .76, -6.)]]
    # Avoid crossing sampled rows on very squat characters.
    rows.sort(key=lambda row: row[0])
    for i in range(1, len(rows)):
        rows[i][0] = max(rows[i][0], rows[i-1][0]+.025)
    p = loft(rows, power=.86, n=32)
    weight = smooth((p[..., 1]-knee)/radius+.5)
    s.add("Trousers", p, {upper: 1-weight, lower: weight}, "pants", outline=1.26)

    if boot > .048:
        shank = [[fit + (ankle-fit)*t, x, -6., radius*k, radius*(k+.107)] for t, k in [
            (0, 1.093), (.14, 1.08), (.66, .932), (.938, .83), (1.12, .904)]]
        s.add("Boot shaft", loft(shank, power=.86, n=32), lower, "shoe")
        facing = [[fit + (ankle-fit)*t, x, -5., radius*k, radius*(k+.15)]
                  for t, k in [(-.084, 1.119), (.031, 1.17), (.254, 1.131)]]
        s.add("Boot cuff", loft(facing, power=.88, n=32), lower, "trim", outline=.99)

    def shoe(rows):
        return [[ankle+(1000-ankle)*t, x, radius*z, radius*rx, radius*rz] for t, z, rx, rz in rows]

    shell = loft(shoe([(-.047, -.08, .89, 1.04), (.056, -.09, .941, 1.12),
                        (.27, .117, .954, 1.257), (.39, .327, 1.061, 1.39),
                        (.59, .435, 1.116, 1.524), (.816, .437, 1.102, 1.499)]), power=.76)
    s.add("Boot / vamp", shell, foot, "shoe", outline=1.35)
    welt = loft(shoe([(.727, .435, 1.12, 1.519), (.771, .433, 1.156, 1.544),
                       (.844, .433, 1.13, 1.53)]), power=.73)
    s.add("Boot / piping", welt, foot, "trim", outline=.573)
    sole = loft(shoe([(.804, .433, 1.151, 1.546), (.904, .428, 1.172, 1.54),
                       (1., .417, 1.119, 1.501)]), power=.73)
    s.add("Boot / sole", sole, foot, "sole", outline=.971)
    lace = [[x+radius*dx, ankle+(1000-ankle)*h, radius*z, radius*.059] for dx, h, z in [
        (-.836, .297, 1.01), (-.677, .27, 1.213), (0, .214, 1.34),
        (.677, .27, 1.213), (.836, .297, 1.01)]]
    s.add("Boot / instep", tube(lace), foot, "trim", outline=.63)


def character(s, body):
    neck, hip, sw, waist, depth = body["torso"]
    cy, rx, ry, rz = body["head"]
    length = hip - neck
    s.joint("root", None, [0., 1000., 0.])
    s.joint("hips", "root", [0., hip, 0.])
    s.joint("spine", "hips", [0., neck+.65*length, 0.])
    s.joint("chest", "spine", [0., neck+.31*length, 0.])
    s.joint("neck", "chest", [0., neck, 0.])
    s.joint("head", "neck", [0., cy+.692*ry, 0.])

    # Jaw and collar deliberately overlap for an unbroken rotating neck.
    neck_rows = [[cy+.32*ry + f*(neck+.18*length-cy-.32*ry), 0, 0, sw*r, sw*r]
                 for f, r in [(0., .26), (.45, .245), (.88, .26), (1., .36)]]
    s.add("Neck", loft(neck_rows, n=26), "neck", "skin", outline=1.1)
    pants = loft([[hip-.25*length, 0, -3, waist*.76, depth*.76],
                  [hip-.064*length, 0, -4, waist, depth*.94],
                  [hip+.072*length, 0, -4, waist*.95, depth*.8],
                  [hip+.156*length, 0, -4, waist*.61, depth*.48]])
    s.add("Trousers / yoke", pants, "hips", "pants", outline=1.21)
    shirt = [[neck+length*t, 0., 0., w, k*depth] for t, w, k in [
        (0., sw*.42, .60), (.07, sw*.88, .91), (.16, sw, 1.), (.5, sw*.94, 1.),
        (.8, waist, .94), (.957, waist*1.05, 1.015), (1., waist*1.04, 1.)]]
    garment = loft(shirt, power=.84, n=44)
    u = (garment[..., 1]-neck)/length
    h = smooth((u-.48)/.39)
    spine = smooth((u-.255)/.339)
    s.add("Coat", garment, {"chest": 1-spine, "spine": spine*(1-h), "hips": spine*h},
          "top", outline=1.51)
    collar = loft([[neck-5, 0., 0., sw*.363, depth*.57], [neck+1.1, 0., 0., sw*.469, depth*.716],
                   [neck+.058*length+2.2, 0., 0., sw*.876, depth*.929]], n=36)
    s.add("Collar", collar, "chest", "trim", outline=.95)
    for label, sign in [("left", 1), ("right", -1)]:
        leg(s, body, label, sign)
        arm(s, body, label, sign)
    head(s, body)
