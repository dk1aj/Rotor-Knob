# Dot-source to activate the workspace-pinned IDF in this PowerShell process.
# Read EIM's environment export without running its global selection command.
$rotorIdfProfile = 'C:\Espressif\tools\Microsoft.v5.5.5.PowerShell_profile.ps1'
if (-not (Test-Path -LiteralPath $rotorIdfProfile -PathType Leaf)) {
    throw "ESP-IDF 5.5.5 EIM profile not found: $rotorIdfProfile"
}
$rotorIdfVars = @{}
foreach ($line in (& $rotorIdfProfile -e 6>&1)) {
    if ([string]$line -match '^([^=]+)=(.*)$') {
        $rotorIdfVars[$Matches[1]] = $Matches[2]
    }
}
if ($rotorIdfVars.IDF_PATH -ne 'D:\Tools\Espressif\v5.5.5\esp-idf' -or
    $rotorIdfVars.IDF_VERSION -ne '5.5.5') {
    throw 'The EIM profile does not select ESP-IDF 5.5.5.'
}
foreach ($name in @('IDF_PATH', 'IDF_TOOLS_PATH', 'IDF_PYTHON_ENV_PATH',
        'IDF_COMPONENT_LOCAL_STORAGE_URL', 'ESP_ROM_ELF_DIR', 'OPENOCD_SCRIPTS',
        'IDF_VERSION', 'ESP_IDF_VERSION')) {
    if (-not $rotorIdfVars[$name]) {
        throw "Missing EIM environment variable: $name"
    }
    Set-Item -Path "Env:$name" -Value $rotorIdfVars[$name]
}
$env:PATH = ((($rotorIdfVars.PATH + ';' + $env:PATH) -split ';') |
    Where-Object { $_ } | Select-Object -Unique) -join ';'
$env:IDF_TARGET = 'esp32s3'
$env:IDF_COMPONENT_MANAGER = '1'
$env:IDF_COMPONENT_CACHE_PATH = Join-Path (Split-Path -Parent $PSScriptRoot) 'build_rotorknob\component_cache'
$env:IDF_CCACHE_ENABLE = '0'

function global:Invoke-RotorKnobIdf {
    & (Join-Path $env:IDF_PYTHON_ENV_PATH 'Scripts\python.exe') (Join-Path $env:IDF_PATH 'tools\idf.py') @args
}
Set-Alias -Name idf.py -Value Invoke-RotorKnobIdf -Scope Global -Force
foreach ($tool in @('esptool', 'espsecure', 'espefuse')) {
    $toolPath = Join-Path $env:IDF_PYTHON_ENV_PATH "Scripts\$tool.exe"
    Set-Alias -Name $tool -Value $toolPath -Scope Global -Force
    Set-Alias -Name "$tool.py" -Value $toolPath -Scope Global -Force
}
function global:otatool.py {
    & (Join-Path $env:IDF_PYTHON_ENV_PATH 'Scripts\python.exe') (Join-Path $env:IDF_PATH 'components\app_update\otatool.py') @args
}
function global:parttool.py {
    & (Join-Path $env:IDF_PYTHON_ENV_PATH 'Scripts\python.exe') (Join-Path $env:IDF_PATH 'components\partition_table\parttool.py') @args
}
idf.py --version
if ($LASTEXITCODE -ne 0) {
    throw 'ESP-IDF 5.5.5 activation failed.'
}
