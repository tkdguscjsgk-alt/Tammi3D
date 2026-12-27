"""An arm-length-aware greeting clip with hand and face animation."""
import numpy as np
from scipy.spatial.transform import Rotation as R

from .mesh import norm, smooth


def turn(axis, values):
    values = np.asarray(values)
    return R.from_euler(axis, values[..., None] if values.ndim else values, degrees=True)


def aim(a, b):
    a, b = norm(a), norm(b)
    return R.from_quat(norm(np.r_[np.cross(a, b), 1 + np.dot(a, b)]))


def motion(scene):
    t = np.arange(133)/30

    def envelope(a, b, c, d):
        return smooth((t-a)/(b-a))*smooth((d-t)/(d-c))

    def joint(key):
        return scene.joints["right"+key][1] * [1., -1., 1.]

    w = envelope(.18, 1.16, 2.85, 4.1)
    f = envelope(.32, 1.25, 2.95, 4.19)
    sway = envelope(.19, 1.11, 2.65, 4.25)
    wave = np.sin(2*np.pi*(t-1.2)*1.38)*envelope(.92, 1.48, 2.54, 3.12)
    nod = envelope(.05, .47, .5, .98)-.64*envelope(.57, 1.1, 1.15, 1.8)
    upper = aim(joint("LowerArm")-joint("UpperArm"), np.array([-.91, -.378, .282]))
    lower = aim(joint("Hand")-joint("LowerArm"), upper.inv().apply([-.17, .84, .55]))
    fy = norm(.5*(joint("RingProximal")+joint("MiddleProximal"))-joint("Hand"))
    fx = norm(joint("IndexProximal")-joint("LittleProximal"))
    fz = norm(np.cross(fx, fy))
    fx = np.cross(fy, fz)
    wanted = R.from_matrix(np.stack((fx, fy, fz)))
    hand = (upper*lower).inv() * wanted

    def animate(r, scale):
        return R.from_rotvec(np.outer(scale, r.as_rotvec()))

    poses = {
        "spine": turn("z", -1.2*sway)*turn("x", 1.14*nod),
        "chest": turn("y", -4*sway+1.25*wave)*turn("x", 1.55*nod+1.05*sway),
        "neck": turn("y", 4.6*sway-1.5*wave)*turn("z", -1.5*sway),
        "head": turn("z", -3.8*sway+.55*wave)*turn("x", 4.3*nod-sway)*turn("y", -4.1*nod+2.4*np.sin(t*np.pi*2/4.4)),
        "leftUpperArm": turn("z", 3.1*sway)*turn("x", 2.*nod),
        "leftLowerArm": turn("x", -7*sway-2*wave),
        "leftHand": turn("z", -4*sway+1.25*wave),
        "rightShoulder": turn("z", -3.3*w),
        "rightUpperArm": turn("z", 3.3*w-1.66*wave)*animate(upper, w),
        "rightLowerArm": turn("z", -3.1*wave)*animate(lower, f),
        "rightHand": turn("z", 13*wave+3*f-2*nod)*animate(hand, envelope(.61, 1.3, 2.98, 3.8)),
    }
    for finger, ang in zip(["Thumb", "Index", "Middle", "Ring", "Little"], [-8, -5, -1, 5, 8]):
        suffix = "Metacarpal" if finger == "Thumb" else "Proximal"
        poses["right"+finger+suffix] = turn("x", ang*w)*turn("z", (-5+.27*ang)*f)
    blink = envelope(.22, .32, .35, .5)+envelope(2.68, 2.78, 2.82, 2.98)+envelope(3.92, 4, 4.04, 4.16)
    keys = {"blinkLeft": blink, "blinkRight": blink+envelope(1.27, 1.42, 1.75, 1.94),
            "happy": .69*envelope(.48, 1.15, 2.7, 3.91),
            "aa": .46*envelope(.98, 1.23, 1.36, 1.63)+.26*envelope(1.66, 1.78, 1.89, 2.15)}
    return t, {k: v.as_quat() for k, v in poses.items()}, keys
