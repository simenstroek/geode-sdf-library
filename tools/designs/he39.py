"""HE39 First Nations: carved portal, thunderbird gable finial, whale screen, carved partition, painted gable wall, red carved gate.
Usage: python tools/designs/he39.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)
       python tools/designs/he39.py flat         (draws the flat designs in 2D to _scratch/he39/flat.png, no Geode)
Uses the formline kit of he37 (`Des`) and the pole kit of he38 (`Post`). New here: `curl` and `loop`, swelling scroll strokes."""
import json, math, sys, pathlib
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
import he38
from he38 import (Des, Post, S, box, cyl, ball, grp, lin, L, spl, R, bx, sin, cos, count, Mt, CD, W, WL, WD, GR, BLK, RED, TEAL, CRM, FN, NAMES,
                  COL, CEDAR, PAINTED, put, tg, LL, eagle_head, flat_layers)
TYPES = {"portal_formline": "doors", "finial_thunderbird": "roofs", "screen_whale": "interior", "partition_carved": "interior", "gable_painted_face": "walls", "arch_red_carved": "gates"}


def curl(x, y, r, a0, turn, w0, w1, r1=.25, n=9):
    """Scroll stroke round (x, y): from radius r at angle a0, `turn` degrees on, shrinking to r1*r; width w0 to w1, swelling between."""
    out = []
    for i in range(n):
        t = i/(n-1); q = r*(1-t*(1-r1)); a = a0+turn*t
        out.append((x+q*cos(a), y+q*sin(a), w0+(w1-w0)*t+.18*w0*math.sin(math.pi*t)))
    return out
def loop(x, y, w, h, r, ang=0, n=14, top=1.25):
    """Closed ovoid line, heavier above, flat below."""
    out = []
    for i in range(n+1):
        a = -90+360*i/n; c, s_ = cos(a), sin(a); u = w/2*math.copysign(abs(c)**.72, c); v = h/2*math.copysign(abs(s_)**(.85 if s_ > 0 else .55), s_)
        out.append((x+u*cos(ang)-v*sin(ang), y+u*sin(ang)+v*cos(ang), r*(1+(top-1)*(s_+1)/2)))
    return out


# ---------------------------------------------------------------- flat designs
def d_gable():
    """Right half of the great face, metres, y from the foot of the wall."""
    d = Des()
    d.eye(1.20, 2.62, 1.46, .98, -10, look=-.02, line=.150)
    # outer contour: springs from the eye and runs down into the outer feather
    d.st("black", [(1.40, 2.985, .05), (1.68, 2.885, .10), (1.93, 2.68, .125), (2.08, 2.34, .135), (2.13, 1.95, .115), (2.12, 1.55, .075), (2.06, 1.27, .045)])
    d.st("red", [(1.93, 2.34, .012), (1.92, 2.14, .052), (1.90, 1.92, .062), (1.89, 1.70, .030)])
    # the band under both eyes: black over red over black, one unbroken arch
    d.st("black", [(0, 2.17, .055), (.35, 2.15, .050), (.75, 2.05, .046), (1.20, 1.93, .042), (1.60, 1.81, .036), (1.86, 1.62, .020)])
    d.st("red", [(0, 1.985, .100), (.35, 1.965, .100), (.75, 1.875, .098), (1.20, 1.735, .090), (1.55, 1.590, .070), (1.80, 1.42, .020)])
    d.st("black", [(0, 1.79, .070), (.35, 1.77, .076), (.75, 1.68, .080), (1.20, 1.545, .082), (1.55, 1.41, .076), (1.86, 1.285, .060), (2.06, 1.25, .045)])
    for x, y, a in ((.16, 1.985, -1), (.47, 1.940, -12), (.78, 1.868, -15), (1.09, 1.772, -18)): d.ov("red", x, y, .215, .125, a, cut=True); d.ov("blue", x, y, .165, .078, a)
    # two tall feathers over the brow
    d.u(.37, 2.26, 1.52, .62, 84, t=.150, fill=None)
    d.st("black", [(.10, 2.24, .045), (.36, 2.26, .055), (.64, 2.20, .045)])
    d.ov("black", .345, 2.54, .31, .33, -6); d.ov("black", .345, 2.53, .235, .245, -6, cut=True); d.ov("blue", .345, 2.53, .205, .212, -6); d.ov("blue", .345, 2.525, .145, .125, -6, cut=True); d.ov("black", .345, 2.525, .112, .092, -6, late=True)
    for v, r in ((2.90, .042), (3.12, .046)): d.st("red", [(.205, v-.09, .012), (.27, v+.005, r), (.39, v+.045, r*1.1), (.51, v+.025, r), (.585, v-.065, .012)])
    d.st("blue", [(.265, 3.24, .012), (.32, 3.325, .036), (.41, 3.355, .042), (.49, 3.335, .036), (.55, 3.255, .012)])
    d.st("red", [(.38, 3.47, .034), (.43, 3.50, .046), (.47, 3.485, .034)])
    # feathers hanging from the band: short and broad, long, outer
    d.u(.40, 1.74, .76, .66, -90, t=.145, fill=None); d.ov("red", .40, 1.445, .450, .36, 180); d.ov("red", .40, 1.460, .315, .215, 180, cut=True); d.ov("blue", .40, 1.460, .265, .165, 180)
    d.u(1.08, 1.56, 1.24, .46, -87, t=.165, fill=None)
    d.st("red", [(1.065, 1.36, .105), (1.09, 1.16, .125), (1.105, .98, .115)]); d.st("red", [(1.065, 1.38, .070), (1.09, 1.17, .082), (1.10, 1.05, .070)], cut=True); d.st("blue", [(1.07, 1.35, .044), (1.09, 1.18, .058), (1.10, 1.07, .046)])
    d.st("blue", [(1.02, .775, .010), (1.06, .74, .030), (1.12, .725, .036), (1.175, .74, .030), (1.205, .775, .010)]); d.st("red", [(1.11, .60, .050), (1.115, .56, .044)])
    d.u(1.78, 1.32, 1.02, .52, -90, t=.155, fill=None)
    d.st("blue", [(1.76, 1.09, .125), (1.78, .92, .130)]); d.st("blue", [(1.745, 1.20, .085), (1.76, 1.06, .055), (1.78, .93, .006)], cut=True)
    d.st("red", [(1.60, .755, .010), (1.67, .705, .036), (1.78, .680, .044), (1.89, .705, .036), (1.955, .755, .010)]); d.st("blue", [(1.78, .545, .050), (1.78, .515, .040)])
    return d

def d_screen():
    """Whale over salmon, both swimming left; field 1.56 x 1.42, middle at 0."""
    d = Des(); K = "black"
    # whale: one swelling body, tall fin, flukes, breast fin
    d.st(K, [(-.625, .235, .060), (-.54, .265, .150), (-.38, .300, .190), (-.14, .315, .200), (.10, .290, .180), (.32, .215, .130), (.49, .095, .080), (.585, -.01, .052)], m=2)
    d.st(K, [(-.10, .44, .110), (-.03, .545, .076), (.055, .630, .044), (.135, .682, .014)], m=2)
    d.st(K, [(.585, -.01, .052), (.640, .085, .062), (.690, .20, .044), (.730, .310, .012)], m=2); d.st(K, [(.585, -.01, .052), (.630, -.075, .056), (.700, -.125, .040), (.765, -.155, .012)], m=2)
    d.st(K, [(-.24, .17, .075), (-.17, .03, .082), (-.06, -.075, .062), (.05, -.135, .016)], m=2)
    d.st(K, [(.22, .15, .040), (.29, .05, .040), (.37, .0, .012)], m=2)
    # head
    d.st(K, [(-.625, .115, .026), (-.53, .108, .046), (-.40, .125, .070), (-.28, .160, .080)], m=2)
    d.st(K, [(-.72, .190, .020), (-.62, .176, .027), (-.50, .176, .025), (-.39, .196, .009)], cut=True, m=2)
    for x in (-.655, -.600, -.545, -.490): d.st("cream", [(x, .196, .013), (x+.002, .172, .010)])
    d.ov(K, -.465, .325, .250, .170, 6, cut=True); d.ov("blue", -.465, .325, .220, .142, 6); d.st("blue", [(-.55, .325, .006), (-.51, .340, .028), (-.465, .343, .041), (-.42, .345, .028), (-.385, .338, .006)], cut=True); d.ov(K, -.468, .342, .084, .068, 6, late=True)
    d.st(K, [(-.335, .43, .012), (-.300, .345, .020), (-.300, .235, .020), (-.330, .165, .010)], cut=True)      # gill line
    # red saddles with a bare edge, split by a small eye and a wedge
    d.st(K, [(-.175, .310, .125), (-.055, .315, .125)], cut=True); d.st("red", [(-.175, .310, .107), (-.055, .315, .107)]); d.ov("red", -.115, .310, .185, .130, 0, cut=True); d.ov(K, -.115, .310, .145, .092, 0, late=True)
    d.st(K, [(.130, .280, .100), (.235, .245, .086)], cut=True); d.st("red", [(.130, .280, .083), (.235, .245, .070)]); d.st("red", [(.33, .20, .050), (.235, .245, .030), (.130, .280, .006)], cut=True)
    d.st(K, [(.375, .165, .056), (.470, .085, .036), (.525, .025, .012)], cut=True); d.st("blue", [(.380, .162, .040), (.468, .086, .022), (.510, .044, .006)])
    d.st(K, [(-.095, .515, .046), (-.02, .585, .040), (.055, .638, .014)], cut=True); d.st("red", [(-.090, .520, .031), (-.02, .585, .026), (.040, .628, .007)])
    d.st(K, [(-.205, .080, .046), (-.135, -.015, .050), (-.045, -.085, .026)], cut=True); d.st("blue", [(-.202, .076, .031), (-.135, -.015, .035), (-.056, -.077, .012)])
    d.st(K, [(.625, .06, .026), (.668, .15, .028), (.695, .215, .010)], cut=True); d.st("red", [(.627, .064, .015), (.668, .15, .017), (.688, .20, .006)])
    d.st(K, [(.640, -.085, .026), (.695, -.120, .018)], cut=True); d.st("red", [(.642, -.086, .015), (.690, -.117, .008)])
    # salmon
    d.st(K, [(-.700, -.485, .030), (-.60, -.470, .080), (-.42, -.445, .125), (-.15, -.430, .142), (.12, -.430, .118), (.34, -.430, .070), (.47, -.430, .045)], m=2)
    for s in (1, -1): d.st(K, [(.47, -.43, .042), (.56, -.43+s*.060, .050), (.645, -.43+s*.130, .038), (.710, -.43+s*.200, .010)], m=2)
    d.st(K, [(-.10, -.31, .060), (-.02, -.262, .040), (.055, -.240, .010)], m=2); d.st(K, [(-.24, -.55, .045), (-.17, -.605, .038), (-.08, -.640, .010)], m=2); d.st(K, [(.13, -.53, .035), (.20, -.575, .028), (.275, -.590, .008)], m=2)
    d.st(K, [(-.735, -.505, .010), (-.66, -.505, .015), (-.57, -.512, .014), (-.505, -.530, .007)], cut=True, m=2)
    d.ov(K, -.535, -.430, .140, .115, 4, cut=True); d.ov(K, -.535, -.430, .098, .076, 4, late=True)
    d.st(K, [(-.40, -.345, .010), (-.375, -.42, .022), (-.385, -.50, .018), (-.42, -.545, .008)], cut=True, m=2); d.st("red", [(-.396, -.365, .005), (-.375, -.42, .011), (-.384, -.495, .008)], m=2)
    d.st(K, [(-.255, -.425, .095), (-.08, -.425, .098), (.09, -.428, .076), (.25, -.430, .036)], cut=True); d.st("red", [(-.255, -.425, .078), (-.08, -.425, .081), (.09, -.428, .060), (.225, -.430, .022)])
    d.st("red", [(-.29, -.425, .045), (-.17, -.425, .030), (-.06, -.425, .006)], cut=True)
    for x, h in ((.0, .052), (.10, .036)): d.st("red", [(x+.025, -.425+h, .006), (x-.012, -.425, .013), (x+.025, -.425-h, .006)], cut=True)
    for s in (1, -1): d.st(K, [(.545, -.43+s*.055, .022), (.62, -.43+s*.115, .020), (.665, -.43+s*.155, .007)], cut=True)
    for s in (1, -1): d.st("blue", [(.550, -.43+s*.058, .011), (.62, -.43+s*.115, .010)])
    return d

def slit(d, x, y, w, h, ang=0):
    """A pointed lens cut last of all, into the heart of an unpainted ovoid."""
    d.e = getattr(d, "e", [])+[("st", [(x+u*w*cos(ang), y+u*w*sin(ang)-abs(u)*h*.15, max(.004, r*h)) for u, r in ((-.5, .05), (-.25, .33), (0, .5), (.25, .33), (.5, .05))])]
def d_portal_beam():
    """Right half of the lintel, field 2.16 x .46; 'black' is wood left standing."""
    d = Des(); k = "black"; slit(d, .385, .010, .245, .085, 7)
    d.ov(k, .385, .005, .500, .370, 7); d.ov(k, .385, -.006, .405, .262, 7, cut=True); d.ov(k, .385, -.002, .325, .186, 7, late=True)
    d.st(k, [(0, .185, .030), (.055, .150, .034), (.095, .06, .032), (.090, -.04, .028), (.055, -.105, .026), (0, -.12, .030)])            # nose ridge and wings
    d.st(k, [(0, -.195, .020), (.12, -.190, .024), (.26, -.205, .014), (.42, -.205, .012), (.60, -.200, .020), (.70, -.165, .018)])
    d.st(k, [(.13, .195, .010), (.30, .208, .014), (.48, .208, .014), (.62, .195, .022), (.70, .135, .026), (.715, .04, .020), (.70, -.04, .008)])
    # the end head looks outwards: eye, brow line running over into a hooked beak
    d.ov(k, .865, .085, .205, .150, -4); d.ov(k, .865, .080, .125, .080, -4, cut=True); d.ov(k, .865, .080, .072, .042, -4, late=True)
    d.st(k, [(.735, .190, .008), (.83, .200, .018), (.95, .190, .026), (1.028, .125, .030), (1.040, .02, .030), (1.010, -.075, .026), (.945, -.110, .018), (.905, -.070, .010)])
    d.st(k, [(.735, -.105, .010), (.80, -.03, .020), (.90, -.012, .018), (.965, -.020, .008)]); d.st(k, [(.765, -.195, .010), (.82, -.125, .024), (.87, -.165, .024), (.94, -.195, .018), (1.045, -.190, .010)])
    return d
def d_portal_post():
    """One post, field .38 x 1.42, middle at 0; the outer side is +x."""
    d = Des(); k = "black"; slit(d, 0, .170, .125, .040); slit(d, 0, -.150, .090, .032)
    d.st(k, [(-.165, .42, .008), (-.155, .54, .020), (-.095, .650, .026), (.01, .680, .028), (.120, .640, .028), (.160, .540, .026), (.135, .445, .022), (.070, .420, .012)], m=2)
    d.ov(k, .0, .555, .205, .140, 0); d.ov(k, .0, .551, .130, .078, 0, cut=True); d.ov(k, .0, .551, .075, .040, 0, late=True)
    d.st(k, [(-.085, .435, .010), (-.02, .455, .020), (.04, .410, .020), (.02, .345, .018), (-.07, .335, .022), (-.150, .365, .012)], m=2)
    d.ov(k, .0, .175, .345, .240, 0); d.ov(k, .0, .167, .255, .150, 0, cut=True); d.ov(k, .0, .165, .185, .092, 0, late=True)
    d.st(k, [(-.165, .275, .008), (-.172, .20, .010), (-.165, .06, .020), (-.120, .005, .024), (0, -.005, .026), (.120, .005, .024), (.165, .06, .020), (.172, .2, .008)], m=2)
    d.ov(k, .0, -.155, .300, .215, 180); d.ov(k, .0, -.150, .215, .130, 180, cut=True); d.ov(k, .0, -.150, .145, .072, 180, late=True)
    d.st(k, [(-.172, -.06, .010), (-.172, -.20, .018), (-.150, -.33, .024), (-.085, -.410, .028), (0, -.430, .030), (.085, -.410, .028), (.150, -.33, .024), (.172, -.20, .018), (.172, -.06, .010)], m=2)
    d.st(k, [(-.075, -.295, .010), (0, -.325, .024), (.075, -.295, .010)])
    for s in (1, -1): d.st(k, [(s*.170, -.445, .010), (s*.135, -.51, .026), (s*.085, -.575, .024), (s*.135, -.64, .028), (s*.165, -.690, .014)])
    d.st(k, [(0, -.50, .012), (0, -.53, .006)]); d.st(k, [(-.08, -.690, .008), (0, -.660, .020), (.08, -.690, .008)])
    return d

def d_part():
    """One panel of the partition, field .42 x 1.52, middle at 0: strands that stand up round, one growing out of the other."""
    d = Des(); q = lambda p, m=1: d.st("black", p, m=m)
    q(loop(-.015, .520, .295, .205, .023, 4)); q([(-.045, .515, .034), (.0, .518, .046), (.045, .520, .034)])
    q([(-.185, .43, .014), (-.180, .56, .024), (-.110, .672, .032), (.02, .705, .032), (.135, .665, .030), (.180, .56, .026), (.172, .43, .024), (.10, .355, .026), (.0, .330, .030), (-.05, .25, .032), (-.020, .165, .030)], 2)   # brow, cheek and stem
    q(curl(-.105, .345, .070, 95, 400, .020, .014)); q(curl(.115, .235, .072, 120, -410, .022, .014)); q([(-.020, .165, .028), (-.11, .195, .024), (-.175, .255, .012)], 2)
    q([(-.185, .725, .010), (-.12, .735, .018), (-.05, .752, .008)]); q([(.185, .725, .010), (.12, .738, .018), (.06, .752, .008)])
    # joint ovoid and ribs in the middle
    q(loop(.0, -.035, .345, .235, .026)); q(loop(.0, -.042, .195, .105, .018)); q([(-.030, -.040, .018), (.03, -.040, .018)])
    q([(-.020, .165, .030), (.05, .135, .026), (.14, .125, .022), (.188, .08, .010)], 2); q([(-.035, .140, .022), (-.12, .115, .022), (-.185, .13, .010)], 2)
    q([(-.180, -.160, .010), (-.10, -.195, .022), (.02, -.200, .026), (.12, -.190, .022), (.182, -.150, .010)], 2)
    # foot: the stem goes on down and throws out curling feathers
    q([(.02, -.200, .030), (.055, -.285, .032), (.020, -.375, .032), (-.045, -.460, .030), (-.030, -.560, .028), (.045, -.625, .026), (.125, -.690, .016)], 2)
    q(curl(-.095, -.300, .078, 40, 420, .022, .014)); q(curl(.128, -.445, .070, 150, -420, .022, .014)); q(curl(-.120, -.600, .074, 60, 420, .022, .014))
    q([(.055, -.285, .024), (.13, -.310, .024), (.185, -.270, .010)], 2); q([(-.045, -.460, .022), (-.13, -.465, .022), (-.188, -.420, .010)], 2); q([(.045, -.610, .020), (.11, -.585, .022), (.185, -.600, .010)], 2); q([(-.030, -.690, .010), (.02, -.715, .020), (.09, -.745, .008)], 2); q([(-.185, -.70, .010), (-.12, -.725, .020), (-.04, -.750, .008)], 2)
    return d

def d_arch_beam():
    """Right half of the gate's beam, field 3.5 x .36 (x 0 to 1.75): 'black' is what is cut through the red down to the bare wood."""
    d = Des(); k = "black"; q = lambda p, m=1: d.st(k, p, m=m)
    def eye(x, y, w, h, a=0, t=.022): d.ov(k, x, y, w, h, a); d.ov(k, x, y-.003, w-2*t, h-1.9*t, a, cut=True); d.st(k, [(x-w*.20*cos(a), y-w*.2*sin(a), .006), (x-.02, y+.006, .015), (x+.02, y+.006, .015), (x+w*.20*cos(a), y+w*.2*sin(a), .006)])
    eye(.235, .02, .285, .200, 5)
    q([(0, .135, .016), (.045, .115, .020), (.070, .04, .018), (.055, -.045, .016), (0, -.070, .018)]); q([(0, -.135, .012), (.12, -.120, .018), (.26, -.130, .016), (.40, -.110, .008)])
    q([(.10, .155, .006), (.24, .158, .014), (.38, .135, .018), (.445, .06, .018), (.43, -.03, .014), (.37, -.07, .006)])
    # long feathers sweeping out
    q([(.50, .150, .006), (.64, .125, .018), (.80, .060, .020), (.93, -.02, .014), (1.00, -.10, .006)]); q([(.51, .060, .006), (.60, .045, .017), (.73, -.02, .018), (.83, -.09, .012), (.88, -.14, .005)]); q([(.49, -.05, .006), (.57, -.075, .016), (.66, -.12, .010), (.70, -.15, .005)])
    q([(.70, .155, .006), (.84, .145, .016), (.97, .085, .018), (1.055, .02, .010)])
    eye(1.215, .035, .235, .170, -4, .020)
    q([(1.03, .150, .008), (1.17, .160, .016), (1.32, .145, .018), (1.385, .07, .018), (1.365, -.02, .014), (1.31, -.06, .006)]); q([(1.05, -.110, .008), (1.18, -.095, .018), (1.32, -.120, .016), (1.42, -.150, .006)])
    q(curl(1.575, .015, .105, 170, -430, .018, .010)); q([(1.44, -.115, .006), (1.53, -.135, .015), (1.65, -.125, .016), (1.725, -.07, .008)]); q([(1.44, .150, .007), (1.55, .155, .014), (1.68, .125, .013), (1.72, .07, .006)])
    return d
def d_arch_post():
    """One post of the gate, field .28 x 1.36, middle at 0."""
    d = Des(); k = "black"; q = lambda p, m=1: d.st(k, p, m=m)
    d.ov(k, 0, .47, .205, .160, 0); d.ov(k, 0, .467, .160, .118, 0, cut=True); q([(-.045, .470, .006), (0, .478, .017), (.045, .470, .006)])
    q([(-.110, .40, .007), (-.112, .53, .014), (-.06, .610, .017), (.04, .615, .017), (.108, .54, .015), (.110, .42, .012), (.05, .345, .015), (-.04, .315, .017), (-.085, .24, .017), (-.06, .165, .014), (.01, .150, .007)], 2)
    q(curl(.040, .225, .062, 60, -390, .014, .009))
    d.ov(k, 0, .015, .215, .165, 0); d.ov(k, 0, .012, .170, .123, 0, cut=True); q([(-.04, .015, .008), (0, .018, .022), (.04, .015, .008)])
    q([(-.112, -.10, .006), (-.05, -.105, .014), (.03, -.120, .017), (.088, -.180, .017), (.07, -.265, .016), (-.01, -.305, .016), (-.085, -.365, .016), (-.09, -.455, .016), (-.02, -.510, .014), (.05, -.500, .007)], 2)
    q(curl(-.035, -.205, .062, 120, 390, .014, .009)); q(curl(.035, -.405, .060, 60, -390, .014, .009)); q([(-.108, -.565, .006), (-.04, -.600, .015), (.05, -.590, .015), (.108, -.540, .006)])
    return d

def d_breast():
    """Right half of the bird's front on the log, middle at 0, v from -.62 to .62 (pole units)."""
    d = Des()
    for v, k in ((.47, "red"), (.36, "blue")): d.st(k, [(0, v-.06, .032), (.09, v-.01, .032), (.19, v+.085, .014)])
    d.st("black", [(0, .245, .030), (.10, .290, .030), (.21, .385, .030), (.245, .47, .012)])
    d.u(.115, .285, .37, .205, -90, t=.16)
    d.st("black", [(.235, .30, .012), (.248, .12, .024), (.235, -.08, .024), (.22, -.12, .02)]); d.st("black", [(0, -.115, .030), (.12, -.115, .032), (.25, -.115, .030)])
    # tail feathers
    d.st("black", [(0, -.20, .026), (.12, -.20, .026), (.25, -.20, .024)])
    d.u(.175, -.20, .40, .165, -90, t=.17, fill="blue"); d.st("red", [(0, -.29, .040), (0, -.44, .044), (0, -.53, .030)]); d.st("red", [(0, -.26, .024), (0, -.36, .014), (0, -.43, .004)], cut=True)
    d.st("black", [(0, -.60, .034), (.06, -.585, .030), (.085, -.50, .018)])
    return d
WING = [(.115, 1.215, .085), (.20, 1.40, .100), (.33, 1.555, .098), (.50, 1.68, .080), (.67, 1.79, .055), (.80, 1.875, .028)]
FEATH = [((.67, 1.79), 36, .44, .052), ((.60, 1.735), 24, .46, .054), ((.50, 1.665), 12, .48, .056), ((.40, 1.585), 0, .47, .056), ((.31, 1.49), -13, .43, .055), ((.24, 1.38), -27, .36, .052), ((.18, 1.27), -42, .27, .046)]
def d_wing():
    """Paint on the right wing's arm (asset metres)."""
    d = Des()
    d.eye(.345, 1.545, .235, .150, 44, line=.16)
    d.st("black", [(.055, 1.20, .010), (.105, 1.36, .020), (.19, 1.51, .022), (.32, 1.655, .022), (.47, 1.755, .022), (.64, 1.85, .017), (.78, 1.895, .009)])
    d.st("black", [(.19, 1.17, .009), (.255, 1.29, .017), (.33, 1.41, .018), (.43, 1.52, .018), (.56, 1.615, .016), (.69, 1.725, .013), (.80, 1.845, .008)])
    d.st("red", [(.47, 1.655, .036), (.56, 1.712, .030), (.65, 1.776, .017), (.71, 1.822, .005)]); d.st("red", [(.46, 1.648, .020), (.54, 1.700, .009), (.60, 1.74, .004)], cut=True)
    d.st("red", [(.135, 1.235, .030), (.175, 1.335, .036), (.225, 1.42, .026)]); d.st("red", [(.13, 1.22, .017), (.165, 1.31, .012), (.19, 1.36, .004)], cut=True)
    return d

def flat():
    from PIL import Image
    sh = lambda d, dy: (lambda e: ([setattr(e, q, {k: [("st", [(x, y+dy, r) for x, y, r in i[1]]) if i[0] == "st" else (i[0], i[1], i[2]+dy, *i[3:]) for i in v] for k, v in getattr(d, q).items()}) for q in "abc"], e)[1])(Des())
    g = (74, 42, 23); COL_ = he38.he37.COL["black"]
    ims = [sh(d_gable(), -2.0).raster(4.6, 3.6, 150), d_screen().raster(1.56, 1.42, 400, mirror=False)]
    he38.he37.COL["black"] = "#b98652"
    ims += [d_portal_post().raster(.40, 1.46, 400, g, False), d_part().raster(.42, 1.54, 400, g, False), d_portal_beam().raster(2.16, .46, 400, g)]
    he38.he37.COL["black"] = "#d0a878"
    ims += [d_arch_beam().raster(3.5, .36, 300, (168, 54, 42)), d_arch_post().raster(.28, 1.36, 400, (168, 54, 42), False)]
    he38.he37.COL["black"] = COL_
    ims += [d_breast().raster(.56, 1.3, 350), sh(d_wing(), -1.5).raster(2.0, 1.0, 300)]
    o = Image.new("RGB", (1720, 1190)); P = [(0, 0), (700, 0), (1330, 0), (1500, 0), (0, 590), (0, 790), (1330, 600), (1460, 640), (0, 910)]
    for i, p in zip(ims, P): o.paste(Image.fromarray(i), p)
    o.save(ROOT/"_scratch/he39/flat.png")


# ---------------------------------------------------------------- the assets
def net(n, d, z, c, clip, grow=.3):
    """Unpainted carving as one cutter: `clip` (the sunk panel) round the forms left standing, with the last slits cut into them."""
    g = [grp("adds", d.prims(d.a["black"], c, z, grow)), grp("cuts", d.prims(d.c["black"], c, z, grow+.1), mode="sub"), *d.prims(d.b["black"], c, z, grow)]
    if getattr(d, "e", None): g.append(grp("slits", d.prims(d.e, c, z, grow), mode="sub"))
    return grp(n, [*clip, grp("forms", g, mode="sub")])

def portal_formline():
    px, pw, D = .84, .52, .60; y0, h, BD = 1.98, .62, .70
    wood = [box("beam", [0, y0+h/2, 0], [2.30, h, BD], W, round=.02)]
    wood.append(grp("beam_carving", [grp("face", [grp("half", [net("net", d_portal_beam(), 0, GR, [box("panel", [0, 0, 0], [2.17, .475, .056], GR, round=.15)])], mirror="x")], at=[0, y0+h/2, BD/2])], mirror="z", mode="sub"))
    post = [box("post", [px, y0/2, 0], [pw, y0+.04, D], "#a36b3c", round=.02),
            grp("carving", [grp("face", [net("net", d_portal_post(), 0, GR, [box("panel", [0, 0, 0], [.400, 1.455, .056], GR, round=.15)])], at=[px, 1.165, D/2])], mirror="z", mode="sub"),
            grp("foot", [bx("line", px-.5, px+.5, .30, .32, -1, 1, WD)], mode="seam", blend=.012)]
    wood += [grp("posts", post, mirror="x")]
    ax, ay, Q = -.2417, .890, 1.0                                 # two flat arcs from (.58, 1.46) up to the point (0, 1.86)
    side = lambda x, rr, dp, **k: cyl("side", [x, ay, 0], rr, dp, WD, axis="z", **k)
    wood.append(grp("arch", [bx("board", -.62, .62, 1.40, y0+.04, -.21, .21, WL), grp("opening", [side(ax, Q, 1), side(-ax, Q, 1, mode="intersect")], mode="sub"),
                             grp("rim", [grp("line", [side(ax, Q+.062, .05), side(ax, Q+.036, .2, mode="sub"), bx("half", .0, 2, 1.3, 3, -1, 1, WD, mode="intersect")], at=[0, 0, .21], mirror="x")], mode="sub", mirror="z")]))
    wood.append(grp("pegs", [cyl("peg", R([px+s*.12, y0+h, 0]), .040, .05, WL, round=.2) for s in (1, -1)], mirror="x"))
    return ("Carved portal of a plank house. Mass: two broad square cedar posts on uncut feet, a heavier beam lying on them, a thick board let in between them. Cut: a pointed arch through that board with a groove along its edge; on every post and on the beam, front and back, a panel sunk round one crest-style design left standing at the old surface, no paint: on the beam two great ovoid eyes on a frontal nose and an outward looking beaked head at each end; up each post a small head, two ovoids in U forms and a star of four horns. Mirror x and z. Figures of our own.",
            tg("door", ["portal", "doorway", "carved door frame", "longhouse entrance", "archway", "carved gateway"], "opening", {"Wood": 0}, cut={"shape": "rect", "at": [0, 0, 0], "size": [1.68, 2.28]}), [L("Wood", wood, .8)])

def finial_thunderbird():
    A, LN, hw, T = 37, 1.32, .13, .11; Y = LN*sin(A)+hw*cos(A)
    wood = [grp("boards", [grp("turned", [bx("board", -.30, LN, -hw, hw, -T/2, T/2, "#9b6438"), bx("groove", -1, LN+1, -hw+.030, -hw+.045, T/2-.012, T/2+.1, GR, mode="sub"), bx("groove", -1, LN+1, hw-.045, hw-.030, T/2-.012, T/2+.1, GR, mode="sub")], at=R([0, Y, 0]), rotate=[0, 0, -A])], mirror=None)]
    b = wood[0]; b.pop("mirror"); o = json.loads(json.dumps(b)); t = o["children"][0]; t["rotate"] = [0, 0, 180+A]; t["at"] = R([0, Y, -.012]); o["name"] = "boards_left"
    for q in t["children"]:
        q["color"] = q["color"] if q["name"] == "groove" else "#a56d3e"
    wood.append(o)
    wood += [bx("tie", -.72, .72, .36, .52, -T/2-.075, -T/2+.012, WD), grp("pegs", [cyl("peg", R([.60, .44, -T/2-.08]), .028, .05, WL, axis="z", round=.2)], mirror="x")]
    # wings: seven feathers in two depths behind a thick arm
    lay = {"Wood": wood, "Wood_black": []}
    for i in (0, 1):
        z0, z1 = (.030, .078) if i else (.052, .100)
        fe, tp = [], []
        for (x, y), a, l, r in FEATH[i::2]:
            q = lambda t: (x+l*t*cos(a), y+l*t*sin(a), (z0+z1)/2)
            fe.append(spl("feather", [(*q(0), r*.8), (*q(.55), r*1.02), (*q(.88), r*.80), (*q(1.0), r*.50)], WL if i else W))
            tp.append(spl("tip", [(*q(.78), r*.93+.004), (*q(.88), r*.80+.007), (*q(1.0), r*.50+.007)], BLK))
        wood.append(grp(f"feathers{i}", [*fe, box("slab", [1, 1.5, (z0+z1)/2], [4, 4, z1-z0], W, mode="intersect")], mirror="x"))
        lay["Wood_black"].append(grp(f"tips{i}", [*tp, box("slab", [1, 1.5, (z0+z1)/2+.002], [4, 4, z1-z0+.016], BLK, mode="intersect")], mirror="x"))
    wood.append(grp("arm", [spl("arm", [(x, y, .10, r*1.10) for x, y, r in WING], W), box("slab", [1, 1.5, .095], [4, 4, .11], W, mode="intersect")], mirror="x"))
    for n, g in flat_layers(d_wing(), .150, {"black": .013, "red": .010, "blue": .008}).items(): lay.setdefault(n, []).append(grp("wing_paint", g, mirror="x"))
    P = Post(.30); w = P.l["w"]
    w += [cyl("body", [0, .72, 0], .30, 1.40, W, round=.16)]
    P.wrap(d_breast(), 0, .74, "breast", .016)
    eagle_head(P, 1.33, .335, False)
    horn_ = lambda k, c, e: P.l[k].append(spl("horn", [(.13, 1.78, .10, .070-e), (.20, 1.90, .11, .062-e), (.30, 1.975, .11, .054-e), (.40, 1.955, .11, .046-e), (.435, 1.875, .11, .038-e), (.385, 1.825, .11, .030-e), (.335, 1.855, .11, .020-e*.5)], c, mirror="x"))
    horn_("r", RED, 0)
    put(lay, P.done(), at=[0, .36, .13], size=.62)
    return ("Thunderbird gable finial. Mass: two cedar bargeboards that cross at the ridge at 37 degrees, their ends standing out past it, held by a pegged tie at the back. In front of the crossing sits the bird: an upright round log for the body, painted with chevrons, split U forms and three tail feathers that follow its round; barrel head with cut eye sockets, strongly hooked yellow beak and curled red horns, the mark of the thunderbird. Wings are flat boards spread upwards: a thick arm with an eye at the wrist over seven separate feathers in two depths, black tips. Mirror x. A figure of our own.",
            tg("finial", ["thunderbird", "gable ornament", "roof finial", "gable crest", "carved eagle", "roof decoration"], "roof", lay, depicts="thunderbird"), LL(lay))

def screen_whale():
    X, H, pz = .90, 1.86, .07; y0, y1 = .24, 1.76
    wood = [bx("planks", -.86, .86, y0+.05, y1-.05, -.028, .028, WL), grp("joints", [box("joint", [0, 1, 0], [.010, 3, 1], WD, repeat=lin(8, 1, 1, .195, 0, 0))], mode="seam", blend=.008),
            bx("rail_low", -.85, .85, y0, y0+.12, -.055, .055, W, .05), bx("rail_top", -.85, .85, y1-.12, y1, -.055, .055, W, .05),
            grp("posts", [bx("post", X-.065, X+.065, .04, H, -pz, pz, W, .05), bx("cap", X-.078, X+.078, H-.045, H, -pz-.013, pz+.013, WL, .15)], mirror="x"),
            grp("feet", [bx("foot", X-.075, X+.075, 0, .115, -.33, .33, "#94603a", .05), grp("chamfer", [box("c", [X, .125, .335], [.4, .11, .16], WL, rotate=[38, 0, 0], mirror="z")], mode="sub"), cyl("peg", [X+.07, .085, 0], .022, .03, WL, axis="x")], mirror="x"),
            grp("battens", [bx("b", .36, .46, y0+.10, y1-.10, -.070, -.02, W, .05)], mirror="x")]
    lay = {"Wood": wood}
    for n, g in flat_layers(d_screen(), 0, {"black": .012, "red": .009, "blue": .009, "cream": .010}).items(): lay[n] = [grp("on_planks", g, at=[0, .982, .028], size=.92)]
    # the painted frame: swelling red and blue-green pieces in turn
    fr = Des()
    for y in (y0+.06, y1-.06):
        for x in (-.56, 0, .56): fr.st("red", [(x-.17, y, .006), (x-.10, y, .034), (x+.10, y, .034), (x+.17, y, .006)])
        for x in (-.28, .28): fr.ov("blue", x, y, .17, .070)
    for y in (.47, 1.0, 1.53):
        for s in (1, -1): fr.st("red", [(s*X, y-.18, .006), (s*X, y-.10, .040), (s*X, y+.10, .040), (s*X, y+.18, .006)])
    for y in (.735, 1.265):
        for s in (1, -1): fr.ov("blue", s*X, y, .17, .082, 90)
    lo = Des(); po = Des()
    for k in ("red", "blue"):
        for i in fr.a[k]: (po if abs(i[1][0][0] if i[0] == "st" else i[1]) > .8 else lo).a[k].append(i)
    for e, z in ((lo, .055), (po, pz)):
        for n, g in flat_layers(e, z, {"black": 0, "red": .009, "blue": .009, "cream": 0}).items(): lay[n] += [grp("frame", g)]
    return ("Standing screen. Mass: cedar planks in a frame of two rails between two posts, posts tenoned and pegged into chamfered cross feet, two battens at the back. Cut: plank joints as seams. Added on the front: a killer whale over a salmon, both swimming left, each one swelling black form with windows that show red and blue-green split forms with a bare edge; red and blue-green pieces in turn along the frame. Not symmetric. A design of our own.",
            tg("screen", ["whale screen", "room divider", "painted screen", "folding screen", "orca painting", "house screen"], "ground", lay, depicts="orca"), LL(lay))

def partition_carved():
    X, H = .90, 2.05; y0, y1 = .17, 1.92; c = (.375+.825)/2
    wood = [bx("planks", -.33, .33, y0+.05, y1-.05, -.032, .032, WL), grp("joints", [box("joint", [0, 1, 0], [.012, 3, 1], GR, repeat=lin(3, 1, 1, .155, 0, 0))], mode="seam", blend=.010),
            grp("ground", [bx("g", .36, .85, y0+.05, y1-.05, -.016, .016, GR)], mirror="x"),
            bx("rail_low", -.85, .85, y0, y0+.15, -.062, .062, W, .05), bx("rail_top", -.85, .85, y1-.15, y1, -.062, .062, W, .05),
            grp("stiles", [bx("stile", .312, .378, y0+.1, y1-.1, -.055, .055, W, .05)], mirror="x"),
            grp("posts", [bx("post", X-.080, X+.080, 0, H, -.080, .080, "#a36b3c", .04), bx("neck", X-.2, X+.2, H-.115, H-.095, -1, 1, GR, mode="seam", ), cyl("peg", R([X, y1-.075, 0]), .022, .18, WL, axis="z", round=.2), cyl("peg2", R([X, y0+.075, 0]), .022, .18, WL, axis="z", round=.2)], mirror="x")]
    wood[-1]["children"][1]["blend"] = .010
    d = d_part(); f = .955
    st = [spl(f"strand{i}", [(x*1.04, y*f, .012+.15*r, max(.011, r)) for x, y, r in it[1]], WL if i < 3 else W, .006) for i, it in enumerate(d.a["black"])]
    wood.append(grp("carving", [grp("panel", st, at=[c, (y0+y1)/2, 0])], mirror="xz"))
    return ("Carved partition. Mass: two square cedar posts, two pegged rails, two stiles; four plain planks fill the middle, joints as seams. The two side panels are carved on both faces: strands left standing round and full on a sunk dark ground, one growing out of the other: a great eye with brow and cheek, a stem that goes down through an ovoid joint and throws out curling feathers at the foot. Unpainted. One panel, mirrored in x and z. A design of our own.",
            tg("partition", ["room divider", "carved screen", "carved panel", "wooden partition", "house screen", "interior wall"], "ground", {"Wood": 0}), [L("Wood", wood, .8)])

def gable_painted_face():
    X, E, PK = 2.5, 3.2, 4.7; a = math.degrees(math.atan2(PK-E, X)); import random; rn = random.Random(7)
    def clip(c, up=0): return [box("slope", R([s*10*sin(a)*-1, PK+up-10*cos(a), 0]), [30, 20, 9], c, rotate=R([0, 0, -s*a]), mode="intersect") for s in (1, -1)]
    ws = [rn.uniform(.82, 1.18) for _ in range(14)]; k = 2*X/sum(ws); x = -X; rows = ([], []); joints = []
    pal = ["#b17843", "#a86f3d", "#ba814b", "#a46b3b"]
    for i, q in enumerate(ws):
        rows[i % 2].append(bx(f"board{i}", x-(.0 if i else 0), x+q*k, 0, PK, .0, .20, pal[(i+rn.randrange(2)) % 4])); x += q*k
        if i < 13: joints.append(bx("joint", x-.011, x+.011, -1, 9, .165, 1, GR))
    fr = [bx("sill", -X, X, 0, .30, -.20, .02, "#8f5a32"), bx("band", -X, X, E-.28, E, -.20, .02, "#8f5a32"), bx("king", -.14, .14, .2, PK, -.17, .02, "#8f5a32"), bx("stud", 1.22, 1.46, .2, 4.4, -.17, .02, "#8f5a32", mirror="x"), bx("end_post", X-.30, X, 0, E+.1, -.20, .02, "#8f5a32", mirror="x"),
          grp("rafter", [box("r", R([-(X/2)*-1, (E+PK)/2-.14, -.09]), [3.1, .28, .22], "#8f5a32", rotate=R([0, 0, -a]))], mirror="x")]
    # odd boards end a little lower, so that the gable line steps
    wood = [grp("boards", [*rows[0], *clip(W)]), grp("boards_low", [*rows[1], *clip(W, -.045)]), grp("joints", joints, mode="sub"), grp("frame", [*fr, *clip(WD, -.045), bx("inside", -X, X, 0, 9, -1, 1, WD, mode="intersect")])]
    lay = {"Wood": wood}
    for n, g in flat_layers(d_gable(), 0, {"black": .030, "red": .023, "blue": .020}).items(): lay[n] = [grp("both", [grp("on_wall", g, at=[0, 0, .20])], mirror="x")]
    return ("Painted gable wall. Mass: fourteen upright split cedar boards of uneven width, clipped to the gable, every other one a little lower; behind them sill, posts, band beam and rafters, so that the ends are flat, square and .4 thick. Eaves 3.2 as the kit's walls, ridge 4.7. Cut: board joints. Added on the front: one great crest-style face of our own, half and mirrored: two ovoid eyes with blue-green sockets, two tall feathers on the brow, a red mouth band with ovoids between black lines, six feathers hanging from it, bare cedar between all colours.",
            tg("wall", ["gable wall", "painted house front", "longhouse front", "plank wall", "painted wall", "crest painting"], "ground", lay, sockets={"left": {"joins": "wall", "at": [-X, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [X, 0, 0], "dir": [1, 0, 0]}}), LL(lay))

def arch_red_carved():
    px, y0, D = 1.42, 2.70, .40; RW, GY = "#b04433", "#9a8f7e"
    bare = "#d0a06a"
    beam = [bx("beam", -2.02, 2.02, y0, y0+.60, -D/2-.03, D/2+.03, W), cyl("camber", [0, y0+.58-22, 0], 22, 2, WL, axis="z", mode="intersect"),
            grp("ends", [box("cut", [2.06, y0+.05, 0], [.20, 1.2, 2], WL, rotate=[0, 0, -11], mirror="x")], mode="sub"),
            grp("under", [bx("u", 1.76, 2.2, y0-.1, y0+.045, -1, 1, WD, mirror="x"), bx("mid", -1.05, 1.05, y0-.1, y0+.025, -1, 1, WD)], mode="sub")]
    post = [bx("core", px-.21, px+.21, .3, y0+.05, -.188, .188, bare), bx("collar", px-.235, px+.235, .93, .985, -.215, .215, WL, .1),
            grp("foot", [S("cube", "butt", [px, .47, 0], [.50, .94, .46], GY, round=.10), grp("splits", [box("s", R([px+x, y, z]), R([.022, h, .05]), "#6e6558", rotate=[0, 0, a_]) for x, y, h, z, a_ in ((-.15, .5, .7, .23, 2), (-.04, .62, .6, .23, -2), (.08, .40, .75, .23, 1), (.17, .66, .5, .23, -3), (-.1, .55, .7, -.23, 1), (.09, .45, .7, -.23, -2))], mode="sub"),
                         grp("side_splits", [box("s", R([px+x, y, z]), R([.05, h, .022]), "#6e6558", rotate=[a_, 0, 0]) for x, y, h, z, a_ in ((.25, .5, .7, -.1, 2), (.25, .62, .55, .06, -2), (-.25, .5, .7, .08, 2), (-.25, .42, .6, -.07, -2))], mode="sub"),
                         box("chip", [px+.26, .06, .22], [.16, .24, .14], "#857b6b", rotate=[12, 40, 20], mode="sub")])]
    wood = [grp("beam", beam), grp("posts", post, mirror="x"), grp("pegs", [cyl("peg", R([px, y0+.46, 0]), .05, .05+.05, WL, round=.2)], mirror="x")]
    t = .022
    def carve(d, g):
        """The lines as a cutter, for the paint and for the wood under it."""
        wide = [("st", [(x, y, r*g) for x, y, r in i[1]]) if i[0] == "st" else i for i in d.a["black"]]
        return grp("lines", [grp("rings", [x for i in wide if i[0] == "ov" for x in d.prims([i], bare, 0, .070)]), grp("islands", d.prims(d.c["black"], bare, 0, .3), mode="sub"), *[x for i in wide if i[0] == "st" for x in d.prims([i], bare, t-.006, .07)]], mode="sub")
    dp = d_arch_post()                                             # spread over the post's face
    for m in (dp.a, dp.c): m["black"] = [("st", [(x*1.40, y*1.13, r) for x, y, r in i[1]]) if i[0] == "st" else ("ov", i[1]*1.4, i[2]*1.13, i[3]*1.4-(.02 if m is dp.c else 0), i[4]*1.13-(.02 if m is dp.c else 0), *i[5:]) for i in m["black"]]
    beam_cut = carve(d_arch_beam(), 1.35); post_cut = {**carve(dp, 1.55), "mode": "add"}
    red = [grp("beam_face", [grp("face", [bx("panel", 0, 1.80, -.205, .195, -.02, t, RW, .06), beam_cut], at=[0, y0+.275, D/2+.03], mirror="x")], mirror="z"),
           grp("post_faces", [bx("sleeve", px-.225, px+.225, .98, y0+.01, -.205, .205, RW, .05), grp("cut", [grp("face", [post_cut], at=[px, 1.85, .205])], mirror="z", mode="sub")], mirror="x")]
    beam.append(grp("lines", [grp("face", [grp("half", [{**beam_cut, "mode": "add"}], mirror="x")], at=[0, y0+.275, D/2+.03])], mirror="z", mode="sub"))
    post.insert(1, grp("lines", [grp("face", [post_cut], at=[px, 1.85, .205])], mirror="z", mode="sub"))
    lay = {"Wood": wood, "Wood_red": red}; tags = tg("gate", ["archway", "carved gate", "gateway", "red gate", "entrance arch", "village gate"], "ground", lay); tags["layers"]["Wood_red"] = {**PAINTED, "hollow": True}
    return ("Free-standing red gate. Mass: two square cedar posts that end below in thick grey weathered butts, left as they were split; a heavy beam lies on them, its top line cambered, its ends cut slanting, pegged from above. Paint is a layer of its own: a red skin round the posts and red panels on both faces of the beam; the design is cut through it down to the bare wood as pale swelling lines: a frontal face in the middle, feathers sweeping out, an ovoid and a scroll at each end; ovoids tied by S scrolls down the posts. Mirror x and z. No sockets: it stands free.",
            tags, LL(lay))


def main(args):
    if args == ["flat"]: return flat()
    nf = ROOT/"_scratch/he39/numbers.json"; nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tag, layers = globals()[t](); d = ROOT/FN/TYPES[t]/t/"candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d/f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        (d/f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tag, "layers": layers}, indent=1, default=float))
        print(f"{FN}{TYPES[t]}/{t}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))
    nf.write_text(json.dumps(nums))
if __name__ == "__main__": main(sys.argv[1:])
