"""Reads ../step/openbuild_stripe_arm.step: the parts with names and colours, and where each one sits in its moving group."""
import os

from OCP.BRep import BRep_Tool
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.Quantity import Quantity_Color, Quantity_TypeOfColor
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_Label, TDF_LabelSequence
from OCP.TDocStd import TDocStd_Document
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS
from OCP.XCAFApp import XCAFApp_Application
from OCP.XCAFDoc import XCAFDoc_ColorType, XCAFDoc_DocumentTool

ARM = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'step', 'openbuild_stripe_arm.step')


def _name(label):
    n = TDataStd_Name()
    return n.Get().ToExtString() if label.FindAttribute(TDataStd_Name.GetID_s(), n) else ''


def _rows(loc):
    """Position as 12 numbers: three rows of a 3 x 4 matrix, in mm."""
    t = loc.Transformation()
    return [t.Value(r, c) for r in (1, 2, 3) for c in (1, 2, 3, 4)]


class Part:
    """One shape of the arm, used once or several times."""

    def __init__(self, name, color, shape, own):
        self.name, self.color, self.shape, self.own = name, color, shape, own      # own: [(face, colour)]

    def color_of(self, face):
        for f, c in self.own:
            if f.IsSame(face):
                return c
        return self.color

    def faces(self):
        ex = TopExp_Explorer(self.shape, TopAbs_FACE)
        while ex.More():
            yield TopoDS.Face_s(ex.Current())
            ex.Next()

    def mesh(self, deviation=0.15, angle=0.35):
        """[(colour, points, triangles)] for each face."""
        BRepMesh_IncrementalMesh(self.shape, deviation, False, angle, True)
        out = []
        for f in self.faces():
            loc = TopLoc_Location()
            t = BRep_Tool.Triangulation_s(f, loc)
            if t is None:
                continue
            m, turned = loc.Transformation(), f.Orientation() == TopAbs_REVERSED
            pts = [t.Node(i).Transformed(m) for i in range(1, t.NbNodes() + 1)]
            tri = [t.Triangle(i).Get() for i in range(1, t.NbTriangles() + 1)]
            out.append((self.color_of(f), [(p.X(), p.Y(), p.Z()) for p in pts],
                        [(a - 1, c - 1, b - 1) if turned else (a - 1, b - 1, c - 1) for a, b, c in tri]))
        return out


def load(path=ARM):
    """Returns (parts, groups): parts = {name: Part}, groups = {moving group: [(name of the part, name of this piece, 12 numbers)]}"""
    app = XCAFApp_Application.GetApplication_s()
    doc = TDocStd_Document(TCollection_ExtendedString('arm'))
    app.NewDocument(TCollection_ExtendedString('MDTV-XCAF'), doc)
    reader = STEPCAFControl_Reader()
    reader.SetNameMode(True)
    reader.SetColorMode(True)
    if reader.ReadFile(path) != 1:
        raise SystemExit(f'Cannot read {path}')
    reader.Transfer(doc)
    shapes, colors = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()), XCAFDoc_DocumentTool.ColorTool_s(doc.Main())

    def color(label):
        c = Quantity_Color()
        for kind in (XCAFDoc_ColorType.XCAFDoc_ColorSurf, XCAFDoc_ColorType.XCAFDoc_ColorGen):
            if colors.GetColor_s(label, kind, c):
                rgb = c.Values(Quantity_TypeOfColor.Quantity_TOC_sRGB)
                return '#' + ''.join(f'{round(v * 255):02x}' for v in rgb)
        return None

    def children(label):
        seq = TDF_LabelSequence()
        shapes.GetComponents_s(label, seq)
        for i in range(1, seq.Length() + 1):
            ref = TDF_Label()
            shapes.GetReferredShape_s(seq.Value(i), ref)
            yield seq.Value(i), ref

    free = TDF_LabelSequence()
    shapes.GetFreeShapes(free)
    parts, groups = {}, {}
    for sub, group in children(free.Value(1)):
        rows = groups[_name(sub)] = []
        for item, part in children(group):
            name = _name(part)
            if name not in parts:
                own, seq = [], TDF_LabelSequence()
                shapes.GetSubShapes_s(part, seq)
                for i in range(1, seq.Length() + 1):
                    c = color(seq.Value(i))
                    if c:
                        own.append((shapes.GetShape_s(seq.Value(i)), c))
                parts[name] = Part(name, color(part) or '#b9bec4', shapes.GetShape_s(part), own)
            rows.append((name, _name(item), _rows(shapes.GetLocation_s(item))))
    return parts, groups


if __name__ == '__main__':
    p, g = load()
    for name, rows in g.items():
        print(name, len(rows))
    print(len(p), 'different parts,', sum(len(r) for r in g.values()), 'in all')
