"""Route finder of the two-click wire tool.

The two clicked points say WHICH nets to join, not which path to take: the wire may start
anywhere on the first net and end anywhere on the second, so a third pin drops straight onto the
wire that is already there instead of getting a second wire beside it. The path is a shortest
right-angle path (A*) that leaves a pin in the pin's direction, does not run through other pins,
devices or along other wires, and has as few bends and crossings as possible."""
import heapq
import math
from copy import deepcopy

from relaycad.electrical.logic import _auto_anker, anschlusspunkte, leitung_route
from relaycad.model.core import BlockReferenz, Leitung, Text, Verbindung, Verbindungspunkt

KNICK = 6.0          # cost of a bend, in mm of wire
KREUZUNG = 10.0      # crossing a wire of another net
FALSCHE_SEITE = 30.0 # leaving / entering a pin against its direction
STUMMEL = 4.0        # a bend closer than this to a pin costs extra
NEUER_ABZWEIG = 1.0  # prefer an existing pin / corner over a new T-piece
SEITLICH = 40.0      # T-piece into the side of another pin's drop: rather run down to the shared line
VERBOTEN = 1000.0    # through pins, devices, along other wires
RAND = 20.0          # mm searched around the two nets
_SCHRITT = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}
GLEICH = "gleich"    # result: both points are on one net already


def _k(x, y):
    return (round(x, 1), round(y, 1))


def _netze(elemente):
    """-> function: point -> net key. Wires, and junctions including their centres."""
    eltern = {}

    def finde(a):
        eltern.setdefault(a, a)
        while eltern[a] != a:
            eltern[a] = eltern[eltern[a]]
            a = eltern[a]
        return a

    def eins(a, b):
        eltern[finde(a)] = finde(b)

    for el in elemente:
        if isinstance(el, Leitung):
            eins(_k(el.x1, el.y1), _k(el.x2, el.y2))
        elif isinstance(el, Verbindung):
            arme = {d: _k(x, y) for x, y, d in el.anschluesse()}
            if len(el.arme) == 4 and not el.punkt:        # crossing: only opposite arms
                eins(arme[0], arme[180])
                eins(arme[90], arme[270])
            else:
                for p in arme.values():
                    eins(p, _k(el.x, el.y))
    return finde


def _strecken(elemente, netz):
    """Everything drawn as wire: [(x1, y1, x2, y2, net, wire or None)]."""
    out = []
    for el in elemente:
        if isinstance(el, Leitung):
            out.append((el.x1, el.y1, el.x2, el.y2, netz(_k(el.x1, el.y1)), el))
        elif isinstance(el, Verbindung):
            for x, y, _d in el.anschluesse():
                out.append((el.x, el.y, x, y, netz(_k(x, y)), None))
    return out


def _auf(x, y, s):
    """(x, y) on segment s: "innen", "ende" or None."""
    x1, y1, x2, y2 = s[:4]
    l = math.hypot(x2 - x1, y2 - y1)
    if l < 1e-9:
        return None
    if abs((x - x1) * (y2 - y1) - (y - y1) * (x2 - x1)) / l > 0.1:
        return None
    t = ((x - x1) * (x2 - x1) + (y - y1) * (y2 - y1)) / l
    if t < -0.1 or t > l + 0.1:
        return None
    return "innen" if 0.1 < t < l - 0.1 else "ende"


def _waagerecht(s):
    return abs(s[1] - s[3]) < 0.1


def _koerper(block):
    """Box around the drawn body of a device (without its pins and labels) or None."""
    b = [k.bbox() for k in block.aufgeloest() if not isinstance(k, (Text, Verbindungspunkt))]
    if not b:
        return None
    return (min(e[0] for e in b), min(e[1] for e in b), max(e[2] for e in b), max(e[3] for e in b))


class _Plan:
    """The surroundings of one routing job: costs of single steps."""

    def __init__(self, elemente, p1, p2, raster, sichtbar):
        self.raster = max(0.5, float(raster or 5.0))
        netz = _netze(elemente)
        self.strecken = _strecken(elemente, netz)
        self.netz1, self.netz2 = netz(_k(*p1)), netz(_k(*p2))
        self.richtungen = {}
        self.pins = []                          # (x, y, net) of pins, terminals, arrows
        for a in _auto_anker(elemente):
            if a[2] is not None:
                self.richtungen.setdefault(_k(a[0], a[1]), set(a[2]))
            if not isinstance(a[4], Verbindung):
                self.pins.append((a[0], a[1], netz(_k(a[0], a[1]))))
        self.punkte = {_k(a.x, a.y): (a.x, a.y) for a in anschlusspunkte(elemente, sichtbar)}
        self.kaesten = []
        for el in elemente:
            if isinstance(el, BlockReferenz) and sichtbar(el):
                kanten = _koerper(el)
                if kanten:
                    self.kaesten.append(kanten)
        self.ecken = {_k(v.x, v.y): v for v in elemente
                      if isinstance(v, Verbindung) and len(v.arme) < 4}
        # start / goal points: (x, y) -> (kind, object, extra cost)
        self.start = self._ziele(p1, self.netz1, p2)
        self.ziel = self._ziele(p2, self.netz2, p1)

    def _ziele(self, p, netz, anderer):
        out = {}
        eigene = [s for s in self.strecken if s[4] == netz]
        von = self.richtungen.get(_k(*anderer)) or set()
        senkrecht = bool(von) and von <= {90, 270}       # the other pin points up / down
        quer = bool(von) and von <= {0, 180}
        for s in eigene:
            x1, y1, x2, y2, _n, wire = s
            if wire is None:
                continue
            if _waagerecht(s):
                lo, hi = sorted((x1, x2))
                werte = [(x, y1) for x in self._linien(lo, hi)]
            elif abs(x1 - x2) < 0.1:
                lo, hi = sorted((y1, y2))
                werte = [(x1, y) for y in self._linien(lo, hi)]
            else:
                continue
            for q in werte:
                seitlich = quer if _waagerecht(s) else senkrecht
                out[q] = ("leitung", wire, NEUER_ABZWEIG + (SEITLICH if seitlich else 0.0))
        for key, v in self.ecken.items():
            if any(_auf(v.x, v.y, s) for s in eigene):
                out[(v.x, v.y)] = ("ecke", v, 0.0)
        for x, y, n in self.pins:               # another pin that is on this net already
            if n == netz and eigene:
                out.setdefault((x, y), ("pin", None, NEUER_ABZWEIG))
        out[(p[0], p[1])] = ("pin", None, 0.0)
        return out

    def _linien(self, lo, hi):
        """Grid lines and connection coordinates strictly inside lo..hi (at least 1 mm in)."""
        r = self.raster
        werte = {round(i * r, 4) for i in range(int(math.floor(lo / r)), int(math.ceil(hi / r)) + 1)}
        werte.update(c for q in self.punkte.values() for c in q)
        return [w for w in sorted(werte) if lo + 1.0 <= w <= hi - 1.0]

    def achsen(self):
        """Grid lines of the search: (xs, ys)."""
        alle = list(self.start) + list(self.ziel)
        aus = []
        for i in (0, 1):
            werte = [q[i] for q in alle]
            lo, hi = min(werte) - RAND, max(werte) + RAND
            r = self.raster
            while (hi - lo) / r > 120:          # very far apart: a coarser search grid
                r *= 2
            a = {round(n * r, 4) for n in range(int(math.ceil(lo / r)), int(math.floor(hi / r)) + 1)}
            a.update(werte)
            a.update(q[i] for q in self.punkte.values() if lo <= q[i] <= hi)
            aus.append(sorted(a))
        return aus

    def schritt(self, a, b, frei):
        """Cost of going straight from node a to node b; `frei`: start / goal points of this step
        (a device around such a point does not count: the wire has to get to its pin)."""
        (ax, ay), (bx, by) = a, b
        mx, my = (ax + bx) / 2, (ay + by) / 2
        waag = abs(ay - by) < 1e-9
        kosten = abs(bx - ax) + abs(by - ay)
        for x1, y1, x2, y2 in self.kaesten:
            if any(x1 - 0.1 <= x <= x2 + 0.1 and y1 - 0.1 <= y <= y2 + 0.1 for x, y in frei):
                continue
            # does the step cross the inside of the box?
            if (min(ax, bx) < x2 - 0.1 and max(ax, bx) > x1 + 0.1
                    and min(ay, by) < y2 - 0.1 and max(ay, by) > y1 + 0.1):
                kosten += VERBOTEN
                break
        for s in self.strecken:
            if _waagerecht(s) == waag:
                if _auf(mx, my, s):
                    kosten += VERBOTEN          # on top of a wire
                elif (abs((my - s[1]) if waag else (mx - s[0])) < 1.5
                      and min(s[0 if waag else 1], s[2 if waag else 3]) < (mx if waag else my)
                      < max(s[0 if waag else 1], s[2 if waag else 3])):
                    kosten += abs(bx - ax) + abs(by - ay)        # crowding a parallel wire
        return kosten

    def knoten(self, q, gerade):
        """Cost of passing through node q (`gerade`: without a bend)."""
        kosten = 0.0
        if _k(*q) in self.punkte:
            kosten += VERBOTEN                  # through a pin
        for s in self.strecken:
            lage = _auf(q[0], q[1], s)
            if lage is None:
                continue
            if lage == "innen" and gerade and s[4] not in (self.netz1, self.netz2):
                kosten += KREUZUNG
            else:
                kosten += VERBOTEN              # a bend or end on a wire looks connected
        return kosten

    def falsch(self, q, richtung):
        """Penalty for a wire leaving point q in `richtung`."""
        erlaubt = self.richtungen.get(_k(*q))
        return 0.0 if erlaubt is None or richtung in erlaubt else FALSCHE_SEITE

    def abgang(self, q, art, obj, extra, richtung):
        """Cost of a wire that starts (or ends) at start/goal q and leaves it in `richtung`."""
        if art == "leitung":
            waag = abs(obj.y1 - obj.y2) < 0.1
            return extra if (richtung in (90, 270)) == waag else VERBOTEN
        if art == "ecke":
            return VERBOTEN if richtung in obj.arme else 0.0
        return extra + self.falsch(q, richtung)


def _suche(plan):
    """A* (Dijkstra) over the grid -> list of nodes from a start to a goal, or None."""
    xs, ys = plan.achsen()
    ix = {v: i for i, v in enumerate(xs)}
    iy = {v: i for i, v in enumerate(ys)}

    def index(q):
        return ix[q[0]], iy[q[1]]

    ziele = {index(q): v for q, v in plan.ziel.items() if q[0] in ix and q[1] in iy}
    starts = {index(q): v for q, v in plan.start.items() if q[0] in ix and q[1] in iy}
    offen, beste, woher = [], {}, {}
    for n in starts:
        beste[(n, None)] = 0.0
        heapq.heappush(offen, (0.0, 0, n, None, False))
    zaehler = 0
    while offen:
        kosten, _z, n, d, fertig = heapq.heappop(offen)
        if fertig:
            pfad, s = [], (n, d)
            while s is not None:
                pfad.append((xs[s[0][0]], ys[s[0][1]]))
                s = woher.get(s)
            return pfad[::-1]
        if kosten > beste.get((n, d), math.inf):
            continue
        q = (xs[n[0]], ys[n[1]])
        for r, (sx, sy) in _SCHRITT.items():
            if d is not None and r == (d + 180) % 360:
                continue
            m = (n[0] + sx, n[1] + sy)
            if not (0 <= m[0] < len(xs) and 0 <= m[1] < len(ys)):
                continue
            p = (xs[m[0]], ys[m[1]])
            k = kosten
            if d is None:                                # leaving a start
                k += plan.abgang(q, *starts[n], r)
            else:
                k += plan.knoten(q, r == d)
                if r != d:
                    k += KNICK
                    if any(math.hypot(q[0] - e[0], q[1] - e[1]) < STUMMEL
                           for e in list(plan.start) + list(plan.ziel)
                           if plan.richtungen.get(_k(*e))):
                        k += KNICK
            k += plan.schritt(q, p, ([q] if d is None else []) + ([p] if m in ziele else []))
            if m in starts:
                continue                                 # back into the own net
            if m in ziele:
                ende = k + plan.abgang(p, *ziele[m], (r + 180) % 360)
                zaehler += 1
                heapq.heappush(offen, (ende, zaehler, m, r, True))
                woher[(m, r)] = (n, d)
                continue                                 # a path ends at the first goal
            if k < beste.get((m, r), math.inf):
                beste[(m, r)] = k
                woher[(m, r)] = (n, d)
                zaehler += 1
                heapq.heappush(offen, (k, zaehler, m, r, False))
    return None


def _nur_ecken(pfad):
    out = [pfad[0]]
    for a, b, c in zip(pfad, pfad[1:], pfad[2:]):
        if not (abs(a[0] - c[0]) < 1e-9 or abs(a[1] - c[1]) < 1e-9):
            out.append(b)
    return out + [pfad[-1]]


def _richtung(a, b):
    return int(round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) / 90.0)) * 90 % 360


def _einfach_sauber(plan, teile, p1, p2):
    """The plain pin-to-pin route (middle line between the pins) is kept when nothing is in
    its way and it respects both pin directions."""
    segs = []
    for e in teile:
        if isinstance(e, Leitung):
            segs.append((e.x1, e.y1, e.x2, e.y2))
        else:
            for x, y, _d in e.anschluesse():
                segs.append((e.x, e.y, x, y))
    for ende in (p1, p2):
        for x1, y1, x2, y2 in segs:
            for a, b in (((x1, y1), (x2, y2)), ((x2, y2), (x1, y1))):
                if _k(*a) == _k(*ende) and plan.falsch(ende, _richtung(a, b)):
                    return False
    for x1, y1, x2, y2 in segs:
        frei = [e for e in (p1, p2) if _k(*e) in (_k(x1, y1), _k(x2, y2))]
        laenge = math.hypot(x2 - x1, y2 - y1)
        if plan.schritt((x1, y1), (x2, y2), frei) >= laenge + VERBOTEN:
            return False
        for key, q in plan.punkte.items():               # running through a pin
            if key not in (_k(*p1), _k(*p2)) and _auf(q[0], q[1], (x1, y1, x2, y2)) == "innen":
                return False
        for s in plan.strecken:                          # bending or ending on a wire
            for x, y in ((x1, y1), (x2, y2)):
                if _k(x, y) not in (_k(*p1), _k(*p2)) and _auf(x, y, s):
                    return False
    return True


def _abzweig(liste, q, art, obj, richtung, stil):
    """Prepares start/goal q on the net: -> the point where the new wire begins."""
    if art == "leitung":
        # split the wire at q; all three wire ends meet in the centre of a junction with a dot
        a, b = deepcopy(obj), deepcopy(obj)
        a.x2, a.y2 = q
        b.x1, b.y1 = q
        a.auto = b.auto = False
        i = liste.index(obj)
        liste[i:i + 1] = [a, b]
        arme = [_richtung(q, (obj.x1, obj.y1)), _richtung(q, (obj.x2, obj.y2)), richtung]
        v = Verbindung(q[0], q[1], arme=arme, punkt=True, **stil)
        liste.append(v)
        return q, v
    if art == "ecke":                                   # corner -> T-piece with a dot
        v = deepcopy(obj)
        v.arme = Verbindung.arme_normieren(list(obj.arme) + [richtung])
        v.punkt = True
        liste[liste.index(obj)] = v
        return next((x, y) for x, y, d in v.anschluesse() if d == richtung), v
    return q, None


def verlegen(liste, p1, p2, raster=5.0, sichtbar=lambda el: True, **stil):
    """Joins the nets at points p1 and p2 (x, y) in the element list `liste`. Changed elements
    are replaced, never altered, so a shallow copy of the list can be used for a preview.
    Returns the new wires and corners, or GLEICH when both points are on one net already."""
    plan = _Plan(liste, p1, p2, raster, sichtbar)
    if plan.netz1 == plan.netz2:
        return GLEICH
    verdrahtet = any(s[4] in (plan.netz1, plan.netz2) for s in plan.strecken)
    if not verdrahtet:
        teile = leitung_route(p1[0], p1[1], p2[0], p2[1], raster, **stil)
        if _einfach_sauber(plan, teile, p1, p2):
            liste.extend(teile)
            return teile
    pfad = _suche(plan)
    if pfad is None or len(pfad) < 2:                    # cannot happen on a sensible drawing
        teile = leitung_route(p1[0], p1[1], p2[0], p2[1], raster, **stil)
        liste.extend(teile)
        return teile
    pfad = _nur_ecken(pfad)
    art0, obj0, _e = plan.start[pfad[0]]
    art1, obj1, _e = plan.ziel[pfad[-1]]
    anfang, v0 = _abzweig(liste, pfad[0], art0, obj0, _richtung(pfad[0], pfad[1]), stil)
    ende, v1 = _abzweig(liste, pfad[-1], art1, obj1, _richtung(pfad[-1], pfad[-2]), stil)

    neu = [v for v in (v0, v1) if v is not None]
    voll = Verbindung.ARM
    laengen = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pfad, pfad[1:])]
    stand = anfang
    for i in range(1, len(pfad) - 1):
        a = min(voll, 0.4 * min(laengen[i - 1], laengen[i]))
        arme = [_richtung(pfad[i], pfad[i - 1]), _richtung(pfad[i], pfad[i + 1])]
        c = Verbindung(pfad[i][0], pfad[i][1], arme=arme, punkt=False,
                       arm=None if a >= voll else a, **stil)
        enden = {d: (x, y) for x, y, d in c.anschluesse()}
        if math.hypot(enden[arme[0]][0] - stand[0], enden[arme[0]][1] - stand[1]) > 1e-6:
            w = Leitung(stand[0], stand[1], *enden[arme[0]], **stil)
            liste.append(w)
            neu.append(w)
        liste.append(c)
        neu.append(c)
        stand = enden[arme[1]]
    if math.hypot(ende[0] - stand[0], ende[1] - stand[1]) > 1e-6:
        w = Leitung(stand[0], stand[1], ende[0], ende[1], **stil)
        liste.append(w)
        neu.append(w)
    return neu
