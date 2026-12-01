"""Start with:  python -m relaycad   (same as python main.py)"""
from relaycad.ui.kt import oberflaeche_waehlen
oberflaeche_waehlen()            # Kivy (default) or Tk (RELAYCAD_UI=tk)

import relaycad_skin             # noqa: E402
relaycad_skin.anwenden()

from relaycad.ui.app import main  # noqa: E402

if __name__ == "__main__":
    main()
