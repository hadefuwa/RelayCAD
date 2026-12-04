; Inno Setup script - Windows installer for RelayCAD
; Build:  relaycad_skin\installer\build_windows.bat
;         iscc /DAppVersion=1.7.15 relaycad_skin\installer\RelayCAD.iss
; Own AppId, folder, shortcuts and file types.
#ifndef AppVersion
  #define AppVersion "1.7.15"
#endif

[Setup]
AppId={{EDA430D1-B5FE-4CE3-8CA5-F25FD52B3881}
AppName=RelayCAD
AppVersion={#AppVersion}
AppPublisher=RelayCAD
AppPublisherURL=https://github.com/hadefuwa/RelayCAD
AppSupportURL=https://github.com/hadefuwa/RelayCAD/issues
AppUpdatesURL=https://github.com/hadefuwa/RelayCAD/releases
AppCopyright=Based on KatieCAD (c) Merecete - BSD 3-Clause License
DefaultDirName={autopf}\RelayCAD
DefaultGroupName=RelayCAD
UninstallDisplayIcon={app}\RelayCAD.exe
OutputDir=release
OutputBaseFilename=RelayCAD-{#AppVersion}-Windows-Setup
Compression=lzma2
SolidCompression=yes
ArchitecturesInstallIn64BitMode=x64compatible
WizardStyle=modern
DisableWelcomePage=no
SetupIconFile=..\assets\RelayCAD.ico
; made by relaycad_skin\make_installer_images.py; sizes for Windows scaling 100 % to 250 %
WizardImageFile=wizard_large_164.bmp,wizard_large_192.bmp,wizard_large_246.bmp,wizard_large_328.bmp,wizard_large_410.bmp
WizardSmallImageFile=wizard_small_55.bmp,wizard_small_64.bmp,wizard_small_83.bmp,wizard_small_110.bmp,wizard_small_138.bmp
LicenseFile=..\..\LICENSE
ChangesAssociations=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "german"; MessagesFile: "compiler:Languages\German.isl"
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "french"; MessagesFile: "compiler:Languages\French.isl"

[Messages]
english.WelcomeLabel2=This wizard installs [name/ver] on your computer.%n%nRelayCAD is an electrical CAD program for circuit diagrams, multi-sheet projects and automatic documentation, with 2D drafting and simple 3D. Based on the open-source RelayCAD (BSD 3-Clause license).%n%nPlease close all other applications before you continue.
german.WelcomeLabel2=Dieser Assistent installiert [name/ver] auf Ihrem Computer.%n%nRelayCAD ist ein Elektro-CAD-Programm für Stromlaufpläne, mehrseitige Projekte und automatische Dokumentation, mit 2D-Zeichnen und einfachem 3D. Basiert auf dem quelloffenen RelayCAD (BSD-3-Clause-Lizenz).%n%nSchließen Sie vor dem Fortfahren bitte alle anderen Anwendungen.
spanish.WelcomeLabel2=Este asistente instalará [name/ver] en su equipo.%n%nRelayCAD es un programa de CAD eléctrico para esquemas, proyectos de varias hojas y documentación automática, con dibujo 2D y 3D sencillo. Basado en RelayCAD, de código abierto (licencia BSD de 3 cláusulas).%n%nAntes de continuar, cierre las demás aplicaciones.
french.WelcomeLabel2=Cet assistant installe [name/ver] sur votre ordinateur.%n%nRelayCAD est un logiciel de CAO électrique pour schémas, projets multi-feuilles et documentation automatique, avec dessin 2D et 3D simple. Basé sur RelayCAD, open source (licence BSD à 3 clauses).%n%nVeuillez fermer toutes les autres applications avant de continuer.

[CustomMessages]
english.AssocFiles=Open drawings and projects (.cadjson, .relayprj) with RelayCAD (double click)
german.AssocFiles=Zeichnungen und Projekte (.cadjson, .relayprj) mit RelayCAD öffnen (Doppelklick)
spanish.AssocFiles=Abrir dibujos y proyectos (.cadjson, .relayprj) con RelayCAD (doble clic)
french.AssocFiles=Ouvrir dessins et projets (.cadjson, .relayprj) avec RelayCAD (double-clic)
english.Bridge=Allow AI drawing assistants (MCP bridge, this computer only)
german.Bridge=KI-Zeichenassistenten erlauben (MCP-Brücke, nur dieser Computer)
spanish.Bridge=Permitir asistentes de dibujo con IA (puente MCP, solo este equipo)
french.Bridge=Autoriser les assistants de dessin IA (pont MCP, cet ordinateur uniquement)
english.FileCadjson=RelayCAD drawing
german.FileCadjson=RelayCAD-Zeichnung
spanish.FileCadjson=Dibujo de RelayCAD
french.FileCadjson=Dessin RelayCAD
english.FileProject=RelayCAD project
german.FileProject=RelayCAD-Projekt
spanish.FileProject=Proyecto de RelayCAD
french.FileProject=Projet RelayCAD

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; Flags: unchecked
Name: "assoc"; Description: "{cm:AssocFiles}"
Name: "bridge"; Description: "{cm:Bridge}"; Flags: unchecked

[Registry]
; per-user or per-machine, depending on the install mode; removed again on uninstall
Root: HKA; Subkey: "Software\Classes\.cadjson"; ValueType: string; ValueName: ""; ValueData: "RelayCAD.Zeichnung"; Flags: uninsdeletevalue; Tasks: assoc
Root: HKA; Subkey: "Software\Classes\.relayprj"; ValueType: string; ValueName: ""; ValueData: "RelayCAD.Projekt"; Flags: uninsdeletevalue; Tasks: assoc
; older projects from RelayCAD (.katieprj) open in RelayCAD too
Root: HKA; Subkey: "Software\Classes\.katieprj"; ValueType: string; ValueName: ""; ValueData: "RelayCAD.Projekt"; Flags: uninsdeletevalue; Tasks: assoc
Root: HKA; Subkey: "Software\Classes\RelayCAD.Zeichnung"; ValueType: string; ValueName: ""; ValueData: "{cm:FileCadjson}"; Flags: uninsdeletekey; Tasks: assoc
Root: HKA; Subkey: "Software\Classes\RelayCAD.Zeichnung\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\RelayCAD.exe,0"; Tasks: assoc
Root: HKA; Subkey: "Software\Classes\RelayCAD.Zeichnung\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\RelayCAD.exe"" ""%1"""; Tasks: assoc
Root: HKA; Subkey: "Software\Classes\RelayCAD.Projekt"; ValueType: string; ValueName: ""; ValueData: "{cm:FileProject}"; Flags: uninsdeletekey; Tasks: assoc
Root: HKA; Subkey: "Software\Classes\RelayCAD.Projekt\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\RelayCAD.exe,0"; Tasks: assoc
Root: HKA; Subkey: "Software\Classes\RelayCAD.Projekt\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\RelayCAD.exe"" ""%1"""; Tasks: assoc

[InstallDelete]
; the symbol library is replaced completely: no stale files of older versions (duplicates)
Type: filesandordirs; Name: "{app}\_internal\symbols"

[Files]
Source: "dist\RelayCAD\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{group}\RelayCAD"; Filename: "{app}\RelayCAD.exe"; Tasks: not bridge
Name: "{group}\RelayCAD"; Filename: "{app}\RelayCAD.exe"; Parameters: "--bridge"; Tasks: bridge
Name: "{autodesktop}\RelayCAD"; Filename: "{app}\RelayCAD.exe"; Tasks: desktopicon and not bridge
Name: "{autodesktop}\RelayCAD"; Filename: "{app}\RelayCAD.exe"; Parameters: "--bridge"; Tasks: desktopicon and bridge

[Run]
Filename: "{app}\RelayCAD.exe"; Description: "{cm:LaunchProgram,RelayCAD}"; Flags: nowait postinstall skipifsilent
