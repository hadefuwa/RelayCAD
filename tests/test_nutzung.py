"""Quick buttons of the block browser: which blocks the user placed, most recent / most used first."""
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from relaycad.common import nutzung as N

n = [0, 0]


def ok(name, bed):
    n[0] += 1
    if not bed:
        n[1] += 1
        print("FAIL", name)


lib = tempfile.mkdtemp()
own = tempfile.mkdtemp()


def block(folder, name):
    p = os.path.normpath(os.path.join(folder, name))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").close()
    return p


a, b, c = block(lib, "03 Protection/a.relayblock"), block(lib, "b.relayblock"), block(own, "c.relayblock")
cfg = {}
for t, p in enumerate((a, a, a, b, c, b), 1):
    N.merken(cfg, N.schluessel(p, lib), t)
ok("library block stored relative", "lib:03 Protection/a.relayblock" in cfg[N.SCHLUESSEL])
ok("own block stored with its path", c in cfg[N.SCHLUESSEL])
ok("most recent first", N.liste(cfg, "zuletzt", lib) == [b, c, a])
ok("most used first", N.liste(cfg, "haeufig", lib) == [a, b, c])
ok("limited", N.liste(cfg, "zuletzt", lib, 2) == [b, c])
os.remove(c)
ok("a deleted block is left out", N.liste(cfg, "zuletzt", lib) == [b, a])
ok("damaged configuration", N.liste({N.SCHLUESSEL: {"x": 3}}, "zuletzt", lib) == [] and N.liste({N.SCHLUESSEL: 5}, "haeufig", lib) == [])
for i in range(N.HOECHSTENS + 20):
    N.merken(cfg, "old%d" % i, 100 + i)
ok("old entries are dropped", len(cfg[N.SCHLUESSEL]) == N.HOECHSTENS)
print("%d checks, %d failed" % tuple(n))
sys.exit(1 if n[1] else 0)
