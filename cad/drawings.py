"""Draws all parts that you make yourself, from the STEP files in ../step/parts:

  python3 drawings.py      writes ../docs/drawings.pdf, ../docs/images/drawing-*.png and the cutting files ../cutting/*.dxf

Every dimension is measured in the CAD model. If an end of it does not lie on an edge or in the middle of a hole there, the script stops."""
import math
import os
import sys

import ezdxf
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.collections import LineCollection
from matplotlib.patches import Polygon
from OCP.Bnd import Bnd_Box
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Curve, BRepAdaptor_Surface
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepLib import BRepLib
from OCP.BRepTools import BRepTools_WireExplorer
from OCP.GCPnts import GCPnts_QuasiUniformDeflection
from OCP.GeomAbs import GeomAbs_Circle, GeomAbs_Cylinder, GeomAbs_Line, GeomAbs_Plane
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE, TopAbs_FORWARD, TopAbs_WIRE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS

TOP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
INK, THIN, FILL, MUTE = '#122a30', '#1f6673', '#e8742a', '#4b636a'
for f in font_manager.findSystemFonts():
    if 'barlow' in f.lower():
        font_manager.fontManager.addfont(f)
names = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams.update({'font.family': 'Barlow' if 'Barlow' in names else 'DejaVu Sans', 'pdf.fonttype': 42, 'svg.fonttype': 'none'})
BOLD = 'Barlow SemiBold' if 'Barlow SemiBold' in names else 'DejaVu Sans'
MM = 1 / 25.4


# ---------------------------------------------------------------------------------------------------- reading the model
def explore(shape, kind):
    e = TopExp_Explorer(shape, kind)
    while e.More():
        yield e.Current()
        e.Next()


class Part:
    def __init__(self, name):
        r = STEPControl_Reader()
        assert r.ReadFile(os.path.join(TOP, 'step', 'parts', name + '.step')) == 1, name
        r.TransferRoots()
        self.shape = r.OneShape()
        b = Bnd_Box()
        BRepBndLib.AddOptimal_s(self.shape, b, False, False)
        self.box = b.Get()
        self.points, self.round = [], []
        for e in explore(self.shape, TopAbs_EDGE):
            c = BRepAdaptor_Curve(TopoDS.Edge_s(e))
            for t in (c.FirstParameter(), c.LastParameter()):
                p = c.Value(t)
                self.points.append((p.X(), p.Y(), p.Z()))
        for f in explore(self.shape, TopAbs_FACE):
            s = BRepAdaptor_Surface(TopoDS.Face_s(f))
            if s.GetType() == GeomAbs_Cylinder:
                a, d = s.Cylinder().Axis().Location(), s.Cylinder().Axis().Direction()
                self.round.append(((a.X(), a.Y(), a.Z()), (d.X(), d.Y(), d.Z()), s.Cylinder().Radius()))


def lines_of(compound):
    out = []
    if compound is None or compound.IsNull():
        return out
    BRepLib.BuildCurves3d_s(compound)
    for e in explore(compound, TopAbs_EDGE):
        c = BRepAdaptor_Curve(TopoDS.Edge_s(e))
        q = GCPnts_QuasiUniformDeflection(c, 0.02)
        out.append(np.array([(q.Value(i).X(), q.Value(i).Y()) for i in range(1, q.NbPoints() + 1)]))
    return out


# ---------------------------------------------------------------------------------------------------- sheets
class Sheet:
    pages = []

    def __init__(self, key, title, facts, scale):
        self.key, self.fig = key, plt.figure(figsize=(297 * MM, 210 * MM), facecolor='white')
        self.ax = a = self.fig.add_axes([0, 0, 1, 1])
        a.set_xlim(0, 297), a.set_ylim(0, 210), a.axis('off')
        a.text(14, 196, title, fontsize=21, family=BOLD, color=INK, va='center')
        a.plot([14, 283], [187.5, 187.5], color=FILL, lw=1.6)
        for i, t in enumerate(facts):
            a.text(283, 200.5 - 5 * i, t, fontsize=10, color=MUTE, ha='right', va='center')
        a.text(14, 9, 'OpenBuild Stripe arm, release 1.0. All sizes in mm.' + (f' Scale {scale}.' if scale else ''), fontsize=9, color=MUTE, va='center')
        a.text(283, 9, '© 2026 obotx, CC BY-NC-SA 4.0', fontsize=9, color=MUTE, ha='right', va='center')
        Sheet.pages.append(self)

    def text(self, x, y, t, size=10.5, color=INK, **k):
        self.ax.text(x, y, t, fontsize=size, color=color, va=k.pop('va', 'top'), linespacing=1.45, **k)

    def table(self, x, y, head, rows, widths, step=6.0, size=10):
        for i, r in enumerate([head] + rows):
            cx = x
            for t, w in zip(r, widths):
                right = w < 0
                self.ax.text(cx + abs(w) - 2 if right else cx, y - i * step, t, fontsize=size, color=MUTE if not i else INK, ha='right' if right else 'left', va='center')
                cx += abs(w)
            self.ax.plot([x, x + sum(map(abs, widths))], [y - (i + .5) * step] * 2, color='#c9d4d6', lw=.6)
        return y - len(rows) * step

    def view(self, part, look, right, at, s, title='', hidden=False, fill=True):
        """look: direction from the part to the eye, right: direction that points right on the sheet, at: place of the model's zero point."""
        return View(self, part, look, right, at, s, title, hidden, fill)

    def save(self):
        self.fig.savefig(os.path.join(TOP, 'docs', 'images', f'drawing-{self.key}.png'), dpi=190)


class View:
    def __init__(self, sheet, part, look, right, at, s, title, hidden, fill):
        self.sheet, self.ax, self.part, self.at, self.s = sheet, sheet.ax, part, at, s
        self.look, self.r = np.array(look, float), np.array(right, float)
        self.u = np.cross(self.look, self.r)
        algo = HLRBRep_Algo()
        algo.Add(part.shape)
        algo.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*look), gp_Dir(*right))))
        algo.Update()
        algo.Hide()
        h = HLRBRep_HLRToShape(algo)
        seen = lines_of(h.VCompound()) + lines_of(h.OutLineVCompound())
        behind = lines_of(h.HCompound()) + lines_of(h.OutLineHCompound()) if hidden else []
        self.lines = seen
        if fill:
            self.shade(seen)
        self.ax.add_collection(LineCollection([self.sheet_points(p) for p in behind], colors=MUTE, linewidths=.55, linestyles=(0, (4, 3))))
        self.ax.add_collection(LineCollection([self.sheet_points(p) for p in seen], colors=INK, linewidths=1.05, capstyle='round'))
        self.known = [self.flat(p) for p in part.points] + [self.flat(p) for p, d, r in part.round if abs(abs(np.dot(d, self.look)) - 1) < 1e-6]
        x0, y0, z0, x1, y1, z1 = part.box
        c = np.array([self.flat((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])
        self.lo, self.hi = c.min(0), c.max(0)
        if title:
            m = self.p((self.lo[0] + self.hi[0]) / 2, 0)[0]
            self.ax.text(m, self.p(0, self.hi[1])[1] + 5, title, fontsize=10.5, family=BOLD, color=INK, ha='center', va='bottom')

    def flat(self, p):
        return float(np.dot(p, self.r)), float(np.dot(p, self.u))

    def p(self, u, v):
        return self.at[0] + u * self.s, self.at[1] + v * self.s

    def sheet_points(self, a):
        return a * self.s + np.array(self.at)

    def shade(self, lines):
        """Light tint over the face of the part."""
        from shapely import get_parts, polygonize, unary_union
        from shapely.geometry import LineString
        net = unary_union([LineString(np.round(p, 3)) for p in lines if len(p) > 1])
        holes = [self.flat(q) + (r,) for q, d, r in self.part.round if abs(abs(np.dot(d, self.look)) - 1) < 1e-6]
        for g in get_parts(polygonize([net])):
            c = g.representative_point()
            inside = any(math.hypot(c.x - x, c.y - y) < r - .01 and g.area < math.pi * r * r * 1.02 for x, y, r in holes) and self.through(c)
            if not inside and not self.through(c):
                self.ax.add_patch(Polygon(self.sheet_points(np.array(g.exterior.coords)), closed=True, facecolor=FILL, alpha=.13, edgecolor='none', zorder=0))
                for i in g.interiors:
                    self.ax.add_patch(Polygon(self.sheet_points(np.array(i.coords)), closed=True, facecolor='white', edgecolor='none', zorder=.1))

    def through(self, c):
        """Can one look through the part at this place?"""
        from OCP.BRepIntCurveSurface import BRepIntCurveSurface_Inter
        from OCP.gp import gp_Lin
        q = self.r * c.x + self.u * c.y - self.look * 1000
        k = BRepIntCurveSurface_Inter()
        k.Init(self.part.shape, gp_Lin(gp_Pnt(*map(float, q)), gp_Dir(*map(float, self.look))), 1e-6)
        return not k.More()

    def _check(self, u=None, v=None):
        ok = [k for k in self.known if (u is None or abs(k[0] - u) < .02) and (v is None or abs(k[1] - v) < .02)]
        ends = [e for e, a in ((u, 0), (v, 1)) if e is not None and min(abs(e - self.lo[a]), abs(e - self.hi[a])) < .02]
        assert ok or ends, f'{self.sheet.key}: nothing at {u}, {v}'

    @staticmethod
    def say(v):
        return f'{v:.2f}'.rstrip('0').rstrip('.')

    def _line(self, a, b, text, turn):
        ax, (x0, y0), (x1, y1) = self.ax, a, b
        L = math.hypot(x1 - x0, y1 - y0)
        d = np.array([x1 - x0, y1 - y0]) / L
        n = np.array([-d[1], d[0]])
        small = L < 9
        if small:                                       # arrows from outside
            for q, w in ((np.array(a), 1), (np.array(b), -1)):
                ax.plot(*zip(q, q - w * d * 5), color=THIN, lw=.6)
                ax.add_patch(Polygon([q, q - w * d * 2.2 + n * .55, q - w * d * 2.2 - n * .55], color=THIN, lw=0))
        else:
            ax.plot([x0, x1], [y0, y1], color=THIN, lw=.6)
            for q, w in ((np.array(a), 1), (np.array(b), -1)):
                ax.add_patch(Polygon([q, q + w * d * 2.4 + n * .55, q + w * d * 2.4 - n * .55], color=THIN, lw=0))
        return small, n

    def dim_h(self, u0, u1, y, v0=None, v1=None, text=None, side=0):
        """Horizontal size between two places u. y: height on the sheet over the zero point of the view, in mm."""
        self._check(u0, v0), self._check(u1, v1)
        x0, x1, h = self.p(u0, 0)[0], self.p(u1, 0)[0], self.at[1] + y
        for x, v in ((x0, v0), (x1, v1)):
            e = self.p(0, v if v is not None else (self.hi[1] if y > 0 else self.lo[1]))[1]
            g = 1.2 if h > e else -1.2
            self.ax.plot([x, x], [e + g, h + g], color=THIN, lw=.45)
        small, _ = self._line((min(x0, x1), h), (max(x0, x1), h), text, 0)
        t = text or self.say(abs(u1 - u0))
        x = (x0 + x1) / 2 if not small else (max(x0, x1) + 6 if side >= 0 else min(x0, x1) - 6)
        self.ax.text(x, h + (1.1 if not small else 0), t, fontsize=10, color=INK, ha='center' if not small else ('left' if side >= 0 else 'right'), va='bottom' if not small else 'center')

    def dim_v(self, v0, v1, x, u0=None, u1=None, text=None, side=0):
        self._check(u0, v0), self._check(u1, v1)
        y0, y1, h = self.p(0, v0)[1], self.p(0, v1)[1], self.at[0] + x
        for y, u in ((y0, u0), (y1, u1)):
            e = self.p(u if u is not None else (self.hi[0] if x > 0 else self.lo[0]), 0)[0]
            g = 1.2 if h > e else -1.2
            self.ax.plot([e + g, h + g], [y, y], color=THIN, lw=.45)
        small, _ = self._line((h, min(y0, y1)), (h, max(y0, y1)), text, 90)
        t = text or self.say(abs(v1 - v0))
        y = (y0 + y1) / 2 if not small else (max(y0, y1) + 6 if side >= 0 else min(y0, y1) - 6)
        self.ax.text(h - (1.1 if not small else 0), y, t, fontsize=10, color=INK, rotation=90, ha='right' if not small else 'center', va='center' if not small else ('bottom' if side >= 0 else 'top'))

    def note(self, u, v, text, dx, dy, dot=False):
        """Text with a line to a place on the part. dx, dy: from there to the text, mm on the sheet."""
        x, y = self.p(u, v)
        X, Y = x + dx, y + dy
        w = 4 if dx >= 0 else -4
        self.ax.plot([x, X, X + w], [y, Y, Y], color=THIN, lw=.6, solid_joinstyle='round')
        if dot:
            self.ax.plot([x], [y], 'o', color=THIN, ms=2.4)
        else:
            L = math.hypot(dx, dy)
            d, n = np.array([dx, dy]) / L, np.array([-dy, dx]) / L
            q = np.array([x, y])
            self.ax.add_patch(Polygon([q, q + d * 2.4 + n * .55, q + d * 2.4 - n * .55], color=THIN, lw=0))
        self.ax.text(X + w * 1.3, Y, text, fontsize=10, color=INK, ha='left' if dx >= 0 else 'right', va='center', linespacing=1.3)

    def edge(self, u, v, r, angle):
        """Point on the rim of a hole, for notes."""
        self._check(u, v)
        a = math.radians(angle)
        return u + r * math.cos(a), v + r * math.sin(a)

    def cross(self, *places, r=4, hole=True):
        for u, v in places:
            if hole:
                self._check(u, v)
            x, y = self.p(u, v)
            self.ax.plot([x - r, x + r], [y, y], color=THIN, lw=.45, dashes=(8, 2, 2, 2))
            self.ax.plot([x, x], [y - r, y + r], color=THIN, lw=.45, dashes=(8, 2, 2, 2))


# ---------------------------------------------------------------------------------------------------- cutting files
def dxf(name, entities, bends=()):
    d = ezdxf.new('R2010', setup=True)
    d.units = ezdxf.units.MM
    d.layers.add('CUT', color=7)
    d.layers.add('BEND', color=1, linetype='DASHED')
    m = d.modelspace()
    for e in entities:
        k = {'layer': 'CUT'}
        if e[0] == 'line':
            m.add_line(e[1], e[2], dxfattribs=k)
        elif e[0] == 'circle':
            m.add_circle(e[1], e[2], dxfattribs=k)
        else:
            m.add_arc(e[1], e[2], e[3], e[4], dxfattribs=k)
    for a, b in bends:
        m.add_line(a, b, dxfattribs={'layer': 'BEND'})
    os.makedirs(os.path.join(TOP, 'cutting'), exist_ok=True)
    d.saveas(os.path.join(TOP, 'cutting', name + '.dxf'))
    print('cutting/' + name + '.dxf', len(entities), 'lines, arcs and circles')


def outline(part, z):
    """Lines, arcs and circles round the flat face at height z."""
    best = None
    for f in explore(part.shape, TopAbs_FACE):
        s = BRepAdaptor_Surface(TopoDS.Face_s(f))
        if s.GetType() == GeomAbs_Plane and abs(abs(s.Plane().Axis().Direction().Z()) - 1) < 1e-6 and abs(s.Plane().Location().Z() - z) < 1e-6:
            b = Bnd_Box()
            BRepBndLib.Add_s(f, b)
            q = b.Get()
            if best is None or (q[3] - q[0]) * (q[4] - q[1]) > best[0]:
                best = ((q[3] - q[0]) * (q[4] - q[1]), f)
    out = []
    for e in explore(best[1], TopAbs_EDGE):
        c = BRepAdaptor_Curve(TopoDS.Edge_s(e))
        a, b = c.Value(c.FirstParameter()), c.Value(c.LastParameter())
        a, b = (a.X(), a.Y()), (b.X(), b.Y())
        if c.GetType() == GeomAbs_Line:
            out.append(('line', a, b))
        elif c.GetType() == GeomAbs_Circle:
            q, r = c.Circle().Location(), c.Circle().Radius()
            m = c.Value((c.FirstParameter() + c.LastParameter()) / 2)
            if math.dist(a, b) < 1e-6:
                out.append(('circle', (q.X(), q.Y()), r))
            else:
                w = [math.degrees(math.atan2(p[1] - q.Y(), p[0] - q.X())) % 360 for p in (a, b, (m.X(), m.Y()))]
                out.append(('arc', (q.X(), q.Y()), r, w[0], w[1]) if (w[2] - w[0]) % 360 < (w[1] - w[0]) % 360 else ('arc', (q.X(), q.Y()), r, w[1], w[0]))
        else:
            raise SystemExit('unexpected curve')
    return out


def main():
    from sheets import draw_all
    os.makedirs(os.path.join(TOP, 'docs', 'images'), exist_ok=True)
    draw_all(sys.modules[__name__])
    with PdfPages(os.path.join(TOP, 'docs', 'drawings.pdf')) as pdf:
        info = pdf.infodict()
        info['Title'], info['Author'] = 'OpenBuild Stripe arm 1.0: drawings', 'obotx'
        for s in Sheet.pages:
            pdf.savefig(s.fig)
            if s.key:
                s.save()
    print('docs/drawings.pdf', len(Sheet.pages), 'pages')


if __name__ == '__main__':
    main()
