# -*- coding: utf-8 -*-
"""
relaycad/script_api.py - scripting interface for batch jobs (B5 of docs/FEATURE_PLAN.md; NO Tkinter, standard library only).

A script is a plain Python file that drives the RelayCAD window that is already open, through the local
automation bridge (start RelayCAD with `python main.py --bridge`, or tick "Allow AI drawing assistants" in the
installer). The window does the work, so everything a script does shows up there and can be undone.

    python -m relaycad.script_api my_script.py [arguments]

The script finds a ready connection called `rc`. Every bridge command is a method with the command's name:

    rc.draw_line(x1=0, y1=0, x2=50, y2=0)
    sheets = rc.list_sheets()["sheets"]
    rc.number_wires(start=1)

A command that fails raises RelayCADError with the message the window gave. rc.befehle() lists the commands the
running window knows. See docs/SCRIPTING.md for the list and for examples (examples/scripts/).

The bridge listens on 127.0.0.1 only. A script runs with the rights of the user who starts it, like any Python
file: run only scripts you trust.
"""
import json
import os
import runpy
import socket
import sys

PORT = int(os.environ.get("RELAYCAD_BRIDGE_PORT", "8765") or 8765)
HOST = "127.0.0.1"


class RelayCADError(Exception):
    """The window refused a command, or the connection to it failed."""


class RelayCAD:
    """One connection to the running window. Use it as a context manager or call close()."""

    def __init__(self, port=None, host=HOST, timeout=60.0):
        self.port = int(port or PORT)
        self.host = host
        try:
            self._sock = socket.create_connection((host, self.port), timeout=timeout)
        except OSError as e:
            raise RelayCADError(
                "cannot reach RelayCAD on %s:%d (%s). Start RelayCAD with --bridge first." % (host, self.port, e))
        self._datei = self._sock.makefile("rwb")

    # ---- the core
    def call(self, cmd, **args):
        """Sends one command, returns the reply dict (without 'ok'). Raises RelayCADError on failure."""
        zeile = (json.dumps(dict(args, cmd=cmd)) + "\n").encode("utf-8")
        try:
            self._datei.write(zeile)
            self._datei.flush()
            antwort = self._datei.readline()
        except OSError as e:
            raise RelayCADError("connection lost: %s" % e)
        if not antwort:
            raise RelayCADError("RelayCAD closed the connection")
        try:
            res = json.loads(antwort)
        except ValueError:
            raise RelayCADError("unreadable reply: %r" % antwort[:80])
        if not res.get("ok"):
            raise RelayCADError(res.get("error", "unknown error"))
        res.pop("ok", None)
        return res

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)

        def befehl(**args):
            return self.call(name, **args)
        befehl.__name__ = name
        return befehl

    # ---- helpers for common jobs
    def befehle(self):
        """Names of the commands the running window knows (the window lists them when it gets an unknown one)."""
        try:
            self.call("__list__")
        except RelayCADError as e:
            text = str(e)
            if "commands:" in text:
                return sorted(x.strip() for x in text.split("commands:", 1)[1].split(","))
        return []

    def blaetter(self):
        """The sheets of the open project: [{'index', 'number', 'name', 'file', 'active'}]."""
        return self.call("list_sheets")["sheets"]

    def fuer_jedes_blatt(self, funktion):
        """Calls funktion(index, sheet_dict) with each sheet of the project active in turn, then goes back to the
        sheet that was active. Returns the list of results."""
        liste = self.blaetter()
        aktiv = next((b["index"] for b in liste if b.get("active")), 0)
        ergebnisse = []
        try:
            for b in liste:
                self.call("switch_sheet", index=b["index"])
                ergebnisse.append(funktion(b["index"], b))
        finally:
            self.call("switch_sheet", index=aktiv)
        return ergebnisse

    def pin(self, index, name):
        """(x, y) of the pin called `name` on the placed symbol with element index `index`."""
        for p in self.call("get_pins", index=index)["pins"]:
            if p["name"] == str(name) or p["name"].split()[-1:] == [str(name)]:
                return p["x"], p["y"]
        raise RelayCADError("symbol %s has no pin %s" % (index, name))

    # ---- context manager
    def close(self):
        try:
            self._datei.close()
            self._sock.close()
        except OSError:
            pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()


def run(pfad, argumente=(), port=None):
    """Runs the script at `pfad` with a connection `rc` in its globals; sys.argv is [pfad, *argumente].
    Returns the script's globals."""
    pfad = os.path.abspath(pfad)
    if not os.path.isfile(pfad):
        raise RelayCADError("script not found: %s" % pfad)
    alt = sys.argv
    sys.argv = [pfad] + list(argumente)
    try:
        with RelayCAD(port) as rc:
            return runpy.run_path(pfad, init_globals={"rc": rc, "RelayCADError": RelayCADError}, run_name="__main__")
    finally:
        sys.argv = alt


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    try:
        run(argv[0], argv[1:])
    except RelayCADError as e:
        print("RelayCAD: %s" % e, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
