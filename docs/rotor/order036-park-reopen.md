# ORDER #036 reopened — PARK command failure

**Operator observation.** Rotor-Knob v0.1.22 and companion v0.1.0 are installed. Both the physical knob and the dashboard reportedly need about three PARK presses before the rotor starts. The Yaesu-G1000DXC-Remote source examined is `e2ce989`. The current controller flash image was not identified independently.

## Confirmed command path

The physical touch handler passes PARK to the shared Rotor-Knob command queue. The dashboard submits `action=park` to the HTTP handler, which uses the same queue with session, settings-generation and command-revision checks. Live PARK requires fresh accepted position feedback and WLAN. The UDP task consumes the pending request once and sends `<PST><PARK>1</PARK></PST>` from local port `12001` to controller port `12000` with the standard configuration. The command has no protocol acknowledgement. A successful local send alone does not establish controller reception.

Yaesu checks the configured source IPv4 address and source port `12001` and rejects unauthorized requests. A valid PARK assigns mechanical 0° with zero target tolerance. Cached WSJT-X targets can take priority for explicit GO within the existing 35-second window. PARK does not consult the WSJT-X target. GO retains its ±2.5° tolerance. A PARK behind a recent clockwise move remains pending through the 5,000 ms direction-change interlock. STOP cancels pending or active movement. Invalid or stale position, faults and protective endstop checks can prevent movement.

## Offline trace

The local fixture links the Rotor-Knob transport with the Yaesu UDP parser, ADC position qualification, state machine and motor driver. RTOS, storage, UDP, ADC and GPIO are simulated. See `build_order036/park/park-trace.log`.

| Request | Knob queue and UDP | Yaesu result with fresh valid position and no direction interlock |
| --- | --- | --- |
| 1, physical command path | Accepted, exactly one PARK datagram | Accepted, target mechanical 0°, CCW output active on the next control update |
| 2, checked web command path | Accepted with a fresh revision, exactly one PARK datagram. Reusing the same revision was rejected. | Existing PARK continues |
| 3, physical command path | Accepted, exactly one PARK datagram | Existing PARK continues |

Additional cases passed for a single PARK after GO and after GO/STOP, source IP and source port validation, fresh WSJT-X priority for GO only, stale ADC rejection and recovery without replay, PARK at mechanical 0° and 450°, replacement of a queued PARK by STOP, and STOP during active PARK or the direction interlock. Motor outputs stayed inactive for 4,999 ms after stopping the opposite direction and the pending command became eligible at 5,000 ms. No second command was needed in the fixture.

The production dashboard browser regression, the HTTP command checks and all six UDP simulator tests passed. The v0.1.22 build's existing LVGL report covers physical touch hit areas and explicit GO, STOP and PARK with simulated inputs.

The historical ORDER #052 serial log records one PARK frame followed by successful movement. It predates the reported failure. The controller can coalesce serial reports under UART backpressure, so a missing serial entry alone cannot establish packet loss.

## Open evidence

**UNKNOWN.** The available evidence does not show what happened to the three reported presses on the installed hardware. The initial local evidence included only the historical controller capture.

A later operator-authorized receive-only capture used the primary ESP32-S3 on COM12 at 115200 baud. **OPERATOR CONFIRMATION.** The rotor started after the first PARK press during this attempt. The three-minute recording contains 196 bytes of system output and no PARK event or UDP result. The recorder transmitted no serial commands. The earlier failure did not recur in this attempt, and its cause remains unknown. Raw data and timestamps are in the local `build_order036/park/com12-20261226-140519Z/` directory.
