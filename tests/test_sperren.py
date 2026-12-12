import os, sys, json, tempfile, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from relaycad.model import sperren as SP

n = [0, 0]
def ok(name, bed, msg=""):
    n[0] += 1
    if not bed:
        n[1] += 1; print("FAIL", name, msg)

with tempfile.TemporaryDirectory() as t:
    ok("no lock", SP.lesen(t, "b1.cadjson") is None and SP.uebersicht(t, ["b1.cadjson"]) == {})
    SP.sperren(t, "b1.cadjson", "anna", "pc1")
    s = SP.lesen(t, "b1.cadjson")
    ok("lock read", s["benutzer"] == "anna" and s["rechner"] == "pc1" and not s["veraltet"] and s["alter_h"] < 0.1)
    ok("own lock", SP.eigene(s, "anna", "pc1") and not SP.eigene(s, "bob", "pc1") and not SP.eigene(s, "anna", "pc2"))
    try: SP.sperren(t, "b1.cadjson", "bob", "pc2"); ok("second user refused", False)
    except SP.SperrFehler as e: ok("second user refused", "anna@pc1" in str(e))
    SP.sperren(t, "b1.cadjson", "anna", "pc1")
    ok("renew by holder", True)
    SP.sperren(t, "b1.cadjson", "bob", "pc2", uebernehmen=True)
    ok("take over", SP.lesen(t, "b1.cadjson")["benutzer"] == "bob")
    try: SP.freigeben(t, "b1.cadjson", "anna", "pc1"); ok("foreign release refused", False)
    except SP.SperrFehler: ok("foreign release refused", True)
    ok("holder releases", SP.freigeben(t, "b1.cadjson", "bob", "pc2") and SP.lesen(t, "b1.cadjson") is None)
    ok("release without lock", SP.freigeben(t, "b1.cadjson", "bob", "pc2") is False)
    SP.sperren(t, "b2.cadjson", "anna", "pc1")
    ok("force release", SP.freigeben(t, "b2.cadjson", "bob", "pc2", erzwingen=True))
    # stale lock
    os.makedirs(os.path.join(t, SP.ORDNER), exist_ok=True)
    json.dump({"benutzer": "old", "rechner": "pc9", "seit": time.time() - 30 * 3600}, open(os.path.join(t, SP.ORDNER, "b3.cadjson.lock"), "w"))
    ok("stale flagged", SP.lesen(t, "b3.cadjson")["veraltet"])
    SP.sperren(t, "b3.cadjson", "anna", "pc1")
    ok("stale lock can be taken without force", SP.lesen(t, "b3.cadjson")["benutzer"] == "anna")
    open(os.path.join(t, SP.ORDNER, "b4.cadjson.lock"), "w").write("garbage")
    ok("garbage lock ignored", SP.lesen(t, "b4.cadjson") is None)
    ok("overview", list(SP.uebersicht(t, ["b3.cadjson", "b4.cadjson", "b9.cadjson"])) == ["b3.cadjson"])
    ok("path traversal stays in the folder", SP._pfad(t, "../../x.cadjson").startswith(os.path.join(t, SP.ORDNER)))
    # merge view
    a = {"elemente": [{"typ": "text", "x": 0, "y": 0, "inhalt": "A"}, {"typ": "linie", "x1": 0, "y1": 0, "x2": 5, "y2": 0}]}
    b = {"elemente": [{"typ": "text", "x": 0, "y": 0, "inhalt": "A"}, {"typ": "text", "x": 9, "y": 9, "inhalt": "B"}]}
    json.dump(a, open(os.path.join(t, "a.cadjson"), "w")); json.dump(b, open(os.path.join(t, "b.cadjson"), "w"))
    ok("warn: no lock", SP.fremde_sperre(t, os.path.join(t, "b1.cadjson"), "anna", "pc1") is None)
    SP.sperren(t, "b1.cadjson", "bob", "pc2")
    f = SP.fremde_sperre(t, os.path.join(t, "b1.cadjson"), "anna", "pc1")
    ok("warn: foreign fresh lock (full path works)", f is not None and f["benutzer"] == "bob")
    ok("warn: my own lock is no warning", SP.fremde_sperre(t, "b1.cadjson", "bob", "pc2") is None)
    json.dump({"benutzer": "bob", "rechner": "pc2", "seit": time.time() - 13 * 3600},
              open(os.path.join(t, SP.ORDNER, "b1.cadjson.lock"), "w"))
    ok("warn: stale lock is no warning", SP.fremde_sperre(t, "b1.cadjson", "anna", "pc1") is None)
    SP.freigeben(t, "b1.cadjson", "bob", "pc2", erzwingen=True)
    d = SP.blatt_vergleichen(os.path.join(t, "a.cadjson"), os.path.join(t, "b.cadjson"))
    ok("merge view", d is not None and len(d["hinzu"]) == 1 and len(d["weg"]) == 1, str(d))
    ok("unreadable copy", SP.blatt_vergleichen(os.path.join(t, "a.cadjson"), os.path.join(t, "nix.cadjson")) is None)
print("%d checks, %d failed" % tuple(n)); sys.exit(1 if n[1] else 0)
