"""Cyberdeck MK-02 · slide-simple: 2 printed parts, no bought hardware.
  holder = Switch V1 tablet (no Joy-Con) turned 180 deg (USB-C on the rear edge, vents/power/volume/game card on the front
           edge), female dovetail grooves in its underside, 4 flexure detent arms in the floor, 2 print-in-place side legs
           (double-cone hinge) for the desk stand.
  tray   = JOMAA Mini pocket + 2 walls with male dovetail ridges + tail bar with 2 detent bumps; slides out toward the user.
  python ss.py        (build123d 0.14, ~1 min)

Frame (holder, closed, flat on the desk): X width (+ right seen from the user), Y front (user) -> rear, Z up, mm.
Holder front face y = 0, Switch front edge (vents/buttons after the flip) at y = SW_Y0. Tray modelled in its closed pose;
open = tray moved by -TRAVEL in y. Writes out/asm/<part>.stl, out/step/<part>.step, out/geom.json."""
import json, math, os, sys
from build123d import (Box, Cylinder, Cone, Pos, Rot, Vector, Wire, Face, Solid, RectangleRounded, extrude, export_stl,
                       export_step, Plane, Sphere)

HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, "..", "params.json")))
OUT = os.path.join(HERE, "out"); [os.makedirs(os.path.join(OUT, d), exist_ok=True) for d in ("asm", "step")]
C_RAIL = float(os.environ.get("C_RAIL", "0.3"))       # dovetail clearance (normal to every face) - from the test piece

# ------------------------------------------------------------------ bought / measured things (estimates, see README)
SW_W, SW_H, SW_T = P["SW_W"], P["SW_H"], P["SW_T"]        # Switch V1 tablet 173 x 102 x 13.9
KL, KD, KF, KB = P["KL"], P["KD"], P["KT_F"], P["KT_B"]   # JOMAA Mini 195 x 85, wedge 5 (front) -> 9.2 (rear) incl. keys
KEY_REAR = KD / 2 + 31.4                                 # rear edge of the top key row from the keyboard front edge
# Switch front edge after the 180 deg flip (x seen from the user): estimates, measure the real one
BTN = {"power": 63.0, "vol-": 50.0, "vol+": 41.0, "jack": -45.0}
CARD = (-77.0, -55.0)                                    # game card slot
VENT = (-28.0, 28.0)                                     # exhaust grille
KS = (54.0, 84.0, P["KS_Y0"], P["KS_Y1"])                # kickstand flap x0,x1 and y from the (now front) edge
PLUG = (12.0, 7.0)                                       # big USB-C overmould w x t

# ------------------------------------------------------------------ heights
G = 0.3                       # clearance around bought parts
TF = 1.4                      # tray floor
KB_C = 0.45                   # keyboard pocket clearance (mk01/mk02)
Z_H = round(TF + KB + 0.6, 2)  # 11.2 holder underside (0.6 above the rear keys)
Z_BAR = Z_H - 0.2             # tray wall / tail bar top
FLOOR = 3.0
Z_SW = Z_H + FLOOR            # 14.2 Switch back
Z_FACE = Z_SW + SW_T          # 28.1
Z_USB = Z_FACE - SW_T * P["USB_ZF"]
TOP = Z_FACE + 0.3 + 1.0      # 29.4 lip top
LIP = 2.0                     # lip over the side bezels (horizontal 2 mm overhang)
# ------------------------------------------------------------------ plan
SW_Y0 = 10.0                  # Switch front edge (chin in front: vents >= 8 mm free, desk-stand foot)
SW_Y1 = SW_Y0 + SW_H          # 112 Switch rear edge (USB-C)
D_H = SW_Y1 + 3.0             # 115 holder depth
XP = SW_W / 2 + G             # 86.8 pocket half width
POST_X = 80.0                 # front corner posts |x| >= POST_X (front edge features all inside |x| < 78)
W_H = 111.0                   # holder half width
XK = KL / 2 + KB_C            # 97.95 keyboard pocket half width
X_TO = 103.0                  # tray wall outer face
# dovetail: ridge on the tray wall top, groove in the holder underside
XR = 100.3                    # ridge centre
DT_ROOT, DT_H, DT_ANG = 4.4, 2.6, 25.0   # root width, height, flank angle from vertical (prints without support both ways)
DT_TOP = DT_ROOT + 2 * DT_H * math.tan(math.radians(DT_ANG))
# keyboard / travel
TRAY_Y0 = -2.5                # tray front lip front face (closed stop: lip rear face against the holder front face y=0)
KB_Y0 = KB_C                  # keyboard front edge (pocket front wall = the lip, y -2.5..0)
KB_Y1 = KB_Y0 + KD
TRAY_Y1 = D_H - 1.0           # 114 tray rear end
TRAVEL = round(KB_Y0 + KEY_REAR + 2.0, 1)   # rear key row 2 mm in front of the holder front face
BAR = (TRAY_Y1 - 6.0, TRAY_Y1)              # tail bar (detent bumps on top)
# detent: bump on the tail bar, flexure arms with fingers in the holder floor
X_TRK = 40.0                  # bump track |x|
BUMP_W, BUMP_H, BUMP_TOP = 3.0, 1.0, 1.0    # x width, height above the bar, flat top length (front face vertical, rear 45 deg)
BUMP_Y = BAR[0] + 2.0          # bump front face (closed pose)
REL = Z_BAR + BUMP_H + 0.45    # relief groove roof in the holder underside
ARM_T, ARM_B, ARM_L = 1.6, 5.0, 18.0        # beam thickness (z), width (x), length root -> finger centre
SLOT = 0.8                    # cut around the arms
TAB_X, TAB_Y0, TAB_T = (68.0, 78.0), 95.0, 1.8   # Switch rear snap tabs (floor cantilevers)
USB_NOTCH = 11.0              # |x| floor notch behind the port (L plug pointing down)
# side legs (desk stand), print-in-place double-cone hinge at the rear
X_RW = 106.0                  # leg recess inner wall
LEG_X = (106.4, 109.2)
CHEEK_X = (109.6, W_H)
LEG_H = 10.0
Y_HG = 104.0                  # hinge axis y
Z_HG = Z_H + LEG_H / 2        # hinge axis z
LEG_Y0 = 0.5                  # folded leg tip
LEG_R = LEG_H / 2
ROOF = Z_H + LEG_H + 0.4      # flat roof over the hinge zone
ALPHA = 55.0                  # screen angle from the desk when standing
LOBE_R = 6.3
CONE = (1.3, 1.9)              # hinge cones: height, base radius (45 deg)
STOP_R = (ROOF - Z_HG, 6.9)   # stop block in the hinge zone: annulus sector under the roof
STOP_TH = 56.0                # its face (deg from +y toward +z); the lobe's leading face meets it at PHI_D


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))


def rr(w, d, r, z0, z1, cx=0.0, cy=0.0):
    return Pos(cx, cy, z0) * extrude(RectangleRounded(w, d, r), amount=z1 - z0)


def cylx(y, z, r, x0, x1):
    return Pos((x0 + x1) / 2, y, z) * Rot(0, 90, 0) * Cylinder(r, abs(x1 - x0))


def cyly(x, z, r, y0, y1):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(r, abs(y1 - y0))


def cylz(x, y, r, z0, z1):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, z1 - z0)


def prof_y(pts_xz, y0, y1):
    f = Face(Wire.make_polygon([Vector(x, y0, z) for x, z in pts_xz], close=True))
    return Solid.extrude(f, Vector(0, y1 - y0, 0))


def prof_x(pts_yz, x0, x1):
    f = Face(Wire.make_polygon([Vector(x0, y, z) for y, z in pts_yz], close=True))
    return Solid.extrude(f, Vector(x1 - x0, 0, 0))


def mirror_x(s):
    return s.mirror(Plane.YZ)


def both(s):
    return s + mirror_x(s)


def cone_x(x0, x1, r0, r1, y, z):
    """truncated cone along x from (x0, radius r0) to (x1, radius r1)"""
    c = Cone(r0, r1, abs(x1 - x0))                       # along +z, base at -h/2
    if x1 > x0:
        return Pos((x0 + x1) / 2, y, z) * Rot(0, 90, 0) * c
    return Pos((x0 + x1) / 2, y, z) * Rot(0, -90, 0) * c


# ================================================================== dovetail profile (right side, XZ)
def ridge_pts(off=0.0, z_lo=None):
    """ridge root at Z_BAR, top at Z_BAR+DT_H, flanks DT_ANG from vertical; 'off' = normal offset of flanks and top"""
    t = math.tan(math.radians(DT_ANG)); c = math.cos(math.radians(DT_ANG))
    z0 = Z_BAR if z_lo is None else z_lo
    z1 = Z_BAR + DT_H + off
    hw = lambda z: DT_ROOT / 2 + (z - Z_BAR) * t + off / c
    return [(XR - hw(z0), z0), (XR + hw(z0), z0), (XR + hw(z1), z1), (XR - hw(z1), z1)]


# ================================================================== standing geometry: leg angle for ALPHA
def stand_solve():
    """holder stands on the tray front-bottom edge C (y TRAY_Y0, z 0), screen ALPHA from the desk, legs deployed.
    World: u = horizontal toward the back, v = up. holder y -> (cos a, sin a), z -> (-sin a, cos a)."""
    a = math.radians(ALPHA)
    uv = lambda y, z: (y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a))
    uc, vc = uv(TRAY_Y0, 0.0)
    L = Y_HG - (LEG_Y0 + LEG_R)                          # axis -> centre of the round tip
    prev, roots = None, []
    for i in range(0, 18001):
        ph = math.radians(i / 100)
        # leg pose: rotate about X through the hinge by +phi: (y,z) -> (y c - z s, y s + z c) relative to the axis
        dy, dz = -L * math.cos(ph), -L * math.sin(ph)
        ut, vt = uv(Y_HG + dy, Z_HG + dz)
        err = (vt - vc) - LEG_R                           # round tip centre one radius above the desk
        if prev is not None and prev[1] * err <= 0:
            roots.append((i / 100, err, ut - uc))
        prev = (i, err)
    if not roots:
        raise SystemExit(f"legs too short for ALPHA={ALPHA}")
    phi, err, ut = max(roots, key=lambda r: r[2])          # the root with the tip furthest behind the front contact
    return dict(phi=phi, err=round(err, 3), tip_u=round(ut, 1), alpha=ALPHA)


STAND = stand_solve()
PHI_D = STAND["phi"]
LOBE_TH = STOP_TH - PHI_D      # lobe leading face reaches the stop block face at PHI_D


# ================================================================== dummies
def switch_dummy():
    s = rr(SW_W, SW_H, P["SW_CR"], Z_SW, Z_FACE, 0, (SW_Y0 + SW_Y1) / 2)
    s -= box(-4.4, 4.4, SW_Y1 - 6.5, SW_Y1 + 0.1, Z_USB - 1.4, Z_USB + 1.4)       # USB-C port (rear edge now)
    for n, x in BTN.items():                                                  # buttons/jack on the front edge
        if n == "jack":
            s -= cyly(x, (Z_SW + Z_FACE) / 2, 1.8, SW_Y0 - 0.1, SW_Y0 + 6)
        else:
            s += box(x - (3.5 if n == "power" else 4.0), x + (3.5 if n == "power" else 4.0), SW_Y0 - 0.6, SW_Y0 + 0.5,
                     Z_SW + 5.0, Z_SW + 8.5)
    s -= box(CARD[0], CARD[1], SW_Y0 - 0.1, SW_Y0 + 3, Z_SW + 4.5, Z_SW + 8.0)  # game card flap
    for x in range(int(VENT[0]), int(VENT[1]) + 1, 4):                       # exhaust slots
        s -= box(x - 1.0, x + 1.0, SW_Y0 - 0.1, SW_Y0 + 2.0, Z_SW + 4.0, Z_SW + 9.5)
    return s


def screen_dummy():
    """glass + display area on the face (for the renders): 0.2 thick layer"""
    return rr(137.0, 77.0, 1.0, Z_FACE - 0.01, Z_FACE + 0.15, 0, (SW_Y0 + SW_Y1) / 2)


def jomaa_dummy():
    pts = [(KB_Y0, Z_KB := TF), (KB_Y1, TF), (KB_Y1, TF + KB), (KB_Y0, TF + KF)]
    w = prof_x(pts, -KL / 2, KL / 2)
    return w & rr(KL, KD, 4.0, -1, 20, 0, (KB_Y0 + KB_Y1) / 2)


def cable_straight():
    """user's straight USB-C cable in the Switch port: metal 8.3 x 2.5 x 6.6, overmould 12 x 7 x 22, cable 60"""
    y = SW_Y1
    p = box(-4.1, 4.1, y - 6.4, y + 0.3, Z_USB - 1.2, Z_USB + 1.2)
    p += Pos(0, y + 0.3 + 11, Z_USB) * Rot(90, 0, 0) * extrude(RectangleRounded(PLUG[0], PLUG[1], 3.4), amount=11, both=True)
    p += cyly(0, Z_USB, 2.0, y + 22, y + 80)
    return p


def cable_l(dirn):
    """90 deg plug: metal in the port, head 12 x 7 x 18 turning to 'up' (+z), 'down' (-z), 'left' (-x), 'right' (+x)"""
    y = SW_Y1
    p = box(-4.1, 4.1, y - 6.4, y + 0.3, Z_USB - 1.2, Z_USB + 1.2)
    h0 = Pos(0, y + 0.3 + 3.5, Z_USB) * Rot(90, 0, 0) * extrude(RectangleRounded(PLUG[0], PLUG[1], 3.4), amount=3.5, both=True)
    if dirn in ("up", "down"):
        s = 1 if dirn == "up" else -1
        head = box(-PLUG[0] / 2, PLUG[0] / 2, y + 0.3, y + 0.3 + PLUG[1], Z_USB - 3.5 if s > 0 else Z_USB - 15.0,
                   Z_USB + 15.0 if s > 0 else Z_USB + 3.5)
        cab = cylz(0, y + 0.3 + PLUG[1] / 2, 2.0, Z_USB + 15 if s > 0 else Z_USB - 45, Z_USB + 45 if s > 0 else Z_USB - 15)
    else:
        s = 1 if dirn == "right" else -1
        xa, xb = sorted((-PLUG[0] / 2 * s, s * 15.0))
        head = box(xa, xb, y + 0.3, y + 0.3 + PLUG[1], Z_USB - 3.5, Z_USB + 3.5)
        xa, xb = sorted((s * 15.0, s * 60.0))
        cab = cylx(y + 0.3 + PLUG[1] / 2, Z_USB, 2.0, xa, xb)
    return p + h0 + head + cab


# ================================================================== holder
def arm(kind):
    """flexure arm for the right track (x>0): beam along y, root at the front, finger over the bump track at the rear.
    kind 'open' = tooth (vertical rear face = end stop) + notch; 'closed' = notch with 40 deg ramps.
    Returns (arm solid, slot cutter)."""
    bump_f = BUMP_Y - (TRAVEL if kind == "open" else 0.0)          # bump front face in the holder frame
    fy0, fy1 = bump_f - 3.6, bump_f + 5.0                          # finger extent in y
    xb0, xb1 = X_TRK + 3.0, X_TRK + 3.0 + ARM_B                    # beam x
    xf0, xf1 = X_TRK - 3.0, xb1                                    # finger x (over the track)
    yc = (fy0 + fy1) / 2
    yr = yc - ARM_L                                                # root
    z0, z1 = Z_H, Z_H + ARM_T
    a = box(xb0, xb1, yr - 1.0, fy0 + 0.01, z0, z1) + box(xf0, xf1, fy0, fy1, z0, z1)
    zb = Z_BAR + BUMP_H + 0.25                                      # notch roof
    t40 = math.tan(math.radians(40))
    cut = prof_x([(fy0 - 0.01, z0 - 0.01), (fy0 + 1.0, z0 - 0.01), (fy0 - 0.01, z0 + 1.0)], xf0 - 1, xf1 + 1)   # front chamfer
    cut += prof_x([(fy1 + 0.01, z0 - 0.01), (fy1 - 1.0, z0 - 0.01), (fy1 + 0.01, z0 + 1.0)], xf0 - 1, xf1 + 1)  # rear chamfer
    n0, n1 = bump_f - 0.15, bump_f + BUMP_TOP + 0.25
    if kind == "open":
        notch = [(n0, z0 - 0.01), (n0, zb), (n1, zb), (n1 + (zb - z0) / t40, z0 - 0.01)]
    else:
        notch = [(n0 - (zb - z0) / t40, z0 - 0.01), (n0, zb), (n1, zb), (n1 + (zb - z0), z0 - 0.01)]
    cut += prof_x(notch, xf0 - 1, xf1 + 1)
    a = a - (cut & box(xf0, xf1, fy0 - 1, fy1 + 1, z0 - 1, z1))
    slot = box(xb0 - SLOT, xb1 + SLOT, yr, fy0, Z_H - 1, Z_SW + 1) + box(xf0 - SLOT, xf1 + SLOT, fy0 - SLOT, fy1 + SLOT, Z_H - 1, Z_SW + 1)
    return a, slot, dict(kind=kind, root_y=round(yr, 2), finger_y=(round(fy0, 2), round(fy1, 2)), bump_front=round(bump_f, 2))


ARMS = {}


def holder():
    h = rr(2 * W_H, D_H, 6.0, Z_H, TOP, 0, D_H / 2)
    # Switch pocket (open to the rear: Switch slides in from the back) + side lips + chin open in front of the edge
    h -= box(-XP, XP, SW_Y0 - G, D_H + 1, Z_SW, TOP + 1)
    for s in (-1, 1):
        xa, xb = sorted((s * XP, s * (XP - LIP)))
        h += box(xa, xb, SW_Y0 + 2.0, SW_Y1 - 1.0, Z_FACE + 0.3, TOP)
    h -= box(-POST_X, POST_X, -1, SW_Y0, Z_SW, TOP + 1)
    # rounded top edge of the frame (45 deg chamfer 1.2) on the outside
    for s in (-1, 1):
        h -= prof_y([(s * (W_H + 0.01), TOP - 1.2), (s * (W_H + 0.01), TOP + 0.01), (s * (W_H - 1.2), TOP + 0.01)], -1, D_H + 1)
    # dovetail grooves (lead-in 1.5 at the front)
    for s in (-1, 1):
        g = prof_y(ridge_pts(C_RAIL, z_lo=Z_H - 1), -1, D_H + 1)
        g += prof_y([(XR - DT_TOP / 2 - 1.8, Z_H - 0.01), (XR + DT_TOP / 2 + 1.8, Z_H - 0.01), (XR, Z_H + 2.2)], -1, 1.5)
        h -= g if s > 0 else mirror_x(g)
    # floor: USB-C notch behind the port, kickstand/microSD window (+x after the flip), intake window
    h -= box(-USB_NOTCH, USB_NOTCH, SW_Y1 - 1.5, D_H + 1, Z_H - 1, Z_SW + 1)
    h -= rr(KS[1] - KS[0], KS[3] - KS[2], 4, Z_H - 1, Z_SW + 1, (KS[0] + KS[1]) / 2, SW_Y0 + (KS[2] + KS[3]) / 2)
    h -= rr(56, 40, 6, Z_H - 1, Z_SW + 1, 0, SW_Y0 + 8 + 20)
    # detent: relief track + 4 arms (closed / open on both sides)
    for s in (-1, 1):
        tr = box(X_TRK - BUMP_W / 2 - 1.0, X_TRK + BUMP_W / 2 + 1.0, -1, D_H + 1, Z_H - 1, REL)
        h -= tr if s > 0 else mirror_x(tr)
    adds = []
    for kind in ("closed", "open"):
        a, slot, info = arm(kind)
        ARMS[kind] = info
        h -= both(slot)
        adds.append(both(a))
    for a in adds:
        h += a
    # Switch rear snap tabs: floor cantilever (thin), hook behind the Switch rear edge, ramp toward the rear
    for s in (-1, 1):
        xa, xb = sorted((s * TAB_X[0], s * TAB_X[1]))
        h -= box(xa - SLOT, xb + SLOT, TAB_Y0, D_H + 1, Z_H - 1, Z_SW + 1)
        h += box(xa, xb, TAB_Y0 - 1.0, D_H - 0.5, Z_H, Z_H + TAB_T)
        h += prof_x([(SW_Y1 + G, Z_H + TAB_T - 0.01), (SW_Y1 + G, Z_SW + 2.2), (SW_Y1 + G + 1.0, Z_SW + 2.2),
                     (D_H - 0.5, Z_SW - 0.6), (D_H - 0.5, Z_H + TAB_T - 0.01)], xa, xb)
    # side legs: recess (open at the bottom, outside and front), 45 deg roof chamfer, flat roof + cheek at the hinge
    for s in (-1, 1):
        cut = box(X_RW, W_H + 1, -1, Y_HG + 7.3, Z_H - 1, ROOF)
        cut += prof_y([(X_RW, ROOF - 0.01), (W_H + 1, ROOF - 0.01), (W_H + 1, ROOF + (W_H + 1 - X_RW))], -1, Y_HG - 7.0)
        add = box(CHEEK_X[0], CHEEK_X[1], Y_HG - 7.0, Y_HG + 7.3, Z_H, ROOF + 0.01)
        # cones (inner wall -> +x, cheek -> -x), 45 deg
        add += cone_x(X_RW - 0.01, X_RW + CONE[0], CONE[1], CONE[1] - CONE[0], Y_HG, Z_HG) + cone_x(CHEEK_X[0] + 0.01, CHEEK_X[0] - CONE[0], CONE[1], CONE[1] - CONE[0], Y_HG, Z_HG)
        # leg stop block: sector r STOP_R, STOP_TH..85 deg about the hinge axis, between inner wall and cheek
        sp = [(Y_HG + STOP_R[0] * math.cos(math.radians(a)), Z_HG + STOP_R[0] * math.sin(math.radians(a))) for a in range(int(STOP_TH), 86, 4)]
        sp += [(Y_HG + STOP_R[1] * math.cos(math.radians(a)), Z_HG + STOP_R[1] * math.sin(math.radians(a))) for a in range(85, int(STOP_TH) - 1, -4)]
        sp[0] = (Y_HG + STOP_R[0] * math.cos(math.radians(STOP_TH)), Z_HG + STOP_R[0] * math.sin(math.radians(STOP_TH)))
        sp[-1] = (Y_HG + STOP_R[1] * math.cos(math.radians(STOP_TH)), Z_HG + STOP_R[1] * math.sin(math.radians(STOP_TH)))
        add += prof_x(sp, X_RW - 0.01, CHEEK_X[0] + 0.01)
        # folded-leg dimple in the inner wall near the tip
        cut2 = Pos(X_RW, 6.0, Z_HG) * Sphere(1.2)
        if s < 0:
            cut, add, cut2 = mirror_x(cut), mirror_x(add), mirror_x(cut2)
        h = h - cut + add - cut2
    return h


def leg(s):
    """folded pose. Bar LEG_X x (LEG_Y0..Y_HG) x (Z_H..Z_H+LEG_H), round tip, disk at the hinge, stop lobe, cone sockets,
    retention bump on the inner face near the tip, nail notch under the tip."""
    x0, x1 = LEG_X
    l = box(x0, x1, LEG_Y0 + LEG_R, Y_HG, Z_H, Z_H + LEG_H) + cylx(LEG_Y0 + LEG_R, Z_HG, LEG_R, x0, x1)
    l += cylx(Y_HG, Z_HG, LEG_R, x0, x1)
    # stop lobe: sector radius LOBE_R between LOBE_TH-14 and LOBE_TH (deg from +y toward +z, about the hinge axis)
    th0, th1 = math.radians(LOBE_TH - 14), math.radians(LOBE_TH)
    pts = [(Y_HG, Z_HG)] + [(Y_HG + LOBE_R * math.cos(th0 + (th1 - th0) * i / 6), Z_HG + LOBE_R * math.sin(th0 + (th1 - th0) * i / 6))
                            for i in range(7)]
    l += prof_x(pts, x0, x1)
    # cone sockets (clearance 0.4 normal = 0.57 along the axis)
    k = 0.4 * math.sqrt(2)
    l -= cone_x(X_RW - 0.01, X_RW + CONE[0] + k, CONE[1] + k, CONE[1] - CONE[0], Y_HG, Z_HG)
    l -= cone_x(CHEEK_X[0] + 0.01, CHEEK_X[0] - CONE[0] - k, CONE[1] + k, CONE[1] - CONE[0], Y_HG, Z_HG)
    l += Pos(X_RW + 0.1, 6.0, Z_HG) * Sphere(0.8)                                   # bump 0.7 past the wall face, 0.3 inside the dimple
    l -= box(x0 - 1, x1 + 1, LEG_Y0 - 1, LEG_Y0 + 4.0, Z_H - 1, Z_H + 1.2)          # nail notch under the tip
    l &= box(x0 - 1, x1 + 1, -5, D_H, Z_H, Z_H + LEG_H + 2)
    return l if s > 0 else mirror_x(l)


# ================================================================== tray
def tray():
    t = rr(2 * X_TO, TRAY_Y1 - TRAY_Y0, 4.0, 0, TF, 0, (TRAY_Y0 + TRAY_Y1) / 2)
    for s in (-1, 1):
        xa, xb = sorted((s * XK, s * X_TO))
        t += box(xa, xb, TRAY_Y0 + 1.0, TRAY_Y1, 0, Z_BAR) & rr(2 * X_TO, TRAY_Y1 - TRAY_Y0, 4.0, 0, 30, 0, (TRAY_Y0 + TRAY_Y1) / 2)
    lip = rr(2 * X_TO, 6.0, 2.9, 0, Z_H + 1.8, 0, TRAY_Y0 + 3.0) & box(-X_TO, X_TO, TRAY_Y0, 0.0, 0, 30)
    t += lip
    t -= prof_x([(TRAY_Y0 - 1, Z_H + 1.81), (TRAY_Y0 + 1.2, Z_H + 1.81), (TRAY_Y0 - 1, Z_H - 0.4)], -X_TO - 1, X_TO + 1)  # lip top chamfer
    t -= box(-40, 40, TRAY_Y0 - 1, TRAY_Y0 + 1.0, 4.0, 7.0) & prof_x([(TRAY_Y0 - 1, 4.0), (TRAY_Y0 + 1.0, 4.0), (TRAY_Y0 + 1.0, 6.0),
                                                                        (TRAY_Y0 - 1, 8.0)], -41, 41)   # finger groove
    t += box(-XK + 0.01, XK - 0.01, BAR[0], BAR[1], 0, Z_BAR)                                     # tail bar
    # keyboard pocket + push-out window in the floor + tail windows
    t -= rr(2 * XK, KB_Y1 + KB_C, 4.0 + KB_C, TF, 40, 0, (KB_Y1 + KB_C) / 2)
    t -= rr(70, 40, 8, -1, TF + 1, 0, (KB_Y0 + KB_Y1) / 2)
    for cx in (-55, 0, 55):
        t -= rr(42, BAR[0] - KB_Y1 - 6, 4, -1, TF + 1, cx, (KB_Y1 + BAR[0]) / 2 + 1)
    # crush ribs at the keyboard ends (0.25 into the keyboard)
    for s in (-1, 1):
        for yy in (25.0, 60.0):
            r = box(s * (XK - 0.7), s * XK, yy - 1.5, yy + 1.5, TF, TF + 4.0)
            t += r
    # dovetail ridges (+ 45 deg lead-in on the rear 3 mm top)
    for s in (-1, 1):
        r = prof_y(ridge_pts(0.0), TRAY_Y0 + 1.0, TRAY_Y1)
        r -= prof_x([(TRAY_Y1 + 0.01, Z_BAR + 0.6), (TRAY_Y1 + 0.01, Z_BAR + DT_H + 0.1), (TRAY_Y1 - 2.0 - 0.01, Z_BAR + DT_H + 0.1)],
                    XR - 5, XR + 5)
        t += r if s > 0 else mirror_x(r)
    # detent bumps: front face vertical, flat top, 45 deg rear ramp
    for s in (-1, 1):
        b = prof_x([(BUMP_Y, Z_BAR - 0.01), (BUMP_Y, Z_BAR + BUMP_H), (BUMP_Y + BUMP_TOP, Z_BAR + BUMP_H),
                    (BUMP_Y + BUMP_TOP + BUMP_H, Z_BAR - 0.01)], X_TRK - BUMP_W / 2, X_TRK + BUMP_W / 2)
        t += b if s > 0 else mirror_x(b)
    # tail bar relief under the Switch snap tabs (they flex 2.4 down) and under the USB-C port (L plug pointing down)
    for s in (-1, 1):
        xa, xb = sorted((s * (TAB_X[0] - 3), s * (TAB_X[1] + 3)))
        t -= box(xa, xb, BAR[0] - 1, BAR[1] + 1, Z_H - 3.0, 40)
    t -= box(-USB_NOTCH, USB_NOTCH, BAR[0] + 1.5, BAR[1] + 1, 2.0, 40)
    return t


# ================================================================== rail test piece (print first)
def test_pieces():
    """ridge bar 80 long (tray wall + ridge + 12 mm platform with a bump on the track) and 3 groove blocks 26 long with
    C = 0.2 / 0.3 / 0.4 (marked with 2/3/4 grooves on the top); 0.3 block has a closed-type detent arm over the bump."""
    off = XR - 6.0                                           # local x: ridge centre at 6
    L = 80.0
    bar = box(XK - off - 0.0, X_TO - off, 0, L, Z_BAR - 4.0, Z_BAR) + prof_y([(x - off, z) for x, z in ridge_pts(0.0)], 0, L)
    bar += box(-12.0, XK - off + 0.01, 0, L, Z_BAR - 4.0, Z_BAR)  # platform (the "tail bar")
    bx = -6.0                                                # bump track x (local)
    by = L / 2
    bar += prof_x([(by, Z_BAR - 0.01), (by, Z_BAR + BUMP_H), (by + BUMP_TOP, Z_BAR + BUMP_H), (by + BUMP_TOP + BUMP_H, Z_BAR - 0.01)],
                  bx - BUMP_W / 2, bx + BUMP_W / 2)
    blocks = []
    for i, c in enumerate((0.2, 0.3, 0.4)):
        b = box(-14.0, X_TO - off + 4.0, 0, 26.0, Z_H, Z_H + 6.0)
        b -= prof_y([(x - off, z) for x, z in ridge_pts(c, z_lo=Z_H - 1)], -1, 27)
        b -= prof_y([(x - off, z) for x, z in [(XR - DT_TOP / 2 - 1.8, Z_H - 0.01), (XR + DT_TOP / 2 + 1.8, Z_H - 0.01), (XR, Z_H + 2.2)]],
                    -1, 1.5)
        b -= box(bx - BUMP_W / 2 - 1.0, bx + BUMP_W / 2 + 1.0, -1, 27, Z_H - 1, REL)
        for k in range(i + 2):                               # marks
            b -= box(-12.0 + k * 2.2, -11.0 + k * 2.2, 3, 23, Z_H + 5.4, Z_H + 6.1)
        if c == 0.3:                                         # detent arm: root at y 2, finger centred on y 13
            yc = 13.0
            fy0, fy1 = yc - 4.3, yc + 4.3
            a = box(bx + 3.0, bx + 3.0 + ARM_B, 0.5, fy0 + 0.01, Z_H, Z_H + ARM_T) + box(bx - 3.0, bx + 3.0 + ARM_B, fy0, fy1, Z_H, Z_H + ARM_T)
            zb = Z_BAR + BUMP_H + 0.25; z0 = Z_H; t40 = math.tan(math.radians(40))
            n0, n1 = yc - 0.65, yc + 0.75
            cut = prof_x([(n0 - (zb - z0) / t40, z0 - 0.01), (n0, zb), (n1, zb), (n1 + (zb - z0), z0 - 0.01)], bx - 4, bx + 9)
            cut += prof_x([(fy0 - 0.01, z0 - 0.01), (fy0 + 1.0, z0 - 0.01), (fy0 - 0.01, z0 + 1.0)], bx - 4, bx + 9)
            cut += prof_x([(fy1 + 0.01, z0 - 0.01), (fy1 - 1.0, z0 - 0.01), (fy1 + 0.01, z0 + 1.0)], bx - 4, bx + 9)
            a -= cut & box(bx - 3.0, bx + 3.0, 0, 26, z0 - 1, z0 + 3)
            b -= box(bx + 3.0 - SLOT, bx + 3.0 + ARM_B + SLOT, 1.0, fy0, Z_H - 1, Z_H + 10)
            b -= box(bx - 3.0 - SLOT, bx + 3.0 + ARM_B + SLOT, fy0 - SLOT, fy1 + SLOT, Z_H - 1, Z_H + 10)
            b += a
        blocks.append(b)
    return bar, blocks


# ================================================================== build
def main():
    parts = {}
    print("holder ...", flush=True); parts["holder"] = holder()
    for s, n in ((-1, "L"), (1, "R")):
        parts[f"leg_{n}"] = leg(s)
    print("tray ...", flush=True); parts["tray"] = tray()
    bar, blocks = test_pieces()
    tests = {"test_bar": bar, **{f"test_c{c}": b for c, b in zip(("02", "03", "04"), blocks)}}
    dummies = {"switch": switch_dummy(), "screen": screen_dummy(), "jomaa": jomaa_dummy(), "cable": cable_straight(),
               **{f"cable_{d}": cable_l(d) for d in ("up", "down", "left", "right")}}
    geom = dict(C_RAIL=C_RAIL, Z_H=Z_H, Z_BAR=Z_BAR, Z_SW=Z_SW, Z_FACE=Z_FACE, Z_USB=Z_USB, TOP=TOP, SW_Y0=SW_Y0, SW_Y1=SW_Y1,
                D_H=D_H, W_H=W_H, X_TO=X_TO, XK=XK, XR=XR, DT=(DT_ROOT, DT_H, DT_ANG, round(DT_TOP, 2)), TRAVEL=TRAVEL,
                TRAY_Y=(TRAY_Y0, TRAY_Y1), KB_Y=(KB_Y0, KB_Y1), BAR=BAR, BUMP_Y=BUMP_Y, BUMP=(BUMP_W, BUMP_H, BUMP_TOP),
                X_TRK=X_TRK, ARM=(ARM_T, ARM_B, ARM_L), ARMS=ARMS, REL=REL, TAB_X=TAB_X, TAB_Y0=TAB_Y0, TAB_T=TAB_T,
                LEG_X=LEG_X, Y_HG=Y_HG, Z_HG=Z_HG, LEG_Y0=LEG_Y0, LEG_R=LEG_R, ROOF=ROOF, LOBE_R=LOBE_R,
                LOBE_TH=round(LOBE_TH, 2), CONE=CONE, STAND=STAND, POST_X=POST_X, XP=XP, BTN=BTN, CARD=CARD, VENT=VENT, KS=KS,
                USB_NOTCH=USB_NOTCH, KEY_REAR=KEY_REAR, printed=[], tests=[], dummies=[])
    for name, sh in {**parts, **tests, **dummies}.items():
        export_stl(sh, os.path.join(OUT, "asm", f"{name}.stl"), tolerance=0.02, angular_tolerance=0.15)
        (geom["printed"] if name in parts else geom["tests"] if name in tests else geom["dummies"]).append(name)
        bb = sh.bounding_box()
        print(f"{name:12s} vol {sh.volume/1000:8.1f} cm3  bbox {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f}", flush=True)
    for name, sh in {**parts, **tests}.items():
        export_step(sh, os.path.join(OUT, "step", f"{name}.step"))
    json.dump(geom, open(os.path.join(OUT, "geom.json"), "w"), indent=1)
    print("TRAVEL", TRAVEL, "STAND", STAND, "LOBE_TH", round(LOBE_TH, 1), "ARMS", ARMS)


if __name__ == "__main__":
    main()
