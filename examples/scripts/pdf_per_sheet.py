"""Exports every sheet of the open project as its own PDF into the folder given as first argument.

    python -m relaycad.script_api examples/scripts/pdf_per_sheet.py C:/Temp/pdfs
"""
import os
import sys

ziel = sys.argv[1] if len(sys.argv) > 1 else "pdf_out"
os.makedirs(ziel, exist_ok=True)


def export(index, sheet):
    pfad = os.path.join(ziel, "%s %s.pdf" % (sheet["number"], sheet["name"].replace("/", "-")))
    try:
        rc.export_pdf(path=pfad, source="model")
        print("wrote", pfad)
    except RelayCADError as e:                      # an empty sheet has nothing to print
        print("skipped %s: %s" % (sheet["name"], e))


rc.fuer_jedes_blatt(export)
