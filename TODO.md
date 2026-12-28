# Rotor-Knob maintenance priorities

The accepted baseline is primary v0.1.36 under ORDER #046.1 and companion v0.1.0 under ORDER #031. [Current status](STATUS.md#overall-status) · [Recovery](RUNBOOK.md#order-0461--accepted-v0136-baseline-and-recovery)

## Active maintenance

Await the next operator-approved order. Preserve the independent protected backups, accepted signed releases and original RSA signing key.

## Closed work

- **DONE.** The operator accepted the 30-minute companion stability observation. The proposed 60-minute observation and the separate 24-hour endurance test were cancelled.
- **DONE.** The Flasher regression fixtures are reproducible with the verified v0.1.12 package and isolated legacy plans. The operator accepted the current SD-free primary on v0.1.36.
- **CANCELLED / NOT PLANNED.** Antenna Bearing and the proposed DX locator, bearing and distance features remain outside the approved roadmap.

## Historical evidence gaps

These records preserve the limits of earlier verification.

- ORDER #035 records the operator's successful companion installation. The original Flasher export for independent readback and verification of preserved flash regions is **UNKNOWN**.
- Comparable post-installation heap, PSRAM and cold-start timing for the v0.1.21 candidate are **NOT MEASURED**.
- Per-core CPU utilization, UDP round-trip latency, UART throughput and companion RF coexistence are **NOT MEASURED** in the historical resource assessments. [Evidence](STATUS.md#order-028--release-and-companion-investigation)
