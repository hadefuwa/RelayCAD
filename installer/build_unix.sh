#!/bin/sh
# Local build for Linux and macOS (run inside the repository folder):
#   sh installer/build_unix.sh
set -e
cd "$(dirname "$0")/.."
python3 -m venv .venv-build
. .venv-build/bin/activate
pip install -r requirements.txt pyinstaller
python tools/lizenzen_sammeln.py build/licenses || echo "WARNING: licence texts incomplete - see message above"
python tools/make_icon.py
ICON=RelayCAD.png
[ "$(uname)" = "Darwin" ] && ICON=build/RelayCAD.icns
# --add-data "<folder>:<folder>" copies the data folders next to the program,
# so symbols, title blocks, report templates and docs are found.
DOCS=""; [ -d docs ] && DOCS="--add-data docs:docs"
pyinstaller --noconfirm $DOCS --windowed --name RelayCAD --icon "$ICON" \
  --additional-hooks-dir installer/hooks --collect-submodules relaycad --collect-submodules ezdxf --collect-submodules pypdf --collect-all ezdwg \
  --add-data "relaycad/electrical/*.json:relaycad/electrical" --add-data "relaycad/script_api.py:scripting" --add-data "examples/scripts/*.py:scripting" --add-data "symbols:symbols" --add-data "title_blocks:title_blocks" \
  --add-data "report_templates:report_templates" --add-data "build/licenses:licenses" \
  --add-data "LICENSE:." --add-data "THIRD_PARTY_NOTICES.txt:." \
  --add-data "RelayCAD.ico:." --add-data "RelayCAD.png:." --add-data "RelayCAD_Maskottchen.png:." --add-data "RelayCAD_Banner.png:." --add-data "RelayCAD_Banner_dunkel.png:." main.py
[ "$(uname)" = "Darwin" ] && python tools/macos_plist.py dist/RelayCAD.app "$(python -c 'from relaycad.manifest import VERSION; print(VERSION)')"
echo "Done: dist/RelayCAD (Linux) or dist/RelayCAD.app (macOS)"
