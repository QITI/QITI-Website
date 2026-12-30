"""Generate the line drawings for the Publications page as small inline SVGs
(layouts/partials/art/pub-*.html). Not used by Hugo; run it only to redraw them:
    python tools/line-art.py ink > drawings.json
then paste each SVG into its partial.
Two styles: 'ink' (clean lines) and 'sketch' (slight hand-drawn wobble, a second faint pass)."""
import math, random, sys

PLUM = "#342e34"; ACC = "#6b5bd2"

class Pen:
    def __init__(self, style, seed=1):
        self.style = style; self.r = random.Random(seed); self.out = []
    def j(self, a=0.6):
        return self.r.uniform(-a, a) if self.style == "sketch" else 0.0
    def _pts_path(self, pts, closed=False):
        d = "M%.1f %.1f" % pts[0]
        # smooth through points with quadratic midpoints
        for i in range(1, len(pts)):
            x0, y0 = pts[i-1]; x1, y1 = pts[i]
            d += " Q%.1f %.1f %.1f %.1f" % (x0, y0, (x0+x1)/2, (y0+y1)/2) if i > 1 else " L%.1f %.1f" % ((x0+x1)/2, (y0+y1)/2)
        d += " L%.1f %.1f" % pts[-1]
        if closed: d += " Z"
        return d
    def line(self, pts, w=1.3, color=PLUM, op=1, closed=False, dash=None, passes=None, smooth=False):
        seq = pts + ([pts[0]] if closed else [])
        extra = ' stroke-dasharray="%s"' % dash if dash else ""
        if self.style == "ink" or smooth:
            P = [(x + self.j(0.25), y + self.j(0.25)) for x, y in seq] if self.style == "sketch" else seq
            d = "M" + " L".join("%.1f %.1f" % q for q in P)
            self.out.append('<path d="%s" fill="none" stroke="%s" stroke-width="%.2f" stroke-linecap="round" stroke-linejoin="round" opacity="%.2f"%s/>' % (d, color, w, op, extra))
            if self.style == "sketch" and (passes or 2) > 1 and not dash:
                P = [(x + self.j(0.7), y + self.j(0.7)) for x, y in seq]
                d = "M" + " L".join("%.1f %.1f" % q for q in P)
                self.out.append('<path d="%s" fill="none" stroke="%s" stroke-width="%.2f" stroke-linecap="round" stroke-linejoin="round" opacity="%.2f"/>' % (d, color, w*0.6, op*0.3))
            return
        # sketch: each straight stroke drawn on its own, slightly bowed, overshooting its corners
        passes = passes or 2
        parts = []
        for k in range(passes):
            amp = 0.5 if k == 0 else 0.9
            for i in range(len(seq)-1):
                (x0,y0),(x1,y1) = seq[i], seq[i+1]
                L = math.hypot(x1-x0, y1-y0) or 1
                ux, uy = (x1-x0)/L, (y1-y0)/L
                ov = min(1.3, L*0.06) if k == 0 else min(0.9, L*0.04)
                a = (x0 - ux*ov*self.r.uniform(0.2,1) + self.j(amp), y0 - uy*ov*self.r.uniform(0.2,1) + self.j(amp))
                b = (x1 + ux*ov*self.r.uniform(0.2,1) + self.j(amp), y1 + uy*ov*self.r.uniform(0.2,1) + self.j(amp))
                bow = self.r.uniform(-0.012, 0.012) * L
                c = ((a[0]+b[0])/2 - uy*bow, (a[1]+b[1])/2 + ux*bow)
                parts.append((k, "M%.1f %.1f Q%.1f %.1f %.1f %.1f" % (a[0],a[1],c[0],c[1],b[0],b[1])))
        for k in range(passes):
            d = " ".join(p for kk, p in parts if kk == k)
            o = op if k == 0 else op*0.3; ww = w if k == 0 else w*0.6
            self.out.append('<path d="%s" fill="none" stroke="%s" stroke-width="%.2f" stroke-linecap="round" opacity="%.2f"%s/>' % (d, color, ww, o, extra))
    def poly(self, pts, **k): self.line(pts, closed=True, **k)
    def circle(self, cx, cy, r, w=1.2, color=PLUM, fill=None, op=1, start=0, end=360, passes=None):
        n = max(24, int(r*3))
        pts = []
        for i in range(n+1):
            a = math.radians(start + (end-start)*i/n)
            rr = r + (self.j(0.35) if self.style == "sketch" else 0)
            pts.append((cx + rr*math.cos(a), cy + rr*math.sin(a)))
        if fill:
            self.out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>' % (cx, cy, r, fill, op))
            if w == 0: return
        self.line(pts, w=w, color=color, op=op, passes=passes, smooth=True)
    def dot(self, cx, cy, r, color=PLUM, op=1):
        self.out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>' % (cx+self.j(0.2), cy+self.j(0.2), r, color, op))
    def svg(self, w, h, cls):
        return ('<svg class="%s" viewBox="0 0 %d %d" width="%d" height="%d" aria-hidden="true" focusable="false">' % (cls, w, h, w, h)) + "".join(self.out) + "</svg>"

def rot(pts, cx, cy, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return [(cx + (x-cx)*c - (y-cy)*s, cy + (x-cx)*s + (y-cy)*c) for x, y in pts]
def rect(x, y, w, h): return [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]

def header(style):
    # a wide, low drawing: a fanned stack of papers with a mug of coffee beside it
    p = Pen(style, 7)
    cx0, cy0 = 150, 50
    p.poly(rot(rect(74,16,150,72),cx0,cy0,-5), w=1.1, op=0.4)
    p.poly(rot(rect(78,14,150,72),cx0,cy0,-2), w=1.1, op=0.62)
    top = rot(rect(82,12,150,72),cx0,cy0,1.5)
    p.out.append('<path d="M%s Z" fill="#fff"/>' % " L".join("%.1f %.1f" % q for q in top))
    p.poly(top, w=1.4)
    R = lambda pts: rot(pts,cx0,cy0,1.5)
    p.line(R([(94,24),(166,24)]), w=2.1)                    # title
    p.line(R([(94,31),(140,31)]), w=1.0, op=0.55)           # authors
    for y in (66,72,78): p.line(R([(94,y),(220,y)]), w=1.0, op=0.33)
    # figure: a chain of ions in a trap (one of another isotope)
    p.line(R([(104+i*2.4, 58-0.0088*((104+i*2.4-155)**2)) for i in range(43)]), w=1.0, op=0.45, smooth=True)
    xs = [128,137,146,155,164,173,182]
    for i,x in enumerate(xs):
        p.dot(*R([(x,46)])[0], 2.8, color=(ACC if i==2 else PLUM))
    # the coffee, and the ring it left on the manuscript
    mx, my = 26, 52
    p.poly([(mx,my),(mx+26,my),(mx+24,my+32),(mx+2,my+32)], w=1.4)
    p.circle(mx+28, my+13, 6.5, start=-80, end=80, w=1.3)
    p.line([(mx+2,my+6),(mx+25,my+6)], w=0.9, op=0.4)
    for x in (mx+8, mx+16):
        p.line([(x, my-5),(x+3, my-11),(x-1, my-17),(x+2, my-23)], w=1.0, op=0.45, smooth=True)
    cx, cy = R([(206,70)])[0]
    p.circle(cx, cy, 9.5, w=1.0, color="#8a6a4a", op=0.35, start=20, end=330, passes=1)
    p.line(R([(214,6),(214,28),(220,28),(220,3),(209,3),(209,23)]), w=1.2, op=0.8)   # paper clip
    return p.svg(280, 96, "qiti-art qiti-art--header")

def mark_articles(style):
    p = Pen(style, 3)
    p.poly([(9,5),(31,5),(39,13),(39,43),(9,43)], w=1.4)
    p.line([(31,5),(31,13),(39,13)], w=1.1)
    p.line([(14,12),(26,12)], w=1.8)
    p.line([(14,36),(34,36)], w=0.9, op=0.4)
    p.line([(14,20),(14,31),(34,31)], w=1.0, op=0.6)
    p.line([(15,29),(19,27),(23,22),(27,24),(32,18)], w=1.2, color=ACC, smooth=True)
    for x,y in ((19,27),(23,22),(27,24)): p.dot(x,y,1.3)
    return p.svg(48, 48, "qiti-art qiti-art--mark")

def mark_theses(style):
    p = Pen(style, 5)
    p.poly([(10,16),(34,16),(36,43),(12,43)], w=1.4)               # thick volume
    p.line([(12,43),(15,46),(38,46),(36,43)], w=1.1, op=0.7)
    p.line([(34,16),(37,19),(38,46)], w=1.1, op=0.7)
    p.line([(16,24),(29,24)], w=1.6); p.line([(16,29),(25,29)], w=0.9, op=0.5)
    p.line([(30,43),(30,47),(32,45.5),(34,47),(34,43.5)], w=1.0, color=ACC)  # ribbon
    # ...wearing a graduation cap
    p.poly([(9,11),(23,5),(37,11),(23,17)], w=1.3)
    p.line([(37,11),(38,17)], w=1.0, color=ACC); p.dot(38,18,1.4,color=ACC)
    return p.svg(48, 48, "qiti-art qiti-art--mark")

def mark_previous(style):
    p = Pen(style, 9)
    p.poly([(7,20),(41,20),(39,44),(9,44)], w=1.4)                  # archive box
    p.poly([(5,15),(43,15),(43,21),(5,21)], w=1.3)                  # lid
    p.poly([(18,27),(30,27),(30,33),(18,33)], w=1.0, op=0.6)        # label
    # folders peeking out, three of them
    p.line([(12,15),(12,9),(19,9),(20,11),(26,11),(26,15)], w=1.0, op=0.55)
    p.line([(22,15),(22,7),(28,7),(29,9),(35,9),(35,15)], w=1.0, op=0.75)
    p.dot(33,4.5,1.6,color=ACC)
    return p.svg(48, 48, "qiti-art qiti-art--mark")

def divider(style):
    p = Pen(style, 11)
    w = 240
    # a faint trap (U-shaped well) holding a short chain; one ion is a different isotope
    p.line([(60+i*3, 19 - 0.0034*((60+i*3-120)**2)) for i in range(41)], w=1.0, op=0.3, smooth=True, passes=1)
    xs = [99,106,113,120,127,134,141]
    for i,x in enumerate(xs): p.dot(x, 13, 2.3, color=(ACC if i==4 else PLUM), op=0.85)
    p.line([(8,13),(54,13)], w=0.9, op=0.2, passes=1, smooth=True); p.line([(186,13),(232,13)], w=0.9, op=0.2, passes=1, smooth=True)
    return p.svg(w, 26, "qiti-art qiti-art--divider")

def big(style, which):
    # the section mark drawn larger, for a paper's page with no figure
    s = {"articles": mark_articles, "theses": mark_theses, "previous-work": mark_previous}[which](style)
    return s.replace('class="qiti-art qiti-art--mark"', 'class="qiti-art qiti-art--big"').replace('width="48" height="48"', 'width="168" height="168"')

if __name__ == "__main__":
    style = sys.argv[1]
    import json
    print(json.dumps({"header": header(style), "articles": mark_articles(style), "theses": mark_theses(style),
                      "previous-work": mark_previous(style), "divider": divider(style)}))
