# -*- coding: utf-8 -*-
"""Derives the missing icon formats from the RelayCAD logo in the main
folder (RelayCAD.png; RelayCAD.ico is used as it is when present).
Writes build/RelayCAD.icns (macOS) and, if no RelayCAD.ico exists,
build/RelayCAD.ico."""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "build")
os.makedirs(OUT, exist_ok=True)
png = os.path.join(ROOT, "RelayCAD.png")
if not os.path.isfile(png):
    raise SystemExit("RelayCAD.png not found in " + ROOT)

im = Image.open(png).convert("RGBA")
if not os.path.isfile(os.path.join(ROOT, "RelayCAD.ico")):
    im.save(os.path.join(OUT, "RelayCAD.ico"),
            sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
try:
    im.resize((1024, 1024)).save(os.path.join(OUT, "RelayCAD.icns"))
except Exception as e:                      # icns is only needed on macOS
    print("icns skipped:", e)
print("icons written to", OUT)
