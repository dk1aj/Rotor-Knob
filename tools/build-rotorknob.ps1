[CmdletBinding()]
param(
    [switch]$ConfigureOnly,
    [string]$ReferenceImage
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$buildDir = Join-Path $root 'build_rotorknob'
$sdkconfig = Join-Path $buildDir 'sdkconfig'
$defaults = Join-Path $root 'sdkconfig.rotorknob'
$key = 'C:/Users/dl9oc/AppData/Local/Rotor-Knob/keys/ota_signing_key.pem'
if (-not $ReferenceImage) {
    $ReferenceImage = Join-Path $root 'dist/Rotor-Knob-v0.1.35/rotorknob.bin'
    if (-not (Test-Path -LiteralPath $ReferenceImage -PathType Leaf)) {
        $ReferenceImage = Join-Path $root 'release-archive/order043-accepted-v0.1.31/Rotor-Knob-v0.1.31/rotorknob.bin'
    }
    if (-not (Test-Path -LiteralPath $ReferenceImage -PathType Leaf)) {
        $ReferenceImage = Join-Path $root 'release-archive/order042-accepted-v0.1.30/Rotor-Knob-v0.1.30/rotorknob.bin'
    }
    if (-not (Test-Path -LiteralPath $ReferenceImage -PathType Leaf)) {
        $ReferenceImage = Join-Path $root 'dist/Rotor-Knob-v0.1.29/rotorknob.bin'
    }
    if (-not (Test-Path -LiteralPath $ReferenceImage -PathType Leaf)) {
        $ReferenceImage = Join-Path $root 'dist/Rotor-Knob-v0.1.27/rotorknob.bin'
    }
    if (-not (Test-Path -LiteralPath $ReferenceImage -PathType Leaf)) {
        $ReferenceImage = Join-Path $root 'dist/Rotor-Knob-v0.1.26/rotorknob.bin'
    }
    if (-not (Test-Path -LiteralPath $ReferenceImage -PathType Leaf)) {
        $ReferenceImage = Join-Path $root 'dist/Rotor-Knob-v0.1.25/rotorknob.bin'
    }
    if (-not (Test-Path -LiteralPath $ReferenceImage -PathType Leaf)) {
        $ReferenceImage = Join-Path $root 'dist/Rotor-Knob-v0.1.12/rotorknob.bin'
    }
    if (-not (Test-Path -LiteralPath $ReferenceImage -PathType Leaf)) {
        $ReferenceImage = Join-Path $root 'dist/Rotor-Knob-v0.1.9/rotorknob.bin'
        if (-not (Test-Path -LiteralPath $ReferenceImage -PathType Leaf)) {
            $ReferenceImage = Join-Path $root 'dist/Rotor-Knob-v0.1.7/rotorknob.bin'
        }
    }
}
if (-not (Test-Path -LiteralPath $ReferenceImage -PathType Leaf)) {
    throw 'Restore a verified signed release image outside Git and supply its path with -ReferenceImage.'
}
$reference = (Resolve-Path -LiteralPath $ReferenceImage).Path

if (-not (Test-Path -LiteralPath $key -PathType Leaf)) {
    throw "Persistent signing key is missing: $key"
}
if (-not (Test-Path -LiteralPath $defaults -PathType Leaf)) {
    throw "Persistent Rotor-Knob SDK configuration is missing: $defaults"
}

Push-Location $root
try {
    . (Join-Path $PSScriptRoot 'activate-idf-5.5.5.ps1')
    $python = Join-Path $env:IDF_PYTHON_ENV_PATH 'Scripts/python.exe'
    # Verify the signing key against the approved local reference image.
    & $python -m espsecure verify_signature --version 2 --keyfile $key $reference
    if ($LASTEXITCODE -ne 0) { throw 'Persistent key verification failed.' }

    $idfArgs = @('-B', $buildDir, '-D', 'IDF_TARGET=esp32s3',
        '-D', 'VFO_RADIO=rotorknob', '-D', 'ROTOR_BEAM_MAP=ON', '-D', "SDKCONFIG=$sdkconfig",
        '-D', "SDKCONFIG_DEFAULTS=$defaults")
    idf.py @idfArgs reconfigure
    if ($LASTEXITCODE -ne 0) { throw 'Rotor-Knob CMake configuration failed.' }

    $config = Get-Content -LiteralPath $sdkconfig
    foreach ($required in @('CONFIG_IDF_TARGET="esp32s3"',
            'CONFIG_SECURE_SIGNED_APPS_NO_SECURE_BOOT=y',
            'CONFIG_SECURE_SIGNED_APPS_RSA_SCHEME=y',
            'CONFIG_SECURE_SIGNED_ON_UPDATE_NO_SECURE_BOOT=y',
            'CONFIG_SECURE_BOOT_BUILD_SIGNED_BINARIES=y',
            '# CONFIG_SECURE_BOOT is not set',
            "CONFIG_SECURE_BOOT_SIGNING_KEY=`"$key`"")) {
        if ($config -notcontains $required) {
            throw "Unexpected generated SDK configuration. Required: $required"
        }
    }
    if ($ConfigureOnly) { return }

    idf.py @idfArgs build
    if ($LASTEXITCODE -ne 0) { throw 'Rotor-Knob firmware build failed.' }

    $image = Join-Path $buildDir 'vfo-knob-rotorknob.bin'
    & $python -m esptool image_info --version 2 $image
    if ($LASTEXITCODE -ne 0) { throw 'Firmware image inspection failed.' }
    & $python -m espsecure verify_signature --version 2 --keyfile $key $image
    if ($LASTEXITCODE -ne 0) { throw 'Firmware signature verification failed.' }
    Get-FileHash -LiteralPath $image -Algorithm SHA256
}
finally {
    Pop-Location
}
