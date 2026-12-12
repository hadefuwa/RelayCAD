# -*- coding: utf-8 -*-
"""Moves reviewed symbols from an import staging folder into symbols/ and records their credits.

    python tools/promote_symbols.py --staging <staging folder> --into "02 Contacts and switches"
        --take "01_contactos/Make contact, on-delay (delayed closing).relayblock=NO contact on-delay=-K"
        --take "06_mando/Push-button, NO + NC.relayblock=NO+NC push-button switch=-S"
        (IND "none" leaves the mask out)

Each --take is  <path in the staging folder>=<new file name without extension>[=<IND prefix>].
The block is copied to symbols/<into>/<new name>.relayblock (an existing file is never overwritten),
the optional IND prefix (-K, -S ...) replaces the placeholder "IND" in its device mask, and the
credits entry from the staging credits.json is added to tools/imported_symbols.json. Finally
symbols/THIRD_PARTY_SYMBOLS.md is written again from that file: it names every imported symbol with
its source, author, licence and what was changed, as the licences of the sources require.
Run the import tools first (tools/import_elmt.py, tools/import_schematico.py), look at preview.html,
and take only what you checked.
"""
import argparse
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SYMBOLS = os.path.join(ROOT, "symbols")
REGISTER = os.path.join(ROOT, "tools", "imported_symbols.json")
MARKDOWN = os.path.join(SYMBOLS, "THIRD_PARTY_SYMBOLS.md")

SOURCES = {
    "QElectroTech elements (via FaseCAD)": {
        "title": "QElectroTech elements collection (via FaseCAD)",
        "url": "https://github.com/Brandix97/FaseCAD (elements/), originally https://qelectrotech.org/",
        "licence_text": (
            "Creative Commons Attribution 3.0 (CC BY 3.0), https://creativecommons.org/licenses/by/3.0/. "
            "Terms of the collection (elements/ELEMENTS.LICENSE): use in diagrams is free; if the "
            "collection or parts of it are redistributed outside a diagram, the CC BY conditions "
            "apply (attribution); using the files as sample data for building machine learning "
            "models is not permitted."),
        "credit": "(c) the QElectroTech team and FaseCAD. Authors are named per symbol below.",
    },
    "Schematico": {
        "title": "Schematico symbol library",
        "url": "https://github.com/vitals5/schematico",
        "licence_text": ("MIT License. Copyright (c) 2026 Schematico contributors. Permission is "
                         "granted, free of charge, to use, copy, modify, merge, publish, distribute, "
                         "sublicense and/or sell copies of the Software, subject to the inclusion of "
                         "this copyright notice and permission notice in all copies or substantial "
                         "portions of the Software. THE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT "
                         "WARRANTY OF ANY KIND."),
        "credit": "Copyright (c) 2026 Schematico contributors.",
    },
}


def load_register():
    if os.path.exists(REGISTER):
        with open(REGISTER, encoding="utf-8") as f:
            return json.load(f)
    return []


def write_markdown(reg):
    lines = ["# Third-party symbols", "",
             "Some symbols in this folder were converted from other open projects. Each is listed here "
             "with its source, author, licence and the changes made. The conversion keeps the shapes "
             "of the originals but changes the file format, scale, pin and device-mask data.", ""]
    used = {e["source"] for e in reg}
    for name in sorted(used):
        s = SOURCES.get(name, {"title": name, "url": "", "licence_text": "", "credit": ""})
        lines += ["## " + s["title"], "", "Source: " + s["url"], "", "Licence: " + s["licence_text"], "",
                  s["credit"], "", "| Symbol | Source file | Author or notice | Commit |", "|---|---|---|---|"]
        for e in sorted((x for x in reg if x["source"] == name), key=lambda x: x["symbol"]):
            lines.append("| %s | `%s` | %s | `%s` |" % (e["symbol"], e["source_file"],
                                                      (e.get("author") or "").replace("\n", " ").replace("|", "/"),
                                                      e.get("commit", "")))
        lines += ["", "Changes: converted to the RelayCAD block format, scaled to the RelayCAD grid, "
                      "device mask and pin data added, names translated.", ""]
    with open(MARKDOWN, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--staging", required=True)
    ap.add_argument("--into", required=True, help="folder under symbols/, for example '02 Contacts and switches'")
    ap.add_argument("--take", action="append", required=True, help="staging path=new name[=IND prefix]")
    a = ap.parse_args(argv)

    with open(os.path.join(a.staging, "credits.json"), encoding="utf-8") as f:
        credits = {c["symbol"]: c for c in json.load(f)}
    reg = load_register()
    have = {e["symbol"] for e in reg}
    dest_dir = os.path.join(SYMBOLS, a.into)
    os.makedirs(dest_dir, exist_ok=True)
    done = 0
    for item in a.take:
        parts = item.split("=")
        src_rel, new = parts[0], parts[1]
        ind = parts[2] if len(parts) > 2 else None
        src = os.path.join(a.staging, src_rel)
        if src_rel not in credits or not os.path.exists(src):
            print("not in staging: " + src_rel)
            return 1
        dest = os.path.join(dest_dir, new + ".relayblock")
        if os.path.exists(dest):
            print("exists, not overwritten: " + dest)
            return 1
        with open(src, encoding="utf-8") as f:
            data = json.load(f)
        if ind == "none":                      # earth, bonding ...: not a device, no mask (like 01 Connections)
            data["block"]["elemente"] = [e for e in data["block"]["elemente"] if e.get("typ") != "maske"]
        elif ind:
            for e in data["block"]["elemente"]:
                if e.get("typ") == "maske" and e.get("werte", {}).get("IND") == "IND":
                    e["werte"]["IND"] = ind
        with open(dest, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        c = credits[src_rel]
        entry = {k: c.get(k) for k in ("source", "source_file", "commit", "author", "licence", "element_uuid",
                                       "source_id", "changes")}
        entry["symbol"] = "%s/%s.relayblock" % (a.into, new)
        if entry["symbol"] not in have:
            reg.append(entry)
        done += 1
        print("took %s -> %s" % (src_rel, entry["symbol"]))
    with open(REGISTER, "w", encoding="utf-8", newline="\n") as f:
        json.dump(reg, f, indent=1, ensure_ascii=False)
    write_markdown(reg)
    print("%d symbols copied; credits in %s" % (done, os.path.relpath(MARKDOWN, ROOT)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
