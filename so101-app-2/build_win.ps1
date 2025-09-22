<#
    build_win.ps1

    PowerShell script to bundle the control suite into a single Windows
    executable using PyInstaller.  This script assumes that you have an
    activated conda environment with all dependencies installed.  It
    collects the assets and data directories and embeds them into the
    binary.

    Usage:
        .\build_win.ps1

    The resulting binary will appear in `dist/SO101-Control/`.
#>

pyinstaller --noconfirm --noconsole \
    --add-data "assets;assets" \
    --add-data "data;data" \
    -n SO101-Control app/main.py