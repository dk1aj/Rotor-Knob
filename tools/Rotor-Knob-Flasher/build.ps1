$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) {
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Virtual environment creation failed' }
}
& $python -m pip install --no-cache-dir -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed' }
& $python -c 'import struct; assert struct.calcsize("P") == 8, "64-bit Python required"; import tkinter'
if ($LASTEXITCODE -ne 0) { throw 'Python/Tkinter preflight failed' }
$env:PYINSTALLER_CONFIG_DIR = Join-Path $PSScriptRoot 'build\pyinstaller-cache'
& $python -m PyInstaller --noconfirm --onefile --windowed --name Rotor-Knob-Flasher --collect-data esptool --distpath $PSScriptRoot --workpath "$PSScriptRoot\build" --specpath $PSScriptRoot flasher_app.py
if ($LASTEXITCODE -ne 0) { throw 'PyInstaller failed' }
Get-FileHash -LiteralPath (Join-Path $PSScriptRoot 'Rotor-Knob-Flasher.exe') -Algorithm SHA256
