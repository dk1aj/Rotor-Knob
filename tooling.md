# Rotor-Knob toolchain

- ESP-IDF 5.5.5 at `D:\Tools\Espressif\v5.5.5\esp-idf`. Activate with `tools/activate-idf-5.5.5.ps1` (existing EIM profile). Keep other installed SDK versions unchanged.
- ESP32-S3, `VFO_RADIO=rotorknob`, version v0.1.12, `sdkconfig.rotorknob`, `dependencies.rotorknob.lock`, LVGL 9.3.0. The isolated active build directory is `build_rotorknob`. The accepted signed package is in `dist/Rotor-Knob-v0.1.12`.
- Windows host toolchain: MSYS2 UCRT64 GCC, CMake 3.30.2, Ninja 1.12.1, Python and Node, Microsoft Edge and websocket-client for the loopback browser fixture. Using the IDF Python environment supplies pyelftools for ELF inspection.
- Portable Flasher: Python 3.10 x64, esptool 4.11.0, pyserial 3.5, PyInstaller 6.19.0.
- VS Code workspace uses its built-in Git extension and retained ESP-IDF settings. The current branch is `rotorknob`.

See the [runbook](RUNBOOK.md) for reproduction commands and [ORDER #022 report](docs/rotor/order022-cleanup.md) for evidence. Previous toolchain records and build logs are preserved in the complete verified backup rather than in the active project. Do not upgrade or flash automatically.
