import os, sys, tempfile, types
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
from relaycad.ui.sidebar import Seitenleiste
from relaycad.model import sperren as SP
n = [0, 0]
def ok(name, bed):
    n[0] += 1
    if not bed:
        n[1] += 1; print("FAIL", name)
b1 = types.SimpleNamespace(datei="a.json", name="Power"); b2 = types.SimpleNamespace(datei="b.json", name="Control")
d = tempfile.mkdtemp()
p = types.SimpleNamespace(ordner=d, blaetter=[b1, b2])
SP.sperren(d, "a.json", "colleague", "OTHERPC")
SP.sperren(d, "b.json", os.environ.get("USER") or os.environ.get("USERNAME") or "user")
me = types.SimpleNamespace()
g = Seitenleiste._gesperrte_blaetter(me, p)
ok("only the colleague's lock", g == {"a.json"})
ok("lock mark", Seitenleiste._blattname(b1, g).endswith("Power") and Seitenleiste._blattname(b1, g) != "Power")
ok("no mark without lock", Seitenleiste._blattname(b2, g) == "Control")
ok("error gives empty set", Seitenleiste._gesperrte_blaetter(me, types.SimpleNamespace(ordner=None, blaetter=None)) == set())
print("%d checks, %d failed" % tuple(n)); sys.exit(1 if n[1] else 0)
