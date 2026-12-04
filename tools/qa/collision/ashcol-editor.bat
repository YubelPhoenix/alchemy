@echo off
rem Windows launcher: ashcol-editor.bat [map]   (requires Python 3 + Pillow; uses current Ashfall checkout)
cd /d "%~dp0\..\..\.."
py -3 tools\qa\collision\ashcol.py serve %1
pause
