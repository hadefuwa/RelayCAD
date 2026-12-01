# Release erstellen

Die Installer werden automatisch von GitHub gebaut (Windows, Linux, macOS), weil man
sie nicht auf einem anderen System erzeugen kann.

1. Version in `relaycad/manifest.py` (`VERSION`) prüfen und committen.
2. Tag setzen und hochladen:
   `git tag v1.1.0 && git push origin v1.1.0`
   (oder auf GitHub: Actions > Release > Run workflow – dann nur Build, kein Release).
3. Nach ca. 10-15 Minuten liegen unter *Releases* bzw. *Actions > Artefakte*:
   - `RelayCAD-<Version>-Windows-Setup.exe` (Installer, Inno Setup)
   - `RelayCAD-<Version>-macOS.dmg` (Programm in „Programme“ ziehen)
   - `RelayCAD-<Version>-Linux-x86_64.AppImage` (eine Datei, ausführbar machen und starten)
   - `RelayCAD-<Version>-Linux-amd64.deb` und `RelayCAD-<Version>-Linux.tar.gz`

Hinweise
- Die Programme sind nicht signiert: Windows zeigt „SmartScreen“ (Weitere Informationen >
  Trotzdem ausführen), macOS verlangt Rechtsklick > Öffnen beim ersten Start.
- Das Logo kommt aus `RelayCAD.ico` und `RelayCAD.png` im Hauptordner des Repos.
  Beide Dateien müssen dort liegen. Die `.icns`-Datei für den Mac wird beim Bauen aus der PNG erzeugt.
- Der Windows-Installer zeigt vor der Installation die BSD-3-Clause-Lizenz (Datei `LICENSE`) zur Zustimmung.
- Der macOS-Build ist für Apple Silicon (arm64).
