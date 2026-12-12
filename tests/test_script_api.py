# -*- coding: utf-8 -*-
"""Test of relaycad/script_api.py against a fake bridge (same JSON-lines protocol as relaycad/automation.py)."""
import json, os, socketserver, sys, tempfile, threading
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from relaycad import script_api
from relaycad.script_api import RelayCAD, RelayCADError

fehler = []
def pruefe(name, ok):
    print(("OK   " if ok else "FAIL ") + name)
    if not ok: fehler.append(name)

STATE = {"aktiv": 0, "log": []}
class H(socketserver.StreamRequestHandler):
    def handle(self):
        for z in self.rfile:
            r = json.loads(z); c = r.pop("cmd"); STATE["log"].append((c, r))
            sheets = [{"index": i, "number": str(i+1), "name": "B%d" % i, "file": "", "active": i == STATE["aktiv"]} for i in range(3)]
            if c == "list_sheets": a = {"ok": True, "sheets": sheets}
            elif c == "switch_sheet": STATE["aktiv"] = r["index"]; a = {"ok": True, "sheets": sheets}
            elif c == "get_pins": a = {"ok": True, "pins": [{"name": "Pin A1", "x": 1, "y": 2}, {"name": "14", "x": 3, "y": 4}]}
            elif c == "boom": a = {"ok": False, "error": "ValueError: boom"}
            elif c == "echo": a = {"ok": True, "got": r}
            else: a = {"ok": False, "error": "ValueError: unknown cmd %r; commands: boom, echo, ping" % c}
            self.wfile.write((json.dumps(a) + "\n").encode())

class S(socketserver.ThreadingTCPServer):
    allow_reuse_address = True; daemon_threads = True
srv = S(("127.0.0.1", 0), H); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()

with RelayCAD(port) as rc:
    pruefe("call returns payload without ok", rc.echo(x=1, y="a") == {"got": {"x": 1, "y": "a"}})
    try: rc.boom(); pruefe("error raises", False)
    except RelayCADError as e: pruefe("error raises with message", "boom" in str(e))
    pruefe("befehle lists commands", rc.befehle() == ["boom", "echo", "ping"])
    pruefe("pin by suffix", rc.pin(0, "A1") == (1, 2))
    pruefe("pin exact", rc.pin(0, "14") == (3, 4))
    try: rc.pin(0, "Z"); pruefe("missing pin", False)
    except RelayCADError: pruefe("missing pin raises", True)
    STATE["aktiv"] = 1
    besucht = rc.fuer_jedes_blatt(lambda i, b: (i, STATE["aktiv"]))
    pruefe("each sheet visited active", besucht == [(0, 0), (1, 1), (2, 2)])
    pruefe("original sheet restored", STATE["aktiv"] == 1)

try: RelayCAD(1); pruefe("no bridge", False)
except RelayCADError as e: pruefe("no bridge message", "--bridge" in str(e))

with tempfile.TemporaryDirectory() as d:
    skript = os.path.join(d, "s.py")
    open(skript, "w").write("import sys\nrc.echo(arg=sys.argv[1])\nRESULT = rc.echo(n=2)\n")
    g = script_api.run(skript, ["hallo"], port=port)
    pruefe("run: result", g["RESULT"] == {"got": {"n": 2}})
    pruefe("run: argv", ("echo", {"arg": "hallo"}) in STATE["log"])
    pruefe("run: argv restored", sys.argv[0] != skript)
    try: script_api.run(os.path.join(d, "nix.py"), port=port); pruefe("missing script", False)
    except RelayCADError: pruefe("missing script raises", True)
os.environ["RELAYCAD_BRIDGE_PORT"] = str(port)
ex = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "examples", "scripts")
for n in sorted(os.listdir(ex)):
    pruefe("example compiles: " + n, compile(open(os.path.join(ex, n), encoding="utf-8").read(), n, "exec") is not None)
srv.shutdown()
print("%d failed" % len(fehler)); sys.exit(1 if fehler else 0)
