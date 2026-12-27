@echo off
rem RelayCAD - Windows build (PyInstaller), from anywhere:  relaycad_skin\installer\build_windows.bat
rem Output: relaycad_skin\installer\dist\RelayCAD\RelayCAD.exe
rem Next:   iscc relaycad_skin\installer\RelayCAD.iss   (Inno Setup 6) -> ...\release\
rem Starts main.py and ships the RelayCAD assets.
setlocal
set "INST=%~dp0"
pushd "%~dp0..\.."
set "ROOT=%CD%"
set "OUT=%INST%out"

if exist "%INST%.venv-build\Scripts\python.exe" goto venv_ok
rem Find a Python 3.10+ (the default "python" may be too old)
set "PY="
for %%V in (313 312 311 310) do (
  if not defined PY if exist "%LOCALAPPDATA%\Programs\Python\Python%%V\python.exe" set "PY=%LOCALAPPDATA%\Programs\Python\Python%%V\python.exe"
)
if not defined PY set "PY=python"
"%PY%" -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" || (
  echo Need Python 3.10 or newer. Install it from python.org and re-run.
  goto fail
)
"%PY%" -m venv "%INST%.venv-build" || goto fail
:venv_ok
call "%INST%.venv-build\Scripts\activate" || goto fail
pip install -q -r requirements.txt pyinstaller || goto fail
python tools\lizenzen_sammeln.py "%OUT%\licenses" || echo WARNING: licence texts incomplete - see message above

set DOCS=
if exist docs set DOCS=--add-data "%ROOT%\docs;docs"
pyinstaller --noconfirm --windowed --name RelayCAD ^
  --icon "%ROOT%\relaycad_skin\assets\RelayCAD.ico" ^
  --distpath "%INST%dist" --workpath "%OUT%\work" --specpath "%OUT%" ^
  --additional-hooks-dir "%ROOT%\installer\hooks" ^
  --collect-submodules relaycad --collect-submodules relaycad_skin ^
  --collect-submodules ezdxf --collect-submodules pypdf --collect-all ezdwg ^
  --add-data "%ROOT%\relaycad\electrical\*.json;relaycad\electrical" ^
  --add-data "%ROOT%\examples\projects;examples\projects" ^
  --add-data "%ROOT%\relaycad\script_api.py;scripting" --add-data "%ROOT%\examples\scripts\*.py;scripting" ^
  --add-data "%ROOT%\symbols;symbols" --add-data "%ROOT%\title_blocks;title_blocks" ^
  --add-data "%ROOT%\report_templates;report_templates" --add-data "%OUT%\licenses;licenses" ^
  --add-data "%ROOT%\LICENSE;." --add-data "%ROOT%\THIRD_PARTY_NOTICES.txt;." %DOCS% ^
  --add-data "%ROOT%\relaycad_skin\assets;relaycad_skin\assets" ^
  "%ROOT%\main.py" || goto fail

popd
echo Done: %INST%dist\RelayCAD\RelayCAD.exe   (next: iscc "%INST%RelayCAD.iss")
exit /b 0

:fail
popd
echo Build failed.
exit /b 1
