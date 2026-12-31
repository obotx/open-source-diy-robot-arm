"""What stands on every drawing. Used by drawings.py."""
import math

UP, DOWN, X, Y, Z = (0, 0, 1), (0, 0, -1), (1, 0, 0), (0, 1, 0), (0, 0, 1)
neg = lambda d: tuple(-v for v in d)
f1 = lambda v: f'{v:.1f}'.replace('-0.0', '0.0').replace('-', '−')


def draw_all(D):
    P, S = D.Part, D.Sheet
    fixed_wheel(D, P('fixed_wheel'), S)
    turning_plate(D, P('turning_plate'), S)
    head_plate(D, P('head_plate'), S)
    motor_plate(D, P('motor_plate'), S)
    profiles(D, P('base_leg'), P('column'), S)
    sleeves(D, P('foot_sleeve'), P('drive_sleeve'), P('claw_sleeve'), S)
    foot_angle(D, P('foot_angle'), S)
    small_plate(D, P('small_plate'), S)
    base, lid = P('box_base'), P('box_lid')
    box_base(D, base, S)
    box_lid(D, lid, S)
    templates(D, base, lid, S)


def fixed_wheel(D, p, S):
    s = S('fixed_wheel', 'Fixed wheel', ['1 piece', 'Steel S235, 10 mm thick', 'Laser cut: cutting/fixed_wheel.dxf'], '1 : 1.6')
    v = s.view(p, UP, X, (98, 100), 1 / 1.6)
    inner = [(round(60 * math.cos(a) + 10 * math.sin(a), 3), round(60 * math.sin(a) - 10 * math.cos(a), 3)) for a in map(math.radians, (45, 135, 225, 315))]
    outer = [(round(98 * math.cos(a) - 10 * math.sin(a), 3), round(98 * math.sin(a) + 10 * math.cos(a), 3)) for a in map(math.radians, (45, 135, 225, 315))]
    ring = [(93.75, 0), (0, 93.75), (-93.75, 0), (0, -93.75)]
    stops = [(105 * math.cos(math.radians(a)), 105 * math.sin(math.radians(a))) for a in (105, 172.8)]
    v.cross((0, 0), r=78)
    v.cross(*inner, *outer, *ring, *stops, r=3.6)
    v.dim_h(-110, 110, -78, text='Ø 220')
    v.note(*v.edge(0, 0, 20, 200), 'Ø 40', -34, -22)
    v.note(*v.edge(*outer[0], 5.2, 40), 'A', 14, 12)
    v.note(*v.edge(*inner[0], 5.2, 60), 'A', 46, 26)
    v.note(*v.edge(*ring[0], 2.2, 0), 'B', 16, 6)
    v.note(*v.edge(*stops[0], 2.65, 110), 'C', -14, 12)
    v.note(*v.edge(*stops[1], 2.65, 175), 'C', -9, 16)
    a = math.radians(-50)
    v.note(112 * math.cos(a) * .98, 112 * math.sin(a) * .98, 'Slot for both belt ends:\n2.6 wide, Ø 5.5 at its end,\nmiddle of that 99 from the centre, at −50°', 17, -10)
    v.note(-55, -18.5, 'Two slots 6 × 2.4\nfor the cable tie', -20, -52)
    y = s.table(196, 172, ['', 'Hole', 'x', 'y'], [['A', 'Ø 5.3, countersunk 90° to Ø 10.4', f1(x), f1(q)] for x, q in sorted(inner + outer, key=lambda t: -t[1])] + [['B', 'Ø 4.4, for the ring', f1(x), f1(q)] for x, q in ring] + [['C', 'Ø 5.3, for the stop screws', f1(x), f1(q)] for x, q in stops], [7, 52, -14, -14], step=5.6, size=9.6)
    s.text(196, y - 8, 'x and y from the middle. The countersinks lie\non the side that you see here.\nMeasure your turntable ring before you order:\nholes B must match its outer half.', 10)
    D.dxf('fixed_wheel', D.outline(p, 0))


def turning_plate(D, p, S):
    s = S('turning_plate', 'Turning plate', ['1 piece', 'Aluminium 5754 or 6082, 8 mm thick', 'Laser cut: cutting/turning_plate.dxf'], '1 : 1.8')
    k = 1 / 1.8
    v = s.view(p, UP, X, (95, 97), k)
    cx, cy = 45.5, 38.7
    ang = [(q * (cx + e * 29.5), q * (cy + g * 11)) for q in (1, -1) for e in (1, -1) for g in (1, -1)]
    box = [(53.5, -68), (53.5, -81), (-46.5, -68), (-46.5, -81)]
    ring = [(81, 0), (0, 81), (-81, 0), (0, -81)]
    stop = (105 * math.cos(math.radians(318.9)), 105 * math.sin(math.radians(318.9)))
    v.cross((0, 0), r=76)
    v.cross(*ang, *box, *ring, (46.9, 81.2), stop, r=3.2)
    v.dim_h(-133, 133, -79, text='Ø 266')
    v.note(*v.edge(0, 0, 20, 290), 'Ø 40', 6, -14)
    v.note(*v.edge(*ang[0], 2.1, 0), 'T', 24, 6)
    v.note(*v.edge(*box[0], 2.1, -20), 'T', 30, -11)
    v.note(*v.edge(*ring[0], 2.2, 0), 'R', 34, -7)
    v.note(*v.edge(46.9, 81.2, 5.5, 40), 'Ø 11', 24, 12)
    v.note(*v.edge(*stop, 2.65, -10), 'Ø 5.3', 14, 5)
    v.note(cx + 9, cy + 9, 'S', 30, 25, dot=True)
    v.note(-cx - 9, -cy + 9, 'S', -42, 22, dot=True)
    a = math.radians(130)
    v.note(120 * math.cos(a), 120 * math.sin(a) - 4, 'Motor, see right', -14, 13, dot=True)
    rows = [['T', 'M5 thread, cut Ø 4.2', f1(x), f1(q)] for x, q in ang + box] + [['R', 'Ø 4.4, for the ring', f1(x), f1(q)] for x, q in ring] + [['', 'Ø 11, to reach the ring below', '46.9', '81.2'], ['', 'Ø 5.3, stop screw', f1(stop[0]), f1(stop[1])], ['S', '25.3 × 25.3, corners R 1', '45.5', '38.7'], ['S', '25.3 × 25.3, corners R 1', '−45.5', '−38.7']]
    y = s.table(192, 178, ['', 'Hole', 'x', 'y'], rows, [7, 48, -15, -15], step=4.9, size=9.2)
    # the motor place, turned so that the way of the slots lies level
    q = 14, 121
    s.text(192, y - 6, 'Motor place: middle at 126 from the centre, at 130°.\nSlot 23 wide for the motor collar and four slots 3.4 wide\non a 31 × 31 square. All five allow 3 mm of travel each way\nto tighten the belt. The corner sticks out 62 × 58, R 8.\nSeen from above, x points along the arm, y to the left.\nMeasure your ring first: holes R must match its inner half.', 9.2)
    D.dxf('turning_plate', D.outline(p, 0))


def head_plate(D, p, S):
    s = S('head_plate', 'Head plate', ['1 piece', 'Steel S235, 4 mm thick, two bends', 'Laser cut: cutting/head_plate.dxf, step/parts/head_plate.step'], '1 : 1.5, flat shape 1 : 2.5')
    k = 1 / 1.5
    v = s.view(p, UP, X, (66, 141), k, 'From above')
    v.cross((0, 0), r=4, hole=False)
    v.cross((-20, 0), (20, 0), r=4)
    v.dim_h(-62, 62, -42)
    v.dim_v(-51.2, 51.2, -49)
    v.dim_v(26.2, 51.2, 49, u0=62, u1=62)
    v.dim_h(-20, 20, 13, 0, 0)
    v.note(*v.edge(20, 0, 2.65, -45), '2 × Ø 5.3', 32, -14)
    w = s.view(p, neg(Y), X, (66, 82), k, '')
    w.dim_v(-72, 4, -49)
    w.dim_v(0, 4, 49, side=1)
    w.note(58.9, 2.9, 'Inside R 4', 7, -15)
    q = s.view(p, X, Y, (182, 82), k, 'From the right')
    cy = 38.7
    q.cross((cy, -52), (cy, -66), r=3.4)
    q.dim_v(-52, 4, 42, u0=cy)
    q.dim_v(-66, 4, 50, u0=cy)
    q.dim_h(-cy, cy, -54, v0=-66, v1=-66)
    q.note(*q.edge(cy, -66, 2.65, 215), '2 × Ø 5.3\nin each flap', -9, 12)
    # flat shape
    T, R, K = 4.0, 4.0, 0.44
    ox, bend, flap = 62.0, math.pi / 2 * (R + K * T), 68.0
    e = ox - (R + T) + bend + flap
    pts = [(e, cy - 12.5, 3), (e, cy + 12.5, 3), (0, cy + 12.5, 12), (-20, 36, 12), (-36, 36, 10), (-36, 12.5 - cy, 8), (-e, 12.5 - cy, 3), (-e, -cy - 12.5, 3), (0, -cy - 12.5, 12), (20, -36, 12), (36, -36, 10), (36, cy - 12.5, 8)]
    ents, area = rounded(pts)
    t = ox - (R + T) + bend - T                          # place in the flat shape of a point at height 0 on the flap
    holes = [(20, 0), (-20, 0)] + [(g * (t + h), g * cy) for g in (1, -1) for h in (52, 66)]
    ents += [('circle', h, 2.65) for h in holes]
    fold = [((g * (ox - (R + T) + b), g * (cy - 12.5)), (g * (ox - (R + T) + b), g * (cy + 12.5))) for g in (1, -1) for b in (0, bend)]
    D.dxf('head_plate', ents, [((g * (ox - (R + T) + bend / 2), g * (cy - 12.5)), (g * (ox - (R + T) + bend / 2), g * (cy + 12.5))) for g in (1, -1)])
    flat_view(D, s, ents, fold, (222, 146), 1 / 2.5)
    s.text(222, 177, 'Flat shape', 10.5, family=D.BOLD, ha='center')
    s.text(222, 121, f'{2 * e:.1f} × 102.4, worked out with K = 0.44.\nThe red lines are the ends of the bends.\nLet the shop use its own bend allowance: send the\nSTEP file along. Outside sizes of the bent part count.', 9.4, ha='center')
    s.text(239, 78, 'Both flaps point down.\nThe part looks the same\nwhen you turn it round\nby 180°.', 9.4)


def rounded(pts):
    """Lines and arcs of a polygon with rounded corners: [(x, y, radius)]"""
    out, ends, n = [], [], len(pts)
    for i, (x, y, r) in enumerate(pts):
        (ax, ay, _), (bx, by, _) = pts[i - 1], pts[(i + 1) % n]
        u, v = (ax - x, ay - y), (bx - x, by - y)
        lu, lv = math.hypot(*u), math.hypot(*v)
        u, v = (u[0] / lu, u[1] / lu), (v[0] / lv, v[1] / lv)
        half = math.acos(max(-1, min(1, u[0] * v[0] + u[1] * v[1]))) / 2
        d = r / math.tan(half)
        a, b = (x + u[0] * d, y + u[1] * d), (x + v[0] * d, y + v[1] * d)
        m = (u[0] + v[0], u[1] + v[1])
        L = math.hypot(*m)
        c = (x + m[0] / L * r / math.sin(half), y + m[1] / L * r / math.sin(half))
        w0, w1 = (math.degrees(math.atan2(q[1] - c[1], q[0] - c[0])) for q in (a, b))
        left = u[0] * v[1] - u[1] * v[0]
        out.append(('arc', c, r, *((w0, w1) if left < 0 else (w1, w0))))
        ends.append((a, b))
    for i in range(n):
        out.append(('line', ends[i][1], ends[(i + 1) % n][0]))
    return out, 0


def flat_view(D, s, ents, fold, at, k):
    import numpy as np
    for e in ents:
        if e[0] == 'line':
            q = np.array([e[1], e[2]])
        else:
            a0, a1 = (0, 360) if e[0] == 'circle' else (e[3], e[4] if e[4] > e[3] else e[4] + 360)
            t = np.radians(np.linspace(a0, a1, 40))
            q = np.c_[e[1][0] + e[2] * np.cos(t), e[1][1] + e[2] * np.sin(t)]
        s.ax.plot(q[:, 0] * k + at[0], q[:, 1] * k + at[1], color=D.INK, lw=.9)
    for a, b in fold:
        s.ax.plot([a[0] * k + at[0], b[0] * k + at[0]], [a[1] * k + at[1], b[1] * k + at[1]], color='#cc2f28', lw=.8, ls=(0, (4, 2)))


def motor_plate(D, p, S):
    s = S('motor_plate', 'Motor plate', ['3 pieces', 'Steel S235, 4 mm thick', 'Laser cut: cutting/motor_plate.dxf'], '1.8 : 1')
    v = s.view(p, UP, X, (112, 104), 1.8)
    m = [(x, y) for x in (-15.5, 15.5) for y in (-15.5, 15.5)]
    v.cross((0, 0), r=24)
    v.cross(*m, (28, 0), (42, 0), r=5)
    v.dim_h(-22, 50, -66)
    v.dim_h(-22, 0, -56, v1=0)
    v.dim_h(0, 22, -56, v0=0)
    v.dim_h(0, 28, 50, 0, 0)
    v.dim_h(28, 42, 50, 0, 0)
    v.dim_v(-22, 22, -58)
    v.dim_v(-15.5, 15.5, -48, u0=-15.5, u1=-15.5)
    v.dim_h(-15.5, 15.5, 58, 15.5, 15.5)
    v.dim_v(-12.75, 12.75, 104)
    v.note(*v.edge(0, 0, 11.25, 215), 'Ø 22.5', -44, -30)
    v.note(*v.edge(15.5, 15.5, 1.7, 50), '4 × Ø 3.4', 30, 39)
    v.note(*v.edge(42, 0, 2.65, -40), '2 × Ø 5.3', 26, -26)
    s.text(226, 160, 'Fits every NEMA 17 motor.\nOuter corners R 4.\n\nThe narrow end lies on a\ndrive sleeve and shares\nits two screws.', 10.5)
    D.dxf('motor_plate', D.outline(p, 0))


def profiles(D, leg, col, S):
    s = S('profiles', 'Profiles', ['4 legs, 2 columns, 1 arm', 'V-Slot profiles, silver', 'Saw square, take off the burrs'], '1 : 1')
    v = s.view(leg, UP, X, (22, 146), 1)
    s.text(22, 175, 'Base leg, V-Slot 20 × 40', 11, family=D.BOLD)
    v.cross((150, 0), r=6)
    v.dim_h(0, 170, -30)
    v.dim_h(150, 170, 27, v0=0)
    v.dim_v(-20, 20, 178)
    v.note(*v.edge(150, 0, 3.3, 120), 'Ø 6.6, right through', -14, 23)
    e = s.view(leg, X, Y, (240, 156), 1, 'Section')
    e.dim_v(-20, 0, 27)
    c = s.view(col, neg(Z), X, (240, 100), 1, 'Section')
    c.dim_h(-10, 10, -17)
    c.dim_v(-10, 10, 17)
    y = s.table(22, 100, ['Piece', 'Profile', 'Length', 'Pieces', 'From stock of 500 mm'],
                [['Base leg', 'V-Slot 20 × 40', '170', '4', '2 bars, two legs from each'], ['Column', 'V-Slot 20 × 20', '462', '2', '2 bars'], ['Arm', 'V-Slot 20 × 20', '350', '1', '1 bar']], [32, 40, -24, -22, -60], step=8, size=11)
    s.text(22, y - 11, 'Both columns must have the same length: saw them together, to 0.2 mm.\nThe ends of columns and arm need no holes and no threads.\nClamp the leg flat for drilling. The hole goes through the hollow middle, not through a slot.', 10.5)


def sleeves(D, foot, drive, claw, S):
    s = S('sleeves', 'Sleeves', ['2 foot sleeves, 3 drive sleeves, 1 claw sleeve', 'Aluminium square tube 25 × 25 × 2 mm', 'All six come from one bar of 500 mm'], '1.2 : 1')
    k = 1.2
    rows = [(foot, 'Foot sleeve, 2 pieces', 150), (drive, 'Drive sleeve, 3 pieces', 98), (claw, 'Claw sleeve, 1 piece', 46)]
    for p, name, y in rows:
        x0, x1 = p.box[0], p.box[3]
        a = s.view(p, UP, X, (30 - x0 * k, y), k)
        s.text(14, y + 26.5, name, 11, family=D.BOLD, va='center')
        a.dim_h(x0, x1, -21.5)
        b = s.view(p, DOWN, X, (160 - x0 * k, y), k)
        if p is foot:
            for v in (a, b):
                v.cross((-22, 0), (-8, 0), (9, 0), r=5)
            a.dim_h(x0, -22, 20, v1=0), a.dim_h(-22, -8, 20, 0, 0), a.dim_h(-8, 9, 20, 0, 0)
            a.note(*a.edge(-8, 0, 2.65, 300), '2 × Ø 5.3', 45, -10)
            a.note(*a.edge(9, 0, 2.55, 20), 'Ø 5.1', 22, 5)
            s.text(160 + 48 * k + 10, y + 7, 'Other side: the same.\nThe pin goes through the Ø 5.1.', 10)
        elif p is drive:
            a.cross((30, 0), (16, 0), r=5), a.cross((-12, 0), r=13)
            b.cross((30, 0), (16, 0), r=5)
            a.dim_h(30, x1, 20, v0=0), a.dim_h(16, 30, 20, 0, 0), a.dim_h(-12, 16, 20, 0, 0)
            a.note(*a.edge(16, 0, 2.65, 290), '2 × Ø 5.3', 42, -11)
            a.note(*a.edge(-12, 0, 9, 200), 'Ø 18', -13, -6)
            s.text(160 + 68 * k + 8, y + 7, 'Other side: only\nthe two Ø 5.3', 10)
        else:
            for v in (a, b):
                v.cross((-22, 0), (-8, 0), (9, 0), r=5)
            b.cross((24, 0), (34, 0), r=5)
            a.dim_h(x0, -22, 20, v1=0), a.dim_h(-22, -8, 20, 0, 0), a.dim_h(-8, 9, 20, 0, 0)
            a.note(*a.edge(-8, 0, 2.65, 290), '2 × Ø 5.3', 61, -12)
            a.note(*a.edge(9, 0, 2.6, 20), 'Ø 5.2', 40, 5)
            b.dim_h(9, 24, 20, 0, 0), b.dim_h(24, 34, 20, 0, 0)
            b.note(*b.edge(34, 0, 2.65, 300), '2 × Ø 5.3\nfor the claw', 13, -7)
            s.text(160 + 70 * k + 8, y + 13, 'Underside', 10)


def foot_angle(D, p, S):
    s = S('foot_angle', 'Foot angle', ['4 pieces', 'Steel angle 40 × 40 × 5 mm', 'All four come from one bar of 500 mm'], '1.6 : 1')
    k = 1.6
    a = s.view(p, neg(X), neg(Y), (64, 88), k, 'Side on the sleeve')
    a.cross((0, 19), (0, 33), r=5)
    a.dim_h(-18, 18, -13)
    a.dim_v(0, 19, 42, u1=0), a.dim_v(19, 33, 42, 0, 0)
    a.dim_v(0, 40, -40)
    a.note(*a.edge(0, 19, 2.65, 235), '2 × Ø 5.3', -5, -13)
    b = s.view(p, UP, X, (122, 120), k, 'Side on the turning plate, from above')
    b.cross((17, 11), (17, -11), r=5)
    b.dim_h(0, 17, -41, v1=-11), b.dim_h(0, 40, -50)
    b.dim_v(-11, 11, 76, 17, 17)
    b.note(*b.edge(17, -11, 2.75, -30), '2 × Ø 5.5', 30, -10)
    c = s.view(p, neg(Y), X, (212, 88), k, 'Shape')
    c.dim_v(0, 5, 69, side=1)
    c.dim_h(0, 5, 71, side=1)
    s.text(14, 48, 'Two angles hold each column. They also keep the pin of the roller in its place, so nothing may stick out on the side on the sleeve.\n'
                   'The length of 36 mm must not get longer: the carriage of the arm swings past.', 10.5)


def small_plate(D, p, S):
    s = S('small_plate', 'Small plate', ['4 pieces', 'Bought: Mini V gantry plate 50 × 50 × 6.35 mm', 'Mill the four pockets'], '2 : 1')
    v = s.view(p, UP, X, (108, 113), 2, '')
    w, c = [(-17, 15.75), (17, 15.75)], [(-17, -15.75), (17, -15.75)]
    t = [(-10, 0), (10, 0), (0, 15), (0, -15)]
    v.cross((0, 0), r=6), v.cross(*w, *c, r=14), v.cross(*t, r=5)
    v.dim_h(-25, 25, -68), v.dim_v(-25, 25, -74)
    v.dim_h(-17, 17, 60, 15.75, 15.75)
    v.dim_v(-15.75, 15.75, -60, -17, -17)
    v.dim_v(0, 15, 63, 0, 0)
    v.note(*v.edge(17, 15.75, 6, 30), 'Four pockets Ø 12, 2 deep,\nround the holes of the wheels', 32, 9)
    v.note(*v.edge(17, 15.75, 2.55, -20), '2 × Ø 5.1, plain spacers', 39, -4)
    v.note(*v.edge(17, -15.75, 3.6, 0), '2 × Ø 7.2, eccentric spacers', 36, -7)
    v.note(*v.edge(0, 0, 2.55, -30), 'Ø 5.1, pivot of the lift plates', 74, -13)
    v.note(*v.edge(0, 15, 2.1, 60), 'M5 thread, pivot of the arm plates', 66, 28)
    s.text(192, 68, 'You mill only the pockets. All holes are in\nthe plate when you buy it. Compare your plate\nwith this drawing first: the places of its holes\nare worked out here, not measured.\n\nClamp the plate flat on a board and use a\nflat 12 mm cutter in the drill press, slowly.\nThe screw heads must not stick out, because\ntwo plates turn face to face, 1 mm apart.', 10)


A, B_ = -77.0, 77.0
H0, DEEP = -42.325, 27.05


def box_views(D, s, p, k, at, names=True):
    """The five drilled walls of the box, each seen from outside. A is the end on the left when you look at the lid."""
    t = (lambda x: x) if names else (lambda x: '')
    back = s.view(p, DOWN, neg(X), at['back'], k, t('Back wall'))
    low = s.view(p, neg(Y), X, at['low'], k, t('Lower wall'))
    top = s.view(p, Y, X, at['top'], k, t('Upper wall'))
    # through the notch one would see the holes below: leave them out
    q = [top.p(A + 13, -DEEP), top.p(A + 53, -DEEP), top.p(A + 53, -DEEP + 12), top.p(A + 13, -DEEP + 12)]
    s.ax.add_patch(D.Polygon(q, closed=True, facecolor='white', edgecolor='none', zorder=3))
    s.ax.plot(*zip(q[1], q[2], q[3], q[0]), color=D.INK, lw=1.05, zorder=4)
    s.ax.plot(*zip(q[0], q[1]), color='white', lw=2, zorder=3.5)
    a = s.view(p, neg(X), Z, at['a'], k, t('End A'))
    b = s.view(p, X, neg(Z), at['b'], k, t('End B'))
    back.cross(*[(-(A + x), H0 + y) for x in (20.5, 78.5) for y in (15, 64)], r=4)
    low.cross(*[(A + x, z) for x in (27, 127) for z in (8, 21)], r=4), low.cross((A + 40.5, 15), (A + 109.5, 15), r=6.5)
    a.cross(*[(13.5, H0 + h) for h in range(17, 68, 10)], r=4)
    b.cross(*[(-z, H0 + h) for z in (8.5, 18.5) for h in (52.5, 61, 69.5)], r=4)
    return back, low, top, a, b


def box_base(D, p, S):
    s = S('box_base', 'Electronics box', ['1 piece', 'Bought: Kradex Z78, 154 × 84.65 × 42.25 mm', 'Drill as shown, every wall seen from outside'], '1 : 1.4')
    k = 1 / 1.4
    back, low, top, a, b = box_views(D, s, p, k, dict(back=(96, 134), low=(96, 47), top=(222, 84), a=(184, 136), b=(264, 136)))
    back.dim_h(-A, -(A + 20.5), -37, v1=H0 + 15), back.dim_h(-(A + 20.5), -(A + 78.5), -37, H0 + 15, H0 + 15)
    back.dim_v(H0, H0 + 15, -68, u1=-(A + 78.5)), back.dim_v(H0 + 15, H0 + 64, -68, -(A + 78.5), -(A + 78.5))
    back.note(*back.edge(-(A + 78.5), H0 + 15, 1.35, 40), '4 × Ø 2.7', 12, 14)
    low.dim_h(A, A + 27, -8.5, v1=8), low.dim_h(A, A + 40.5, -14.5, v1=15), low.dim_h(A + 40.5, A + 109.5, -14.5, 15, 15), low.dim_h(A + 109.5, A + 127, -14.5, 15, 8)
    low.dim_v(0, 21, -62, u1=A + 27), low.dim_v(0, 8, 61, u1=A + 127, side=-1), low.dim_v(0, 15, 68, u1=A + 109.5)
    low.note(*low.edge(A + 127, 21, 2.65, 60), '4 × Ø 5.3', 7, 8), low.note(*low.edge(A + 109.5, 15, 5, 70), '2 × Ø 10', 3, 17)
    top.dim_h(A, A + 13, -27), top.dim_h(A + 13, A + 53, -27)
    top.dim_v(-DEEP + 12, -DEEP, 60, u0=A + 53, side=-1)
    a.dim_v(H0, H0 + 17, 28, u1=13.5), a.dim_v(H0 + 17, H0 + 67, 28, 13.5, 13.5, text='5 × 10 = 50')
    a.dim_h(0, 13.5, -37, v1=H0 + 17)
    a.note(*a.edge(13.5, H0 + 67, 3, 60), '6 × Ø 6', 14, 11)
    b.dim_v(H0, H0 + 52.5, 6, u1=-8.5), b.dim_v(H0 + 52.5, H0 + 61, 6, -8.5, -8.5, text='2 × 8.5', side=1)
    b.dim_h(0, -8.5, -37, v1=H0 + 52.5, side=1), b.dim_h(-8.5, -18.5, -43, H0 + 52.5, H0 + 52.5, side=-1)
    b.note(*b.edge(-18.5, H0 + 52.5, 3, 215), '6 × Ø 6', -9, -9)
    s.text(164, 47, 'A is the end on the left when you look at the lid.\nDrill the Ø 2.7 to 5.3 from outside, with wood behind the wall.\nUse a step drill for the Ø 10. The notch in the upper wall lets all\ncables in from above: two saw cuts from the rim, 12 deep, then\nsnap the piece off and file it smooth. The last pages of\ndrawings.pdf are templates in full size.', 9.4)


def box_lid(D, p, S):
    s = S('box_lid', 'Lid of the electronics box', ['1 piece, comes with the box', 'Seen from outside'], '1.25 : 1')
    v = s.view(p, UP, X, (118, 108), 1.25)
    fan = (A + 49.5, H0 + 54.5)
    screws, pi = [(A + x, H0 + y) for x in (33.5, 65.5) for y in (38.5, 70.5)], [(A + x, H0 + y) for x in (79, 137) for y in (51, 74)]
    v.cross(fan, r=26), v.cross(*screws, *pi, r=4)
    v.dim_h(A, A + 33.5, 62, v1=H0 + 70.5), v.dim_h(A + 33.5, A + 65.5, 62, H0 + 70.5, H0 + 70.5)
    v.dim_h(A, fan[0], -61, v1=fan[1]), v.dim_h(A, A + 79, -68, v1=H0 + 51), v.dim_h(A + 79, A + 137, -68, H0 + 51, H0 + 51)
    v.dim_v(H0, H0 + 38.5, -101, u1=A + 33.5), v.dim_v(H0 + 38.5, H0 + 70.5, -101, A + 33.5, A + 33.5)
    v.dim_v(H0, H0 + 51, 103, u1=A + 137), v.dim_v(H0 + 51, H0 + 74, 103, A + 137, A + 137), v.dim_v(H0, fan[1], 112, u1=fan[0])
    v.note(*v.edge(A + 65.5, H0 + 70.5, 1.7, 40), '4 × Ø 3.4, fan', 14, 27)
    v.note(*v.edge(A + 137, H0 + 74, 1.35, 60), '4 × Ø 2.7, Raspberry Pi', 8, 20)
    v.note(fan[0] + 13, fan[1] - 11, '19 × Ø 6 for the air', 40, -32, dot=True)
    s.text(236, 160, 'Air holes: one in the middle,\n6 on a circle Ø 16, the first\nat 0°, and 12 on a circle\nØ 31, the first at 15°.\n\nA template in full size is at\nthe end of drawings.pdf.', 10)


def templates(D, base, lid, S):
    s = S('', 'Templates for the box, full size', ['Print at 100 %, not "fit to page"', 'Cut out, tape on, mark all centres with a punch'], '1 : 1')
    back, low, top, a, b = box_views(D, s, base, 1, dict(back=(92, 139), low=(92, 58), top=(92, 50), a=(186, 139), b=(256, 139)), False)
    for v, u, w, t in ((back, 50, 0, 'Back wall. End A is on the right'), (low, 60, 13.5, 'Lower wall, A on the left'), (top, 40, -18, 'Upper wall, A on the left')):
        x, y = v.p(-u if v is not back else -40, w)
        s.text(x if v is back else v.p(-10, 0)[0], y, t, 10, va='center')
    s.text(a.p(6, 0)[0] - 1, a.p(0, 0)[1], 'End A, back on this side', 9.5, rotation=90, va='center', ha='center')
    s.text(b.p(-3.5, 0)[0], b.p(0, -14)[1], 'End B, back on this side', 9.5, rotation=90, va='center', ha='center')
    control(s, 186, 60)
    s = S('', 'Template for the lid, full size', ['Print at 100 %, not "fit to page"', 'Seen from outside, end A on the left'], '1 : 1')
    v = s.view(lid, UP, X, (110, 120), 1)
    v.cross((A + 49.5, H0 + 54.5), *[(A + 49.5 + r * math.cos(math.radians(o + 360 / n * i)), H0 + 54.5 + r * math.sin(math.radians(o + 360 / n * i))) for r, n, o in ((8, 6, 0), (15.5, 12, 15)) for i in range(n)], r=2.5)
    v.cross(*[(A + x, H0 + y) for x in (33.5, 65.5) for y in (38.5, 70.5)], *[(A + x, H0 + y) for x in (79, 137) for y in (51, 74)], r=4)
    s.text(60, 88, '19 × Ø 6, 4 × Ø 3.4, 4 × Ø 2.7', 10)
    control(s, 206, 100)


def control(s, x, y):
    s.ax.plot([x, x + 50], [y, y], color='#122a30', lw=1)
    for q in (x, x + 50):
        s.ax.plot([q, q], [y - 2, y + 2], color='#122a30', lw=1)
    s.text(x + 25, y - 3, 'This line must be 50 mm long', 9.5, ha='center')
