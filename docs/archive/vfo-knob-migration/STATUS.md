# RF.Guru VFO-Knob – Projektstatus

Stand: 2026-12-07

## Statuswerte

`PLANNED`, `IN_PROGRESS`, `DONE`, `BLOCKED`, `FAILED`

## Gesamtstatus

`IN_PROGRESS`

Die Phasen 0 bis 6 sind anhand der unten genannten Quellen und Werkzeugausgaben abgeschlossen. Das freigegebene Offline-Installationspaket wurde ergänzt; Produktivquellen, Buildkonfigurationen, Zielhardware, vorhandene Backups und installierte Firmware blieben unverändert.

## Phasenstatus

| Phase | Status | Nachweis |
|---|---|---|
| Phase 0 – Bestandsaufnahme und Dokumentation | `DONE` | Repository und Werkzeuge lesend geprüft; vier freigegebene Dokumente angelegt |
| Phase 1 – ESP-IDF qualifizieren | `DONE` | `README.md`, `main/idf_component.yml`, `tools/install-setup.sh` und `dependencies.multiflex.lock`: 5.5.x, reproduzierbar 5.5.5 |
| Phase 2 – Quellcodeanalyse | `DONE` | CodeGraph-Index vollständig; Start-, Hardware-, OTA- und MultiFlex-Pfade analysiert und am Originalcode verifiziert |
| Phase 3 – Hardwarevergleich | `DONE` | Vollständige Matrix erneut an offiziellen Guition-Boarddateien geprüft; ST77916 erfordert ein eigenes Panelbackend, Mikrofon und SD sind dagegen kompatibel |
| Phase 4 – MAC-/Geräteidentifikation | `DONE` | Keine lokale Firmware-/MultiFlex-/OTA-MAC-Sperre; der in Phase 5 zusätzlich belegte offizielle Browser-Provisionierer prüft RF.Guru-Geräte dagegen vor dem Schreiben per MAC |
| Phase 5 – Bootloader/Partitionierung | `DONE` | Vollständiges S3-/Companion-Layout, Bootloader-, OTA-, Signatur-, Varianten- und Wiederherstellungskonzept dokumentiert; offizielle MultiFlex-Datei binär und gegen Manifest bestätigt |
| Phase 6 – Installationsartefakte offline qualifizieren | `DONE` | Offizielle Setup-, MultiFlex- und Companion-Artefakte samt Bench-Sätzen und Manifesten vollständig zusammengestellt; SHA-256, ESP-Imageheader, RSA-Signaturblöcke, Partitionstabellen und Profilgrenzen offline bestanden |
| Phase 7 – Build/Offline-Test | `BLOCKED` | Buildfreigabe fehlt |
| Phase 8 – Hardwaretest | `BLOCKED` | Separate Hardware-/Flashfreigabe erforderlich |

## Bestätigte Ergebnisse

- Repository: `D:\DOKU\GURU\VFO-Knob-1`, Branch `main`
- Ausgangs-HEAD: `545b5bc`, Tag `v1.34.2`
- `CONFIRMED`: Es sind keine Git-Remotes eingerichtet; `main` besitzt keine Upstream-Zuordnung. Die früheren GitHub-Remotes `origin` und `upstream` wurden am 2026-12-07 nach ausdrücklicher Freigabe entfernt.
- RTK `1.0.1` ist verfügbar; automatischer globaler Hook nicht installiert.
- CodeGraph `1.6.2` ist als CLI und MCP verfügbar. Der lokale Index ist vollständig: 509 Dateien, 14.504 Knoten und 49.322 Kanten; keine ausstehenden Änderungen oder Referenzen.
- ESP-IDF `v6.0.3` ist unter `D:\Tools\Espressif\v6.0.3\esp-idf` vorhanden.
- Das Projekt erlaubt laut `main/idf_component.yml` nur ESP-IDF `>=5.5,<6.0`; alle geprüften Lock-Dateien wurden mit 5.5.5 aufgelöst. ESP-IDF 6.0.3 ist für den unveränderten Stand nicht zugelassen.
- Relevante Komponenten umfassen `board`, `hal_encoder`, `hal_touch`, `panel`, `ota` und `flex_client`.
- `app_main()` initialisiert NVS/Einstellungen, Webkonfiguration und OTA vor Board, Power, Panel, Touch, UI, Encoder und Audio. Der Radio-Client wird später über die gemeinsame `radio.h`-Schnittstelle gestartet.
- MultiFlex wählt in `CMakeLists.txt` ausschließlich `flex_client`; dessen `radio_start()` startet Codec- und Flex-Task, LAN-Discovery und optional SmartLink.
- Das RF.Guru-Display wird tatsächlich über den SH8601-Treiber mit 360×360 RGB565 und QSPI initialisiert. `board_pins.h` bezeichnet es widersprüchlich als ST77916. Phase 3 löst den Hardwarevergleich auf: Guition veröffentlicht ST77916, RF.Guru kompiliert für Waveshare dagegen SH8601; der irreführende Kommentar bleibt ein später zu bereinigender interner Dokumentationskonflikt.
- Touch verwendet CST816S/CST816D-kompatiblen Code über I2C-Adresse `0x15`; der Encoder besteht aus zwei unabhängigen aktiven Low-Kontakten und ist kein Quadraturgeber.
- Der zweite ESP32 ist über UART mit S3-GPIO38/GPIO48 bei 2.000.000 Baud angebunden und übernimmt Companion-/Bluetooth-Funktionen sowie eigene OTA-Kommunikation.
- RF.Guru verwendet einen ESP-IDF-Bootloader ohne eigenes `bootloader_components`-Verzeichnis. Der Installer ordnet beim S3 Bootloader `0x0`, Partitionstabelle `0x8000` und App `0x20000` zu.
- `partitions.csv` definiert NVS ab `0x9000`, OTA-Daten ab `0xf000`, `ota_0` ab `0x20000` und `ota_1` ab `0x320000`, jeweils 3 MiB.
- App-Images werden ohne Secure Boot signiert geprüft; OTA-Rollback ist aktiviert. `esp_ota_end()` prüft das Image/die RSA-Signatur, anschließend wird nur das passende Produkt als Bootpartition gesetzt.
- `docs/multiflex.md` beschreibt unter anderem SmartLink-TLS und Zertifikat-Pinning. Dies ist kein Nachweis einer MAC-Whitelist.
- Bekannte MAC-Adressen: ESP32-S3 `44:BD:8D:6E:43:E0`, ESP32-U4WDH `48:3F:DA:D2:AA:30`.
- Eine lokale MAC-Adresssperre ist nach vollständiger Quellcodesuche nicht vorhanden. Die einzigen MAC-Verwendungen im MultiFlex-Build dienen SD-Karten-Zuordnung, lokaler USB-Identifikation und einer seriellen WLAN-Auskunft.

## Phase 3 – Hardware-Kompatibilitätsmatrix

Bewertung: `COMPATIBLE` bedeutet, dass die für RF.Guru relevante Funktion und elektrische/programmatische Schnittstelle übereinstimmt. `DIFFERENT` bezeichnet einen bestätigten, umsetzungsrelevanten Unterschied. `UNKNOWN` bedeutet, dass Primärquellen fehlen oder ein Quellenkonflikt nicht auflösbar ist. `NOT_APPLICABLE` wäre eine nachweislich nur einseitig vorhandene Funktion; ein solcher Fall ist für die aufgeführten Bereiche nicht bestätigt.

Die offizielle Guition-Boarddefinition ist eine Primärquelle, bezeichnet `jc3636k518` in `board_info.yaml` aber ausdrücklich als „hardware unverified“. Ihre Detailpins werden deshalb als `INFERRED`, nicht als auf Zielhardware `CONFIRMED`, eingestuft. Hersteller-Produktdaten, RF.Guru-Originalcode und der dokumentierte Radio-Live-Hardwaretest werden davon getrennt bewertet.

| Bereich | RF.Guru / Waveshare ESP32-S3-Knob-Touch-LCD-1.8 | Guition JC3636K518C_I_YR1 | Kompatibilität | Nachweis und Befundstatus |
|---|---|---|---|---|
| ESP32-S3 | ESP32-S3R8 | ESP32-S3R8, vorhandenes Gerät zuvor als Revision 0.2 identifiziert | `COMPATIBLE` | `CONFIRMED`: beide Hersteller nennen ESP32-S3R8; Guition-Produktseite und Modellauswahl beziehen sich auf die exakte YR1-Variante. |
| Flash | 16 MB, QIO, 80 MHz | 16 MB; offizielle Boarddefinition: QIO, 80 MHz | `COMPATIBLE` | `CONFIRMED` für 16 MB durch beide Hersteller; RF.Guru `sdkconfig.defaults:8-13`; `INFERRED` für Guition Mode/Takt aus `sdkconfig.defaults.board`, da die Boarddefinition selbst „hardware unverified“ meldet. |
| PSRAM | 8 MB Octal/OPI, 80 MHz | 8 MB; offizielle Boarddefinition: Octal, 80 MHz | `COMPATIBLE` | `CONFIRMED` für 8 MB durch beide Hersteller; RF.Guru `sdkconfig.defaults:14-16`; `INFERRED` für Guition Mode/Takt aus `sdkconfig.defaults.board`. Frühere Community-Angaben „Quad“ sind damit `CONFLICT`, aber nicht maßgeblich. |
| Displaycontroller | RF.Guru kompiliert SH8601-Treiber und SH8601-Init-Tabelle | ST77916 mit eigener veröffentlichter Init-Tabelle | `DIFFERENT` | `CONFIRMED`: `components/panel/panel.c:77-99`, `components/panel/sh8601_init_cmds.c` und `components/panel/idf_component.yml`; Guition-Produktseite, `board_devices.yaml`, `setup_device.c` und `lcd_init_commands.h`. Der Kommentar „ST77916“ in `board_pins.h:13-20` widerspricht dem tatsächlich gebauten RF.Guru-Backend und wird als `CONFLICT` geführt. |
| Displayauflösung | 360 × 360 | 360 × 360 | `COMPATIBLE` | `CONFIRMED`: `board_pins.h:22-23`, beide Herstellerseiten und Guition `board_devices.yaml`. |
| Displaybus | QSPI über SPI2, RF.Guru 40 MHz | QSPI über SPI1, offizielle Guition-Vorgabe 80 MHz | `COMPATIBLE` | `CONFIRMED` für denselben QSPI-Transport; RF.Guru `board_pins.h:21,39` und `panel.c:61-96`; Guition `board_peripherals.yaml`/`board_devices.yaml`. Hostnummer und Standardtakt sind Softwareparameter, keine abweichende Verdrahtungsart; 40-MHz-Betrieb auf Guition bleibt bis zum Hardwaretest `UNKNOWN`. |
| Display-GPIOs | CS14, CLK13, D0–D3 15/16/17/18, RST21 | identisch | `COMPATIBLE` | `CONFIRMED` für RF.Guru durch `board_pins.h:24-30`; `INFERRED` für Guition aus den offiziellen `board_peripherals.yaml` und `board_devices.yaml`. |
| Hintergrundbeleuchtung | GPIO47, LEDC/PWM, 50 kHz | GPIO47, LEDC/PWM, offizielle Vorgabe 5 kHz | `COMPATIBLE` | `CONFIRMED` für RF.Guru durch `board_pins.h:31` und `panel.c:28-55`; `INFERRED` für Guition durch `board_peripherals.yaml`. PWM-Frequenz und Auflösung unterscheiden sich in der Software, die elektrische Funktion und Polarität stimmen überein. |
| Touchcontroller | CST816-kompatibel, 7-Bit-Adresse `0x15` | CST816S, offizielle Boarddatei verwendet linksverschoben `0x2A` = 7-Bit `0x15` | `COMPATIBLE` | `CONFIRMED` für RF.Guru durch `board_pins.h:52,55-56` und `hal_touch.c`; `CONFIRMED` für Controllerfamilie durch Guition-Produktseite, `INFERRED` für Adresse aus `board_devices.yaml`; Radio Live bestätigt Touch praktisch. |
| Touch-GPIOs | SDA11, SCL12, INT9, RST10 | SDA11, SCL12, RST10; Herstellerbeispiel nennt zusätzlich INT9 | `COMPATIBLE` | `CONFIRMED` für RF.Guru `board_pins.h:48-56`; `INFERRED` für Guition aus offizieller Boarddefinition und Herstellerbeispiel. Guition Board Manager pollt ohne INT (`int_gpio_num: -1`), daher ist INT9 nicht durch diese Quelle verifiziert. |
| I²C | I2C0, SDA11/SCL12, 400 kHz; Touch `0x15`, Haptik erwartet `0x5A` | I2C0, SDA11/SCL12, 400 kHz für Touch; Haptikgerät offen | `COMPATIBLE` | `CONFIRMED` für RF.Guru `board_pins.h:47-53`; `INFERRED` für Guition durch `board_peripherals.yaml`. Die Bewertung gilt für den Bus und Touch; Haptik wird separat bewertet. |
| Drehring und Encoder | GPIO8 rechts/GPIO7 links; zwei unabhängige aktive-Low-Kontakte, kein Quadraturdecoder | GPIO8/GPIO7; Radio Live bestätigt Ringbetrieb auf einem K518; Hardwareberichte beschreiben ebenfalls getrennte Richtungsimpulse | `COMPATIBLE` | `CONFIRMED` für RF.Guru durch `board_pins.h:58-65` und `hal_encoder.c:25-78`; `CONFIRMED` für Guition-Funktion durch `radio-live-esp32s3/README.txt:49-52`; `INFERRED` für identische Signalform. Ein Oszilloskopnachweis bleibt offen, ist aber keine Voraussetzung für die funktionale Einstufung. |
| Haptik | DRV2605L, I²C `0x5A`, LRA | Herstelleranleitung nennt Motor/Vibration; Controller, Adresse und Beschaltung nicht veröffentlicht | `UNKNOWN` | `CONFIRMED` für Waveshare durch offiziellen Schaltplan und RF.Guru `board_pins.h:53`/`components/hal_haptic`; `UNKNOWN` für Guition. Community-Aussagen widersprechen sich (`CONFLICT`) und ersetzen keinen Schaltplan oder Busnachweis. |
| Audio-I²S | S3 → PCM5100A über BCLK39, WS40, DOUT41; GPIO0 steuert CH445P-Audiomux zum S3 oder zweiten ESP32 | Produktseite nennt Speaker-Treiber; offizielle `jc3636k518`-Boarddefinition enthält kein DAC-Gerät; ältere Beispielangaben deuten auf eine Route über den zweiten ESP32 | `UNKNOWN` | `CONFIRMED` für Waveshare durch offiziellen Schaltplan, `board_pins.h:68-79` und `audio_out.c:434-488`; `UNKNOWN` für Guition-S3-Route, Mux und Pins. Eine abweichende Verdrahtung ist plausibel, aber nicht bestätigt. |
| Mikrofon | PDM über I2S0: CLK45, DATA46 | offizielle Boarddefinition: PDM-zu-PCM über I2S0, CLK45, DATA46 | `COMPATIBLE` | `CONFIRMED` für RF.Guru durch Waveshare-Schaltplan, `board_pins.h:82-83` und `audio_in.c:259-290`; `INFERRED` für Guition aus `board_peripherals.yaml`/`board_devices.yaml`. Die frühere Standard-I²S-Annahme ist durch die neuere offizielle Definition widerlegt. |
| Zweiter ESP32 | ESP32-U4WDH für Classic Bluetooth, Audio und Companion-Firmware | ESP32 zusätzlich zum ESP32-S3; vorhandenes Gerät zuvor als ESP32-U4WDH v3.1 identifiziert | `COMPATIBLE` | `CONFIRMED` für das Vorhandensein und den Chiptyp durch Herstellerangaben und Bestandsaufnahme. Gleiche Firmware, Audiofunktion und UART-Protokoll sind damit nicht bestätigt. |
| Companion-UART | S3 TX38/RX48, UART1, 2.000.000 Baud | interne S3↔ESP32-Verbindung und Baudrate nicht offiziell dokumentiert | `UNKNOWN` | `CONFIRMED` für RF.Guru durch Waveshare-Schaltplan, `board_pins.h:90-91`, `bt_link_proto.h:38` und `bt_link.c:1962-2010`; `UNKNOWN` für Guition. GPIO48 wird in widersprüchlichen Fremdquellen auch als Audio-Mute genannt (`CONFLICT`). |
| SD-Karte | 4-Bit-SDMMC: CLK4, CMD3, D0–D3 5/6/42/2 | offizielle Boarddefinition: derselbe 4-Bit-SDMMC-Bus und dieselben Pins | `COMPATIBLE` | `CONFIRMED` für RF.Guru durch Waveshare-Schaltplan, `board_pins.h:96-101` und `sd_cache.c:60-75`; `INFERRED` für Guition durch `board_devices.yaml`. Die frühere Behauptung einer Display-/SD-Pinteilung stammt aus einem widersprüchlichen Beispiel und wird verworfen. |
| Stromversorgung | USB-C/5 V, Li-Ion-Anschluss, Laden und 3,3-V-Regelung | 5 V, Akkuunterstützung, etwa 1,3 W | `COMPATIBLE` | `CONFIRMED` auf Funktionsebene durch beide Hersteller. Regler-, Lade-, Schutz- und Einschaltbeschaltung des Guition sind ohne Schaltplan `UNKNOWN`; die Bewertung behauptet keine Schaltungsgleichheit. |
| Batterieüberwachung | GPIO1/ADC1 über 10-kΩ/10-kΩ-Teiler, RF.Guru multipliziert Messwert mit 2 | Akkuunterstützung bestätigt; Mess-GPIO, Teiler und Kalibrierung nicht veröffentlicht | `UNKNOWN` | `CONFIRMED` für Waveshare durch offiziellen Schaltplan, `board_pins.h:104-107` und `board_power.c:35-70`; `UNKNOWN` für Guition. Batterieanzeige darf nicht ungeprüft aktiviert werden. |

Keine Zeile ist `NOT_APPLICABLE`: Für keine der geforderten Funktionen ist belastbar nachgewiesen, dass sie auf einer Seite grundsätzlich fehlt.

### Quellenbasis und Quellenhierarchie

- [Offizielle Guition-Produktseite](https://www.guition.com/esp32-display-module/esp32-display-module) und [Modellauswahl](https://www.guition.com/sn/model-selection): exakte Variante `JC3636K518C_I_YR1`, S3R8 plus ESP32, 16 MB Flash, 8 MB PSRAM, 360×360, ST77916, CST816, QSPI und Funktionsausstattung.
- [Offizielle Guition-Anleitung](https://www.guition.com/icms/upload/fb081940d6fc11f09850077a33e1404f/FTPData/UEditor/file/2026121/1768961095200/JC3636K518%20Instructions-EN.pdf): 5 V, Motor/Vibration, Audio, Mikrofon, TF und Akku; das Dokument benennt im Inhalt teilweise `JC3636K518C_I_W` statt YR1 und ist deshalb kein alleiniger Pinbeleg.
- Offizielle Guition-ESP-IDF-Boarddefinition, Commit `2a23cbc00ab7b43d363325b51f2c15144b4d8b9a`: [`board_info.yaml`](https://github.com/Guition-JC/Guition/blob/2a23cbc00ab7b43d363325b51f2c15144b4d8b9a/components/board/guition_boards/jc3636k518/board_info.yaml), [`board_peripherals.yaml`](https://github.com/Guition-JC/Guition/blob/2a23cbc00ab7b43d363325b51f2c15144b4d8b9a/components/board/guition_boards/jc3636k518/board_peripherals.yaml), [`board_devices.yaml`](https://github.com/Guition-JC/Guition/blob/2a23cbc00ab7b43d363325b51f2c15144b4d8b9a/components/board/guition_boards/jc3636k518/board_devices.yaml), [`sdkconfig.defaults.board`](https://github.com/Guition-JC/Guition/blob/2a23cbc00ab7b43d363325b51f2c15144b4d8b9a/components/board/guition_boards/jc3636k518/sdkconfig.defaults.board), [`setup_device.c`](https://github.com/Guition-JC/Guition/blob/2a23cbc00ab7b43d363325b51f2c15144b4d8b9a/components/board/guition_boards/jc3636k518/setup_device.c) und [`lcd_init_commands.h`](https://github.com/Guition-JC/Guition/blob/2a23cbc00ab7b43d363325b51f2c15144b4d8b9a/components/board/guition_boards/jc3636k518/lcd_init_commands.h). Diese Primärquelle ist für Treiber und Pins maßgeblich, aber wegen ihres eigenen Vermerks „hardware unverified“ nur `INFERRED`.
- Offizielle [Waveshare-Produktseite](https://www.waveshare.com/product/esp32-s3-knob-touch-lcd-1.8.htm), [Waveshare-Wiki](https://www.waveshare.com/wiki/ESP32-S3-Knob-Touch-LCD-1.8) und [Schaltplanarchiv](https://files.waveshare.com/wiki/ESP32-S3-Knob-Touch-LCD-1.8/ESP32-S3-Knob-Touch-LCD-1.8-schematic.zip). Das am 2026-12-05 geprüfte ZIP hat SHA256 `BAA5AC1BF75FBBD86A8135B123FF498BD7DB4A5C68184481DB6B82CADBACA0E5`; die fünf Schaltplanbilder bestätigen Display-/Touch-/Encoder-/UART-/SD-/Audio-/Haptik-/Mikrofon-/ADC-Netze.
- RF.Guru-Originalquellen und CodeGraph: maßgeblich für die tatsächlich kompilierte Implementierung. CodeGraph-Status am 2026-12-05: 509 Dateien, 14.504 Knoten, 49.322 Kanten, Index aktuell.
- Lokale Radio-Live-Dokumentation `D:\DOKU\GURU\radio-live-esp32s3\README.txt:49-52`: erkennt das verifizierte K518-Layout; Touch und Ring wurden an einem Guition K518 praktisch bestätigt. Dies beweist keine unbekannten internen Audio-, Haptik- oder Companion-Details.
- Das ältere [Herstellerarchiv `JC3636K518CN_knob_EN.zip`](https://pan.jczn1688.com/directlink/1/HMI%20display/JC3636K518CN_knob_EN.zip), daraus zitierte `pincfg.h`-Fragmente und Community-Konfigurationen sind nachrangig. Wo sie der neueren offiziellen Boarddefinition widersprechen (Mikrofonmodus, SD-Pins, PSRAM-Modus), werden sie als `CONFLICT` dokumentiert und nicht zur Bewertung herangezogen.

### Bestätigte Hardwareunterschiede

- `CONFIRMED`: Displaycontroller und Initialisierung sind verschieden. RF.Guru bindet `esp_lcd_sh8601` ein und ruft `esp_lcd_new_panel_sh8601()` mit `vfo_sh8601_init_cmds` auf; Guition bindet `espressif/esp_lcd_st77916 == 2.0.2` ein, ruft `esp_lcd_new_panel_st77916()` auf und liefert eine andere, controllerspezifische Init-Tabelle.
- `CONFIRMED`: Die veröffentlichten Standard-Pixeltakte unterscheiden sich (RF.Guru 40 MHz, Guition 80 MHz). Das ist ein Konfigurationsunterschied, kein anderer Bus; die für das Guition sichere Untergrenze ist ohne Hardwaretest offen.
- Keine weitere zwingende Hardwareabweichung ist mit der derzeitigen Quellenlage bestätigt. Insbesondere Mikrofon und SD sind nach der neuen Primärquelle kompatibel.

### Offene Fragen

- Welcher Haptikcontroller mit welcher I²C-Adresse und Motorart ist im YR1 bestückt?
- Kann der S3 den Audio-DAC über GPIO39/40/41 und einen GPIO0-Mux treiben, oder liegt Audio ausschließlich am zweiten ESP32?
- Auf welchen S3-GPIOs und mit welcher Baudrate ist der zweite ESP32 angebunden; versteht er das RF.Guru-Companion-Protokoll?
- Liegt die Batteriespannung am Guition ebenfalls über einen 1:2-Teiler an GPIO1/ADC1?
- Funktioniert der ST77916 des konkreten YR1 bei 40 MHz stabil, oder benötigt das Guition-Profil 80 MHz?
- Sind DRV2605, Audio-Umschaltung, Companion-UART und Batterie-ADC im funktionierenden Radio-Live-Image aktiv oder lediglich deaktiviert/optional? Das Binärimage und die README belegen diese internen Pfade nicht.

### Reicht `board_pins.h` aus?

Nein. Für die bestätigten Grundfunktionen sind die GPIOs weitgehend identisch; eine reine Änderung in `board_pins.h` würde aber weiterhin den falschen Displaytreiber und die falsche Init-Tabelle bauen. Mindestens erforderlich sind:

1. Boardauswahl in `CMakeLists.txt` (zum Beispiel `VFO_BOARD=waveshare_knob|guition_k518`) und klar abgegrenzte Compile-Definitionen.
2. Getrennte Board-/Featureprofile unter `components/board/include/`; die bestätigten gemeinsamen GPIOs können aus einer gemeinsamen Basis kommen.
3. Controller-Auswahl in `components/panel/panel.c`, getrennte SH8601-/ST77916-Init-Tabellen sowie angepasste Abhängigkeiten in `components/panel/CMakeLists.txt` und `components/panel/idf_component.yml`.
4. Guition-Featureflags für die noch offenen Funktionen. `components/audio/audio_out.c`, `components/bt_link/bt_link.c`, `components/hal_haptic` und `components/board/board_power.c` dürfen für Guition erst nach zusätzlichem Nachweis aktiviert werden.

Nach heutigem Stand sind **keine** Treiberänderungen an `components/audio/audio_in.c`, `components/hal_touch/hal_touch.c`, `components/hal_encoder/hal_encoder.c` oder `components/sd_cache/sd_cache.c` begründet. Diese Backends sollen mit Guition-Profil wiederverwendet und später hardwareseitig geprüft werden.

### Voraussichtlich betroffene Komponenten und Quelldateien

| Umfang | Komponenten/Dateien | Begründung |
|---|---|---|
| zwingend | `CMakeLists.txt` | Auswahl einer wartbaren Boardvariante statt Überschreiben des Waveshare-Profils |
| zwingend | `components/board/include/board_pins.h` und neue Guition-/gemeinsame Profilheader | Pins und Featureverfügbarkeit boardabhängig abgrenzen, obwohl viele Werte gleich sind |
| zwingend | `components/panel/panel.c`, `components/panel/CMakeLists.txt`, `components/panel/idf_component.yml`, neue ST77916-Init-Quelldatei | ST77916 statt SH8601 auswählen und offizielle Guition-Init-Tabelle verwenden |
| bedingt/offen | `components/audio/audio_out.c` | nur nach Nachweis der DAC-/Mux-Route |
| bedingt/offen | `components/bt_link/bt_link.c`, gegebenenfalls `companion/` | nur nach Nachweis von UART-Pins, Baudrate und Protokoll |
| bedingt/offen | `components/hal_haptic/*` | nur nach Identifikation des Guition-Haptikcontrollers |
| bedingt/offen | `components/board/board_power.c` | nur nach Nachweis von ADC-Pin und Teiler |
| voraussichtlich unverändert | `components/audio/audio_in.c`, `components/hal_touch/hal_touch.c`, `components/hal_encoder/hal_encoder.c`, `components/sd_cache/sd_cache.c`, `sdkconfig.defaults` | offizielle Guition-Konfiguration stimmt mit RF.Guru überein; Hardwaretest steht dennoch aus |

### Vorgeschlagene Guition-Anpassung

- Separate Variante `guition_k518`; Waveshare bleibt unverändert Standard.
- Gemeinsame Pinbasis für die bestätigten identischen Netze, getrennte Controller- und Featureauswahl.
- Eigenes ST77916-Panelbackend auf Basis der offiziellen Guition-Abhängigkeit und Init-Tabelle; keine Umdeutung des SH8601-Treibers.
- PDM-Mikrofon, Touch, Richtungsimpuls-Encoder und 4-Bit-SDMMC zunächst unverändert wiederverwenden.
- Audioausgang, Companion-Link, Haptik und Batterieanzeige im Guition-Profil zunächst deaktiviert/optional halten, bis jede Funktion separat belegt und freigegeben ist.

## Phase 4 – MAC-Adressen und Geräteautorisierung

### Untersuchungsumfang und Bewertungsmaßstab

CodeGraph wurde zuerst für die Aufrufpfade verwendet; konkrete Treffer wurden mit RTK und Originalquellen verifiziert. Gesucht wurden die bekannten MAC-Adressen, ESP-IDF-MAC-/eFuse-APIs, Listen- und Lizenzbegriffe, Hardware-IDs, Seriennummern, Signatur- und OTA-Pfade. `CONFIRMED` bedeutet direkt im vorhandenen Code oder in einer Primärquelle belegt, `INFERRED` eine daraus nachvollziehbar abgeleitete Auswirkung, `UNKNOWN` eine nicht einsehbare serverseitige Eigenschaft. Es wurde kein Serverkonto benutzt, keine Registrierung ausgelöst und kein Endpunkt mutierend angesprochen.

Die beiden bekannten Werte `44:BD:8D:6E:43:E0` und `48:3F:DA:D2:AA:30` kommen in keiner Produktivquelle vor. Es gibt keinen Aufruf zum Setzen oder Überschreiben der Basis-, WiFi- oder Bluetooth-MAC.

### Mechanismenmatrix

| Mechanismus | Quelldatei und Aufrufpfad | Zweck der Prüfung beziehungsweise Identifikation | Auswirkung auf Guition | Befund |
|---|---|---|---|---|
| SD-Einstellungskarte an S3-MAC gebunden | `kv_init()` liest die eFuse-MAC in `components/kvstore/kv.c:550-557`; `write_slot()` schreibt sie in den Kartenheader (`components/kvstore/kv_writer.c:43-55`); `card_load()` vergleicht Header und aktuelle MAC (`components/kvstore/kv.c:393-489`). Webpfad: `card_post()` → `kv_card_use()` in `components/webcfg/webcfg.c:988-1025` | Verhindert, dass Einstellungen eines anderen Knopfs ungefragt übernommen werden. Bei Abweichung läuft das Gerät mit NVS weiter; die Seite bietet „Use these settings“ oder „Start fresh“ (`components/webcfg/www/index.html:1237-1244`). | Eine vom Waveshare übernommene SD-Karte wird als fremd erkannt. Das ist eine Daten-Sicherheitsabfrage, keine Firmware- oder Funk-Sperre. Regulär auf der Seite übernehmen oder neu initialisieren. | `CONFIRMED` |
| Serielle WLAN-Auskunft | `console_task()` → `con_wifi("hello")` → `esp_efuse_mac_get_default()` in `main/app_main.c:802-877,975-1013` | Gibt Firmware, Version, S3-MAC, WLAN und IP nur auf den lokalen USB-Serial-JTAG-Befehl `@wifi hello` zurück. | Zeigt die werkseitige Guition-MAC; keine Vergleichsliste und kein Abbruchpfad. | `CONFIRMED` |
| USB-NCM-Identität | `usb_net_init()` in `components/usb_net/usb_net.c:55-62,293-330`: eFuse-MAC als USB-Serienstring; abgeleitete lokal administrierte Ethernet-MAC für NCM | Eindeutige USB-Seriennummer und kollisionsfreie lokale Netzwerkadresse. Die eFuse-MAC selbst wird nicht geändert. | Funktioniert mit jeder legitimen Guition-MAC. Die abgeleitete NCM-Adresse ist lokale Schnittstellenkonfiguration, keine Gerätefreigabe. | `CONFIRMED` |
| TailChaser-/MicroLink-Namen | `default_name()` in `components/tailchaser_client/tailchaser_client.c:230-269` und `tc_web.c:163-168`; `microlink_init()`/`microlink_default_device_name()` in `components/microlink/src/microlink.c:509-527,1025-1036` | MAC-Suffix nur als überschreibbarer Gerätename für die TailChaser-/Tailscale-Variante. | Für MultiFlex nicht kompiliert: `CMakeLists.txt:83-84,118-127` wählt `flex_client` und schließt `tailchaser_client`/`microlink` aus. Keine Guition-Maßnahme. | `NOT_APPLICABLE` für MultiFlex, Quellverwendung `CONFIRMED` |
| MAC-Whitelist/-Blacklist | Vollständige Suche nach beiden bekannten MACs, MAC-APIs und `whitelist`/`blacklist`/`allowlist`/`denylist`; die einzigen Allowlists liegen in der für MultiFlex ausgeschlossenen MicroLink-Netzwerkkomponente | MicroLink-Listen filtern Tailnet-Peers, nicht ESP32-Geräte. | Keine lokale RF.Guru-Geräteliste und keine OUI-Prüfung. | `CONFIRMED` für vorhandenen Quellstand |
| Lokale Lizenz-/Aktivierungsprüfung | `README.md:1378-1389`, `LICENSE`; keine produktive Aktivierungs- oder Lizenzprüffunktion gefunden | Apache-2.0 erlaubt Nutzung und Änderung; es gibt keinen Runtime-Lizenzzustand. | Eigener `guition_k518`-Build ist lizenzseitig zulässig, unter Einhaltung von `LICENSE`/`NOTICE`. | `CONFIRMED` |
| MultiFlex über LAN | `CMakeLists.txt:83-84` → `flex_client`; `radio_start()` in `components/flex_client/flex_client.c:2491-2548` initialisiert den Client. Der LAN-Pfad benutzt Radioadresse und Flex-API-Station/Client-ID, keine Knopf-MAC. | Verbindung direkt zum FlexRadio im LAN. Die im Flex-Protokoll verwendeten Begriffe „registered“ und `client_id` bezeichnen eine Radio-Client-Session beziehungsweise Station, keine RF.Guru-Hardwarefreigabe. | Mit werkseitiger Guition-MAC grundsätzlich unabhängig von RF.Guru-Geräteregistrierung. | `CONFIRMED` |
| SmartLink-Konto und Radioliste | `radio_start()` → `sl_init()`/`sl_open()` (`flex_client.c:2516-2524`, `smartlink.c:727-768`) → `auth0()` (`smartlink.c:317-384`) → `run()` (`smartlink.c:505-620`) | Auth0 liefert ein Token; `application register ... token=` fragt die zum Konto gehörenden Radios ab. `application connect serial=` wählt die **FlexRadio-Seriennummer**. | Erfordert für Fernbetrieb ein reguläres SmartLink-Konto und ein diesem Konto zugeordnetes FlexRadio. Weder S3- noch U4WDH-MAC werden übertragen. Dies ist eine FlexRadio-, keine RF.Guru-Gerätebeschränkung. | Lokal `CONFIRMED`; tatsächliche Serverregeln außerhalb des dokumentierten Protokolls `UNKNOWN` |
| SmartLink-Zertifikatbindung | `run()` berechnet den SHA-256-Fingerprint des selbstsignierten Radio-Zertifikats und vergleicht ihn mit dem je Radio-Seriennummer gespeicherten Pin (`smartlink.c:579-605`); `sl_open()` speichert ihn bei Erstkontakt (`smartlink.c:727-759`) | Schutz gegen unerwarteten Zertifikatswechsel des FlexRadios. | Unabhängig vom Guition. Bei legitimem Zertifikatswechsel erneut regulär bei SmartLink anmelden; Pinning nicht entfernen. | `CONFIRMED` |
| OTA-Releasekanal | `ota_init()` in `main/app_main.c:4637-4640` und `components/ota/ota.c:1379-1385`; Root `raw.githubusercontent.com/Guru-RF/VFO-Knob/firmware/firmware/` in `ota.c:26-50`; `ota_run()` in `ota.c:778-978` | Öffentlicher Manifest-/Image-Download. Kanal und Zulässigkeit werden aus `esp_app_desc.project_name`/Radiovariante abgeleitet; kein Konto, Token, MAC- oder Serienparameter (`components/ota/include/ota.h:8-15`). | Die Guition-MAC beeinflusst den Feed nicht. Ein Boardname `guition_k518` darf die erwartete MultiFlex-Produktidentität nicht unbeabsichtigt ändern; Board und Radiovariante sind getrennte Dimensionen. | `CONFIRMED` |
| S3-Image- und Produktprüfung | Download: `ota_run()` → `esp_https_ota_finish()` und `same_product()` (`ota.c:920-949`); Upload: `ota_upload_begin()` → `esp_ota_end()` → `upload_is_wanted()` (`ota.c:1122-1225`) | RSA-3072-Signatur/Abbildvalidität und passender `project_name`; Rollback ist aktiv (`sdkconfig.defaults:119-126`). | Keine MAC-Bindung. Ein eigener initialer Build benötigt einen eigenen Signaturschlüssel; Folge-OTAs müssen mit derselben Vertrauenskette signiert sein. | `CONFIRMED` |
| Boot-/eFuse-Bindung | `README.md:1033-1038`; Projektdefaults setzen `CONFIG_SECURE_SIGNED_APPS_NO_SECURE_BOOT` und Updateprüfung, aber weder Hardware-Secure-Boot noch Signaturprüfung bei jedem Boot (`sdkconfig.defaults:115-126`) | Schutz des OTA-Updatepfads, nicht physische Hardwarebindung. | Grundsätzlich kann ein eigener signierter Build regulär per Kabel installiert werden; ein Build/Flash-Nachweis ist erst in späteren Phasen zulässig. Keine eFuse- oder MAC-Anpassung erforderlich. | `CONFIRMED` für Defaults; endgültige erzeugte Konfiguration erst in Phase 5/7 |
| Privater OTA-Schlüssel | `tools/release.sh:89-120` verlangt `ota_signing_key.pem` und verifiziert vor Veröffentlichung; kein `.pem`/Schlüssel ist versioniert | Kontinuität der bestehenden RF.Guru-OTA-Vertrauenskette. Laut Espressif wird bei signierten Updates ohne Hardware-Secure-Boot der Public Key des laufenden Images zur Prüfung des neuen Images verwendet. | Ein selbst gebauter Guition-Stand kann nicht mit dem nicht vorhandenen RF.Guru-Privatschlüssel signiert werden. Regulärer Weg ist eine eigene gesicherte Schlüssel-/Feed-Kette oder ein vom Schlüsselinhaber offiziell signiertes Image; kein Umgehen der Prüfung. | `CONFIRMED`; Verfügbarkeit einer offiziellen Guition-Signierung `UNKNOWN` |
| Companion-Image | S3-Vorprüfung `ota_companion_image_ok()` in `components/ota/ota.c:201-224`; Übertragung über UART; Companion `begin()` → `upd_task()` → `esp_ota_end()`/Projektvergleich in `companion/main/upd.c:525-687,748-805`; Companion-Defaults `companion/sdkconfig.defaults:43-55` | ESP32-Chiptyp, Imageform, Hash, `vfo-knob-companion`, RSA-Signatur gegen das laufende Companion-Image und Rollback. | Keine U4WDH-MAC-Prüfung. Ob Guition-UART und Companion-Protokoll kompatibel sind, bleibt eine Hardwarefrage aus Phase 3, keine Autorisierungsfrage. | `CONFIRMED` für RF.Guru-Code; Guition-Link `UNKNOWN` |
| Entwurf eines RF.Guru-Logdienstes | Nur `LOGSERVICE.md:201-224`: Registrierung mit zufälliger Knopf-ID, E-Mail und Token; ausdrücklich nie MAC. Keine Implementierung/Endpoint-Zeichenfolge in den Produktkomponenten gefunden. | Vorgesehene freiwillige Berichtseinreichung, nicht Firmwarefreigabe. | Im untersuchten MultiFlex-Quellstand kein Laufzeitmechanismus. Selbst bei späterer Implementierung wäre laut Entwurf die zufällige ID, nicht die MAC, maßgeblich. | Dokumententwurf `CONFIRMED`, Server und Implementierung `UNKNOWN` |

### Lokale und serverseitige Autorisierung getrennt

- **Lokal `CONFIRMED`:** Keine MAC-Whitelist, OUI-Prüfung, Lizenzaktivierung oder Gerätefreigabeliste. Die SD-Karten-MAC-Abweichung blockiert nur das automatische Einlesen fremder Einstellungen und besitzt einen vorgesehenen Besitzerentscheid.
- **RF.Guru-OTA `CONFIRMED`:** Öffentlich lesbarer GitHub-Kanal ohne Gerätetoken. Akzeptanz beruht auf Image-Signatur und Produktname, nicht auf Geräteidentität.
- **FlexRadio-LAN `CONFIRMED`:** Keine RF.Guru-Registrierung. Radio-Client-ID/Station sind Sitzungsidentitäten im FlexRadio-Protokoll.
- **SmartLink `CONFIRMED`:** Konto-Token, FlexRadio-Seriennummer und Radio-Zertifikat sind relevant. Die offizielle FlexRadio-Anleitung verlangt, das Radio regulär einem SmartLink-Konto zuzuordnen und den Besitz am Radio zu bestätigen. Eine Guition-/Knopf-MAC wird im analysierten Clientprotokoll nicht gesendet.
- **Serverintern `UNKNOWN`:** Nicht öffentliche Regeln von Auth0, SmartLink oder GitHub können aus lokalem Quellcode nicht vollständig ausgeschlossen werden. Es gibt jedoch keinen überprüfbaren Hinweis auf eine RF.Guru- oder Guition-Geräteliste. Ein fehlender Hinweis wird nicht als Beweis über unbekannten Servercode ausgegeben.

### Selbst kompilierter MultiFlex-Build auf Guition

`INFERRED`, mit hoher technischer Sicherheit: Ein selbst kompilierter MultiFlex-Build kann mit der unveränderten werkseitigen S3-MAC des Guition betrieben werden. Die MAC ist kein Parameter von LAN-MultiFlex, SmartLink oder OTA-Produktprüfung. Der Build muss weiterhin `vfo-knob-multiflex` als Radio-/Produktidentität tragen; `guition_k518` ist ausschließlich die Boardvariante.

Die Einschränkung liegt nicht in einer Geräteregistrierung, sondern in der Update-Vertrauenskette: Der private RF.Guru-Schlüssel fehlt. Espressif dokumentiert für „Signed App Verification Without Hardware Secure Boot“, dass der Public Key im Signaturblock der laufenden App das neue OTA-Image prüft. Ein per Kabel installiertes, mit eigenem Schlüssel signiertes Ausgangsimage kann deshalb eine eigene Folge-OTA-Kette begründen; es kann nicht ohne passenden privaten Schlüssel in die bestehende RF.Guru-Kette veröffentlichen. Der konkrete Bootloader-/Partitionierungs-/Schlüsselplan gehört in Phase 5 und wird hier nicht umgesetzt.

### Regulärer Integrationsweg für `guition_k518`

1. Werkseitige MAC-Adressen beider ESP32 unverändert lassen; keine Whitelist oder Prüfung modifizieren.
2. `guition_k518` als Boardprofil unter derselben MultiFlex-Produktfamilie führen, damit LAN- und SmartLink-Protokoll sowie `project_name` unverändert fachlich zu MultiFlex gehören.
3. Für LAN-Betrieb das FlexRadio regulär auswählen; keine RF.Guru-Geräteregistrierung ist nachgewiesen.
4. Für Fernbetrieb ein reguläres FlexRadio-SmartLink-Konto verwenden und das **Radio** nach offizieller Anleitung dem Konto zuordnen. Das Guition selbst wird nicht registriert.
5. Für eigene Releases eine eigene geschützte RSA-3072-Signatur- und Release-Feed-Kette planen oder beim RF.Guru-Schlüsselinhaber eine offizielle signierte Guition-Variante anfragen. Die vorhandene Signaturprüfung bleibt aktiv.
6. Eine vorhandene RF.Guru-SD-Karte über den vorgesehenen Webdialog übernehmen oder für Guition frisch beginnen.

### Offene Fragen und Grenzen

- Bietet RF.Guru zukünftig eine offiziell signierte `guition_k518`-Variante oder einen dokumentierten Aufnahmeprozess an? Der vorhandene Quellstand enthält dazu keine Aussage.
- Welche finalen Secure-Boot-/Signed-App-Werte entstehen mit ESP-IDF 5.5.5 im konkreten MultiFlex-Build? Die Defaults sind belegt; die erzeugte Konfiguration wird erst in Phase 5/7 geprüft.
- Soll ein eigener Guition-Feed denselben öffentlichen GitHub-Aufbau mit getrenntem Repository/Branch verwenden? Dies ist eine spätere Designentscheidung, keine Voraussetzung für den lokalen Betrieb.
- Der reale SmartLink-Dienst wurde nicht mit Zugangsdaten getestet. Nachgewiesen sind Clientdatenfluss und offizielle FlexRadio-Registrierung; nicht einsehbare serverinterne Regeln bleiben `UNKNOWN`.
- Companion-UART und Guition-U4WDH-Firmware bleiben hardwareseitig offen. Eine MAC- oder Lizenzbindung des Companion-Codes wurde dagegen nicht gefunden.

### Eindeutige Antworten

- **Existiert eine lokale MAC-Adresssperre? – Nein.** Die einzige MAC-Gleichheitsprüfung schützt SD-Einstellungen und besitzt einen regulären Übernahme-/Neuinitialisierungspfad; sie sperrt weder Boot noch MultiFlex.
- **Existiert eine nachweisbare serverseitige Gerätebeschränkung? – Für das Bediengerät nein; für SmartLink ja.** Keine RF.Guru-/Guition-Geräteliste ist nachweisbar. SmartLink beschränkt den Fernzugriff dagegen nachweisbar auf ein authentifiziertes Konto, ein dort registriertes FlexRadio und eine geeignete Radio-Lizenz; diese Beschränkung betrifft das Radio, nicht den Knopf. Unveröffentlichte weitere Serverregeln bleiben `UNKNOWN`.
- **Ist ein selbst kompilierter MultiFlex-Build grundsätzlich unabhängig von einer RF.Guru-Geräteregistrierung? – Ja.** Für LAN vollständig; für SmartLink zusätzlich mit regulärem FlexRadio-Konto und registriertem Radio, aber ohne RF.Guru-Registrierung des Guition.
- **Sind für den Guition zusätzliche Maßnahmen erforderlich? – Ja, aber nicht wegen seiner MAC.** Erforderlich sind das Phase-3-Board-/ST77916-Porting und eine eigene oder offiziell bereitgestellte Signatur-/OTA-Strategie. Für SmartLink gilt nur der normale FlexRadio-Registrierungsweg; eine Guition-Gerätefreigabe ist nicht belegt.

### Externe Primärquellen

- Espressif, [ESP-IDF 5.5 Kconfig: signierte Apps ohne Hardware-Secure-Boot](https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32/api-reference/kconfig-reference.html): `CONFIG_SECURE_SIGNED_APPS_NO_SECURE_BOOT` und automatische Prüfung über OTA-/Image-APIs.
- Espressif, [ESP32-S3 Secure Boot v2 – Signed App Verification Without Hardware Secure Boot](https://docs.espressif.com/projects/esp-idf/en/v5.5.5/esp32s3/security/secure-boot-v2.html): Vertrauenskette vom Public Key des laufenden Images zum neuen OTA-Image und keine Absicherung gegen physischen Flashzugriff.
- FlexRadio, [How to Set Up SmartLink](https://helpdesk.flexradio.com/hc/en-us/articles/27808005218203-How-to-Set-Up-SmartLink): Konto, reguläre Radiozuordnung, Radio-Lizenz und physische Bestätigung am Radio.

## Phase 5 – Bootloader, Partitionierung und OTA

### Umfang, Grenzen und Betreiberentscheidung

Phase 5 war ausschließlich lesend sowie dokumentierend. CodeGraph wurde zuerst für OTA-, Signatur- und Rollback-Aufrufpfade verwendet; RTK und Originalquellen bestätigten Konfigurationen, Skriptbefehle und Layouts. Lokale Binärdateien wurden nur mit `Get-FileHash`, `esptool image_info` und `espsecure signature_info_v2` untersucht. Es gab keinen Build, keinen Zugriff auf COM12/COM13, keinen Flashvorgang und keine Änderung an Radio Live oder Backups.

Die Betreiberentscheidung `DEC-007` behandelt Guition und RF.Guru für die **weitere Entwicklung** als identisch. Sie ist eine freigegebene Planungsannahme, kein neuer technischer Hardwarebefund. Die Phase-3-Matrix, insbesondere der bestätigte Displaycontroller-Unterschied und die offenen Peripheriefragen, bleibt unverändert erhalten. Eine erneute Hardwarevergleichsanalyse wurde nicht durchgeführt.

Bewertungen: `CONFIRMED` ist unmittelbar durch Quelltext, Manifest, Binäranalyse oder Herstellerdokumentation belegt; `INFERRED` ist technisch daraus abgeleitet; `UNKNOWN` konnte ohne Build beziehungsweise Hardwarezugriff nicht abschließend geprüft werden.

### Vorhandene und offizielle Artefakte

| Artefakt | Befund | Nachweis | Status |
|---|---|---|---|
| Vorhandenes MultiFlex-App-Image | `2.560.000` Byte; SHA-256 `81C249E253C881FD800B894F607E36AD528AC137A2FDBDC060CAA852B2548B8E`; ESP32-S3, 16 MB, DIO/80 MHz; Projekt `vfo-knob-multiflex`; Version `v1.34.0`; gebaut am 2026-12-01 mit ESP-IDF `v5.5.5`; Secure Version `0` | `D:\DOKU\GURU\radio-live-esp32s3\vfo-knob-multiflex-1.34.0.bin`; lokale `esptool.py v4.11.0 image_info --version 2`-Ausgabe; offizielles `firmware/multiflex/manifest.json` auf dem RF.Guru-Branch `firmware` nennt identische Größe und SHA-256 | `CONFIRMED` |
| Signatur des vorhandenen App-Images | Gültiger Secure-Boot-v2-Format-RSA-Signaturblock 0; Public-Key-Digest `AD0D8B0BCCCBEE699022BDF3FF69407E8507CFC37D99EFD12891FE28311447FF`; kein zweiter gültiger Block | Lokale `espsecure.py v4.11.0 signature_info_v2`-Ausgabe | `CONFIRMED` |
| Offizieller S3-Bootloader | `22.416` Byte; SHA-256 `9A779D4CD534E5E0E6EA1DA26E1542DA8609C74D25A9C9829EB8AA53D80A9D70`; Adresse `0x0` | Offizielles `firmware/setup/bench/manifest.json`, Release `1.34.0` | `CONFIRMED` |
| Offizielle RF.Guru-Partitionstabelle | `3.072` Byte; SHA-256 `AE6B95BE9B3159FD4778EAAC70D36FD1EF01E5FE4BC469AA90D5A5AE17DB3D8B`; Adresse `0x8000` | Dasselbe offizielle Setup-Bench-Manifest; Quellbeschreibung `partitions.csv:1-12` | `CONFIRMED` |
| Offizielles Setup-Image und Einmal-NVS | Setup `v1.34.0`: `2.166.784` Byte, SHA-256 `EF2A795337DD0A56BFC18117CD09BF21036F817D36BF453D7DCBCC917DF65ED3`; `sdwipe.bin`: `24.576` Byte, SHA-256 `9810BCB3771606F04A26F233E7EDFB7B5EFD403C55F9902EFACCE0E18034FA25` | Offizielle Setup- und Setup-Bench-Manifeste; Erzeugung und Verwendung in `tools/release.sh:167-189` und `tools/install-setup.sh:430-461` | `CONFIRMED` |
| Guition-S3-Wiederherstellungsimage | Exakt `16.777.216` Byte; SHA-256 `C6C9E7E3F79EC24692382CFB2F252FD5E44DA9C5275E5702E6BED5CBCE59C0B2`; identisch mit der unabhängigen Datei `knob-44bd8d6e43e0-20261203-191812-309135.bin` | `D:\DOKU\GURU\Guition-Backup\original-firmware.bin`; lokale Größen- und Hashprüfung | `CONFIRMED` |

Das MultiFlex-Image ist nur ein App-Image. Ohne passenden Second-Stage-Bootloader und RF.Guru-Partitionstabelle ist es **keine vollständige Installation**.

### RF.Guru-Bootloader und Erzeugung mit ESP-IDF 5.5.5

- `CONFIRMED`: Im Repository existiert kein RF.Guru-spezifischer Bootloaderquelltext oder Extra-Bootloader-Component. Verwendet wird der ESP-IDF-Second-Stage-Bootloader, abgeleitet aus derselben Projektkonfiguration wie die App. `CMakeLists.txt:7-26` isoliert Defaults und `sdkconfig` je Buildverzeichnis; `main/idf_component.yml` verlangt ESP-IDF `>=5.5,<6.0`.
- `CONFIRMED`: Ziel, Flashgröße und Builddefaults sind ESP32-S3, 16 MB, QIO/80 MHz und Octal-PSRAM/80 MHz (`sdkconfig.defaults:4-16`). Rollback ist aktiv (`sdkconfig.defaults:122-126`). Hardware-Secure-Boot und Flashverschlüsselung sind in den Projektdefaults nicht aktiviert.
- `CONFIRMED`: Das offizielle Installations- und Releaseverfahren schreibt den S3-Bootloader ausdrücklich als DIO/80 MHz (`tools/install-setup.sh:455-461`, `tools/release.sh:175-186`). Espressif dokumentiert, dass `write-flash --flash-mode dio --flash-freq 80m` beim ESP32-S3 nur für das bootfähige Image an `0x0` ausgewertet wird und dessen Imageheader überschreibt. Damit ist DIO/80 MHz der nachgewiesene RF.Guru-Installationswert; QIO/80 MHz bleibt der Quell-Builddefault.
- `CONFIRMED`: ESP-IDF erzeugt mit `idf.py build` Bootloader, Partitionstabelle und App. `idf.py bootloader partition-table` erzeugt gezielt `build_multiflex/bootloader/bootloader.bin` und `build_multiflex/partition_table/partition-table.bin`; nach einem vollständigen Build liefern `flash_project_args` und `flasher_args.json` die tatsächlich erzeugten Dateien und Adressen.
- `INFERRED`: Für Variante B lautet der geplante Windows-Aufruf nach Aktivierung von **ESP-IDF 5.5.5**:

  ```powershell
  idf.py -B build_multiflex -D VFO_RADIO=multiflex `
    -D VFO_KV_TEST=0 -D VFO_PTT_DRY_RUN=0 `
    -D "SDKCONFIG_DEFAULTS=sdkconfig.defaults;sdkconfig.multiflex" `
    reconfigure build
  ```

  Vor einem späteren Flashbefehl müssen die erzeugten `build_multiflex\flasher_args.json`, `sdkconfig`, Größen, SHA-256 und Signaturinformationen geprüft werden. Der Aufruf wurde in Phase 5 nicht ausgeführt.

### Vollständiges S3-Flashlayout

| Bereich | Start | Ende | Größe | Funktion und Befund |
|---|---:|---:|---:|---|
| Second-Stage-Bootloader | `0x000000` | vor `0x008000` | offizielles Image `0x5790` Byte | ESP-IDF-Bootloader; tatsächliche Datei aus Setup-Bench-Release `1.34.0` |
| Partitionstabelle | `0x008000` | `0x008FFF` | Datei `0x0C00` Byte, Sektor `0x1000` | binäre Form von `partitions.csv`; MD5 ist standardmäßig enthalten |
| `nvs` | `0x009000` | `0x00EFFF` | `0x6000` | Einstellungen, WLAN und Laufzeitdaten |
| `otadata` | `0x00F000` | `0x010FFF` | `0x2000` | redundante Auswahl und Zustand der OTA-Slots |
| `phy_init` | `0x011000` | `0x011FFF` | `0x1000` | reservierte PHY-Initialisierungsdaten |
| `nvs_keys` | `0x012000` | `0x012FFF` | `0x1000` | als `encrypted` markierte Schlüsselpartition; in den aktuellen Defaults nicht aktiviert genutzt |
| frei/reserviert | `0x013000` | `0x01FFFF` | `0xD000` | Abstand bis zum ersten 64-KiB-ausgerichteten App-Slot |
| `ota_0` | `0x020000` | `0x31FFFF` | `0x300000` | erstes S3-App-Image |
| `ota_1` | `0x320000` | `0x61FFFF` | `0x300000` | zweites S3-App-Image/Updateziel |
| `storage` | `0x620000` | `0x81FFFF` | `0x200000` | LittleFS |
| `coredump` | `0x820000` | `0x85FFFF` | `0x40000` | ESP-Core-Dump |
| unzugeordnet | `0x860000` | `0xFFFFFF` | `0x7A0000` | nicht durch `partitions.csv` belegt |

`CONFIRMED`: Das gesicherte Guition-/Radio-Live-Abbild besitzt dagegen `otadata` bei `0xE000`, App-Slots bei `0x10000` und `0x310000`, SPIFFS ab `0x610000` und den Core-Dump bei `0xFF0000`. Diese aus `original-firmware.bin` gelesene Partitionstabelle bestätigt, dass ein reines Überschreiben des App-Images ohne RF.Guru-Bootloader, Partitionstabelle und vollständiges Löschen beide Layouts vermischen würde. Der spätere Installationsweg muss deshalb ein vollständiger Layoutwechsel sein.

### OTA-Slots, Rollback und NVS

- `CONFIRMED`: Bei vollständig gelöschter `otadata` und ohne Factory-App startet ESP-IDF den ersten verfügbaren Slot, hier `ota_0`. Das entspricht dem Kommentar und Vorgehen des offiziellen Installers (`tools/install-setup.sh:243-248,455-461`) sowie der Espressif-OTA-Dokumentation.
- `CONFIRMED`: Netzwerk-OTA schreibt über `esp_https_ota_*` in den jeweils anderen Slot, prüft vorab `project_name` und beendet mit `esp_https_ota_finish()`, wo die Signatur geprüft wird (`components/ota/ota.c:778-978`). SD-OTA verwendet `esp_ota_begin/write/end` und setzt anschließend die Bootpartition (`ota.c:228-268`).
- `CONFIRMED`: Eine neue App startet mit `ESP_OTA_IMG_PENDING_VERIFY`. Erst nach 20 Sekunden erfolgreichem Lauf ruft `boot_ok_cb()` über `ota_mark_valid()` die Funktion `esp_ota_mark_app_valid_cancel_rollback()` auf (`main/app_main.c:4568-4578,4766-4771`; `ota.c:1388-1396`). Ein Absturz oder Reset vor der Bestätigung lässt den Bootloader auf den vorherigen gültigen Slot zurückgehen.
- `CONFIRMED`: `CONFIG_NVS_ENCRYPTION`, ein NVS-Key-Schutzschema, Flashverschlüsselung und `nvs_flash_secure_init*()` kommen in den aktuellen Projektdefaults beziehungsweise Produktquellen nicht vor. `nvs_keys` ist vorhanden und als `encrypted` markiert, aber der Partition-Flag wirkt laut Espressif nur zusammen mit Flashverschlüsselung; die NVS-Verschlüsselung selbst muss ausdrücklich aktiviert werden. Für den aktuellen Quellstand ist NVS daher unverschlüsselt. Der tatsächliche eFuse-Sicherheitszustand des Zielgeräts bleibt bis zu einer später freigegebenen Hardwareprüfung `UNKNOWN`.

### Firmware-Signatur und OTA-Vertrauenskette

- `CONFIRMED`: `CONFIG_SECURE_SIGNED_APPS_NO_SECURE_BOOT=y`, `CONFIG_SECURE_SIGNED_ON_UPDATE_NO_SECURE_BOOT=y` und `ota_signing_key.pem` sind in `sdkconfig.defaults:113-126` festgelegt. Hardware-Secure-Boot ist nicht aktiviert; es werden keine Secure-Boot-eFuses durch diesen Projektstand gebrannt. Das Repository enthält den privaten Schlüssel nicht.
- `CONFIRMED`: Espressif beschreibt diesen Modus als Signaturprüfung **bei Updates**, nicht als Bootschutz. Der Public Key im ersten Signaturblock der aktuell laufenden App prüft das neue Image. Die laufende App wird beim Start nicht kryptografisch gegen eFuse verankert; physischer Schreibzugriff bleibt möglich.
- `CONFIRMED`: `tools/release.sh:89-120,351-401` verweigert ein Release ohne `ota_signing_key.pem`, baut die jeweilige Radiovariante, prüft die RSA-Signatur und veröffentlicht Manifest, SHA-256 und Image. Das vorhandene offizielle `v1.34.0` bildet daher selbst den RF.Guru-Vertrauensanker für spätere offizielle OTA-Images.
- `INFERRED`: Eine eigene reguläre Kette ist möglich, indem vor dem ersten Build ein eigener RSA-3072-Schlüssel sicher erzeugt und gesichert wird, alle eigenen Ausgangs- und Folgeimages damit signiert werden und das erste eigene Image per Kabel vollständig installiert wird. Da nur der erste Signaturblock als Updatevertrauen dient, ist Schlüsselverlust praktisch gleichbedeutend mit dem Verlust der OTA-Fortsetzbarkeit. Der Schlüssel darf nicht versioniert werden.
- `CONFIRMED`: Ein eigener Schlüssel kann offizielle RF.Guru-Updates nicht verifizieren. Außerdem zeigt `components/ota/ota.c:26-50`, dass der Defaultfeed fest auf `Guru-RF/VFO-Knob`, Branch `firmware`, zeigt. Für eine unabhängige Kette muss deshalb entweder `OTA_REPO`/`OTA_BRANCH` über einen noch zu ergänzenden Buildmechanismus auf einen eigenen Feed gesetzt oder die automatische Prüfung deaktiviert und ausschließlich mit gleich signierten lokalen Updates gearbeitet werden. Signaturprüfungen werden dabei nicht entfernt.

### Variantenvergleich

| Punkt | A – vorhandenes offizielles MultiFlex `v1.34.0` | B – eigener MultiFlex-Build mit ESP-IDF 5.5.5 |
|---|---|---|
| Voraussetzungen | Offizielle Setup-Bench-Dateien `bootloader.bin`/`partition-table.bin`; vorhandenes geprüftes App-Image; später bestätigter S3-Port | Aktivierte ESP-IDF-5.5.5-Umgebung; Quellstand; eigener geschützter RSA-3072-Schlüssel; vollständiger Build und Artefaktprüfung |
| S3-Dateien | Bootloader SHA-256 `9A779D...9D70` an `0x0`; Partitionstabelle `AE6B95...3D8B` an `0x8000`; vorhandenes App-Image `81C249...8B8E` an `0x20000`; bei vollständigem Löschen ist keine separate `ota_data_initial.bin` nötig | Aus demselben `build_multiflex`: Bootloader, Partitionstabelle, gegebenenfalls `ota_data_initial.bin`, App; die endgültigen Adressen sind aus `flasher_args.json` zu übernehmen, erwartungsgemäß `0x0`, `0x8000`, `0xF000`, `0x20000` |
| Signatur | Bereits gültig mit RF.Guru-Schlüssel; offizielle OTA-Kette bleibt nutzbar | Erstes und jedes Folgeimage müssen mit dem eigenen Schlüssel signiert sein; RF.Guru-OTA ist nicht kompatibel |
| Flashmodus | DIO/80 MHz/16 MB nach Imageanalyse und offiziellem Installer | Builddefault QIO/80 MHz; geplanter Installationsbefehl muss wie RF.Guru DIO/80 MHz am Bootloaderheader setzen; endgültige Buildausgabe vor Flash prüfen |
| NVS/OTA | Vollständiges Löschen erzeugt leere NVS und leere `otadata`; `ota_0` startet; danach normale RF.Guru-OTA-Slots | Gleiches Layout; optional erzeugte `ota_data_initial.bin`; eigener Feed oder lokale, gleich signierte Updates erforderlich |
| Risiken | App allein unvollständig; offizieller Web-Provisionierer akzeptiert laut RF.Guru-Seite nur per MAC erkannte RF.Guru-Geräte; Hardwarefunktion bleibt trotz DEC-007 erst im späteren Test nachweisbar | Höherer Aufwand; Schlüsselverlust; versehentlich weiter auf RF.Guru-Feed gerichteter Build; Entwicklungsimage ohne saubere Version; eigener Feed und Releaseprozess |
| Entwicklungsaufwand | **Niedrigster**: kein Quelländerungs- oder Buildschritt | Deutlich höher: Build-, Schlüssel-, Feed- und Releasepflege |

**Ergebnis:** Variante A erfordert den geringsten Entwicklungsaufwand und ist gemäß `DEC-008` verbindlich gewählt. Die offiziellen Grundartefakte wurden in Phase 6 lokal mit ihren Manifesten zusammengestellt; eine Hardwareinstallation bleibt bis zur gesonderten Freigabe und Erfüllung der Wiederherstellungsvoraussetzungen gesperrt.

### Geplanter Windows-Installationsweg – noch nicht ausgeführt

Die folgenden Befehle sind technische Vorlagen, keine Flashfreigabe. `<S3_PORT>` und `<COMPANION_PORT>` dürfen erst nach erneuter Zuordnung in der Hardwarephase ersetzt werden.

**Variante A, direkte S3-MultiFlex-Installation:**

```powershell
python -m esptool --chip esp32s3 -p <S3_PORT> -b 921600 `
  --before default_reset --after hard_reset write_flash --erase-all `
  --flash-mode dio --flash-freq 80m --flash-size keep `
  0x0 bootloader.bin `
  0x8000 partition-table.bin `
  0x20000 vfo-knob-multiflex-1.34.0.bin
```

Dies verwendet die vorhandene App direkt in `ota_0`; die vollständig gelöschte `otadata` wählt diesen Slot. Alternativ bildet der offizielle Setupweg exakt `tools/install-setup.sh:455-461` nach: Setup-App statt MultiFlex an `0x20000` und zusätzlich `sdwipe.bin` an `0x9000`; anschließend wird MultiFlex regulär über die Setup-Oberfläche beziehungsweise SD installiert. Der Setupweg löscht absichtlich die SD-Karte und setzt deshalb vorher eine SD-Sicherung voraus.

**Vollständige RF.Guru-Installation des zweiten ESP32:**

Offizielle Companion-Releasewerte sind App `v1.33.0`, SHA-256 `FDE7831F804DC16325F1ED4BBBC0B44B1CB8535A467961F8E8D4B7241B66527C`, `987.136` Byte; Bench-Bootloader bei `0x1000`, Partitionstabelle bei `0x8000`, `ota_data_initial.bin` bei `0xE000`, App bei `0x20000`. Der offizielle Befehl verwendet ESP32, DIO/40 MHz und ist in `tools/install-setup.sh:206-248` belegt. Ein späterer Windows-Befehl darf erst freigegeben werden, nachdem ein vollständiges Originalabbild des Guition-Companion-Chips vorliegt. Das bestehende S3-Backup deckt diesen zweiten Flash nicht ab.

**Variante B:**

Nach einem freigegebenen Build wird kein manuell angenommener Befehl verwendet, sondern der Inhalt von `build_multiflex\flash_project_args` beziehungsweise `flasher_args.json` in einen kontrollierten Windows-Befehl übertragen. Vorher sind ESP-IDF `v5.5.5`, Ziel `esp32s3`, Radiovariante `multiflex`, Testflags aus, Projektname, DIO/80-MHz-Schreibparameter, Partitionsgrenzen, RSA-Signatur und alle SHA-256 zu protokollieren.

### Wiederherstellungsplan – noch nicht ausgeführt

1. Vor Installation SHA-256 und Größe von `original-firmware.bin` erneut gegen die zweite identische Sicherung prüfen; beide Dateien nicht verändern.
2. S3-Port und Chiptyp in der späteren Hardwarephase lesen und der bekannten S3-MAC zuordnen. Secure-Boot-/Flash-Encryption-eFuses nur lesen und protokollieren; nichts brennen.
3. Das vollständige 16-MiB-Abbild ab `0x0` mit unveränderten Headerwerten zurückschreiben:

   ```powershell
   python -m esptool --chip esp32s3 -p <S3_PORT> -b 921600 `
     --before default_reset --after hard_reset write_flash --erase-all `
     --flash-mode keep --flash-freq keep --flash-size keep `
     0x0 original-firmware.bin
   ```

4. Anschließend mit `verify_flash 0x0 original-firmware.bin` byteweise verifizieren und erst danach booten. Das Vollabbild stellt S3-Bootloader, Radio-Live-Partitionstabelle, beide Apps, NVS, SPIFFS und Core-Dump-Bereich wieder her.
5. Eine vollständige Rückkehr umfasst zusätzlich den zweiten ESP32 und die SD-Karte, falls diese verändert wurden. Dafür liegt derzeit weder ein bestätigtes vollständiges 4-MiB-Companion-Abbild noch eine dokumentierte SD-Sicherung vor. Bis diese beiden Grundlagen vorhanden sind, ist nur die S3-Wiederherstellung vollständig nachgewiesen.

### Offene Fragen und notwendige Vorbedingungen

- `UNKNOWN`: aktueller eFuse-Status für Hardware-Secure-Boot und Flashverschlüsselung; erst eine separat freigegebene lesende Hardwareprüfung kann ihn bestätigen.
- `UNKNOWN`: vollständiges ursprüngliches Guition-Companion-Abbild. Ohne dieses wäre eine Companion-Installation nicht vollständig reversibel.
- `UNKNOWN`: vorhandene Sicherung des aktuellen SD-Karteninhalts. Der offizielle Setupweg löscht die Karte absichtlich.
- `UNKNOWN`: ob RF.Guru die Guition-S3-MAC regulär für den browserbasierten Provisionierer freigibt. Die offizielle Provisionierungsseite nennt eine MAC-Prüfung für RF.Guru-Geräte; eine Umgehung ist nicht vorgesehen. Der reguläre Weg ist eine Freigabeanfrage beim Anbieter oder – nach separater Hardwarefreigabe – der quelloffene lokale/manuale Installationsweg.
- `UNKNOWN` bis zum Build: exakte Variante-B-Dateigrößen, finale `sdkconfig`, `flasher_args.json`, Signaturdigest und Partitionsauslastung.
- Für Variante B ist vorab zu entscheiden, wer den privaten Schlüssel verwahrt und welcher eigene HTTPS-/GitHub-Feed `OTA_REPO`/`OTA_BRANCH` bereitstellt. Der Schlüssel wird weder erzeugt noch in das Repository aufgenommen, bevor dies ausdrücklich freigegeben ist.

### Externe Primärquellen Phase 5

- RF.Guru, [VFO-Knob-Repository und offizieller Installationsablauf](https://github.com/Guru-RF/VFO-Knob), einschließlich öffentlichem Firmware-Branch und Setup-/Companion-Manifesten.
- RF.Guru, [Windows-/Browser-Provisionierung](https://vfoknob.com/provision): vollständiges Löschen von Firmware und Einstellungen sowie MAC-Prüfung für RF.Guru-Geräte.
- Espressif, [ESP32-S3 Flash Modes](https://docs.espressif.com/projects/esptool/en/latest/esp32s3/esptool/flash-modes.html): Wirkung von DIO/QIO, Frequenz und Größe am bootfähigen Image bei `0x0`.
- Espressif, [ESP-IDF 5.5.5 Secure Boot v2 – Signed App Verification Without Hardware Secure Boot](https://docs.espressif.com/projects/esp-idf/en/v5.5.5/esp32s3/security/secure-boot-v2.html): RSA-3072-Signaturformat und Vertrauenskette vom laufenden zum neuen App-Image.
- Espressif, [ESP32-S3 OTA](https://docs.espressif.com/projects/esp-idf/en/release-v5.5/esp32s3/api-reference/system/ota.html): leere `otadata`, Slotwahl und Rollbackzustände.
- Espressif, [ESP-IDF 5.5.5 NVS Encryption](https://docs.espressif.com/projects/esp-idf/en/v5.5.5/esp32s3/api-reference/storage/nvs_encryption.html): notwendige Kconfig-Optionen und Rolle der `nvs_keys`-Partition.
- Espressif, [ESP-IDF-Build- und Flashargumente](https://docs.espressif.com/projects/esp-idf/en/v5.5.6/esp32s3/api-guides/build-system.html): `flash_project_args`, `flasher_args.json`, Bootloader- und Partitionstabellenerzeugung.

## Phase 6 – Offizielle Installationsartefakte offline qualifiziert

### Paket und Herkunft

- `CONFIRMED`: Variante A wurde am 2026-12-06 ausdrücklich freigegeben; `DEC-008` ist `APPROVED`.
- `CONFIRMED`: Paketwurzel ist `windows-install/rfguru-multiflex-1.34.0`; `package-manifest.json` führt Quelle, Versionen, Größen, SHA-256, Profile, Offsets und Maximalgrößen.
- `CONFIRMED`: Die Originalmanifeste und Binärdateien stammen aus `https://github.com/Guru-RF/VFO-Knob`, Branch `firmware`, Kanäle `setup`, `multiflex` und `companion`. Die fünf heruntergeladenen Originalmanifeste liegen unverändert unter `manifests/official` und werden selbst per SHA-256 geprüft.
- `CONFIRMED`: Das Paket enthält Setup `1.34.0`, MultiFlex `1.34.0`, Companion-App `1.33.0`, Setup-Bench `1.34.0` und Companion-Bench `1.21.1`. Die ältere Companion-Bench-Releaseangabe ist kein App-Versionskonflikt: deren Manifest beschreibt ausschließlich Bootloader 2, Partitionstabelle und initiale OTA-Daten.

### Offline-Nachweise

| Artefakt | Größe | SHA-256 | Ergebnis |
|---|---:|---|---|
| S3-Bootloader | 22.416 | `9A779D4CD534E5E0E6EA1DA26E1542DA8609C74D25A9C9829EB8AA53D80A9D70` | `CONFIRMED`: offizielles Setup-Bench-Manifest; ESP32-S3, DIO/80 MHz, 16 MB, ESP-IDF 5.5.5, interne Prüfsummen gültig |
| S3-Partitionstabelle | 3.072 | `AE6B95BE9B3159FD4778EAAC70D36FD1EF01E5FE4BC469AA90D5A5AE17DB3D8B` | `CONFIRMED`: offizielles Manifest; binär geparst und geprüft |
| `sdwipe.bin` | 24.576 | `9810BCB3771606F04A26F233E7EDFB7B5EFD403C55F9902EFACCE0E18034FA25` | `CONFIRMED`: offizielles Setup-Bench-Manifest; Bereich `0x9000` bis `0xEFFF` |
| Setup-App 1.34.0 | 2.166.784 | `EF2A795337DD0A56BFC18117CD09BF21036F817D36BF453D7DCBCC917DF65ED3` | `CONFIRMED`: Projekt/Version/Manifest stimmen; RSA-Block 0 gültig |
| MultiFlex-App 1.34.0 | 2.560.000 | `81C249E253C881FD800B894F607E36AD528AC137A2FDBDC060CAA852B2548B8E` | `CONFIRMED`: Projekt/Version/Manifest stimmen; RSA-Block 0 gültig |
| Companion-Bootloader | 26.240 | `4811BB30B73771F521064E43ED335ED58C709038C8534FADF90C5BCA95696738` | `CONFIRMED`: ESP32, DIO/40 MHz, 4 MB, Mindestrevision 3.0, ESP-IDF 5.5.5 |
| Companion-Partitionstabelle | 3.072 | `66AE1650FDAF89E7672F5C835DB003460361D2CE5E12E56D64D8FD5B374AEFC6` | `CONFIRMED`: offizielles Manifest; binär geparst und geprüft |
| Companion-OTA-Daten | 8.192 | `7D2C7AC4888BFD75CD5F56E8D61F69595121183AFC81556C876732FD3782C62F` | `CONFIRMED`: offizielles Companion-Bench-Manifest, Offset `0xE000` |
| Companion-App 1.33.0 | 987.136 | `FDE7831F804DC16325F1ED4BBBC0B44B1CB8535A467961F8E8D4B7241B66527C` | `CONFIRMED`: Projekt/Version/Manifest und ELF-Digest stimmen; RSA-Block 0 gültig |
| lokales S3-Wiederherstellungsabbild | 16.777.216 | `C6C9E7E3F79EC24692382CFB2F252FD5E44DA9C5275E5702E6BED5CBCE59C0B2` | `CONFIRMED`: vollständige lokale 16-MiB-Datei; kein offizielles RF.Guru-Artefakt |

- `CONFIRMED`: Setup, MultiFlex und Companion besitzen denselben gültigen RSA-Public-Key-Digest `AD0D8B0BCCCBEE699022BDF3FF69407E8507CFC37D99EFD12891FE28311447FF`. Jeweils Block 0 ist gültig; weitere Signaturblöcke sind nicht vorhanden.
- `CONFIRMED`: S3-Layout: `ota_0` `0x20000`/3 MiB, `ota_1` `0x320000`/3 MiB, LittleFS `0x620000`/2 MiB und Coredump `0x820000`/256 KiB. MultiFlex bleibt 585.728 Byte, Setup 978.944 Byte unter der 3-MiB-Slotgrenze.
- `CONFIRMED`: Companion-Layout: `ota_0` `0x20000`/1.920 KiB, `ota_1` `0x200000`/1.920 KiB und Coredump `0x3E0000`/128 KiB. Die App bleibt 978.944 Byte unter der Slotgrenze.
- `CONFIRMED`: `Verify-Package.ps1` prüft alle Originalmanifeste und Binärdateien, Manifestzuordnungen, Größen, SHA-256 und nicht überlappende Profilgrenzen. Mit den optionalen Espressif-Pfaden prüft es zusätzlich Imageheader, Signaturblöcke und beide Partitionstabellen. Beide Prüfmodi endeten mit `PACKAGE VALIDATION PASSED`.

### Windows-Ablauf und Sicherheitsgrenze

- `CONFIRMED`: `Install-S3.ps1` erzeugt getrennte Befehlsvorschauen für direkte MultiFlex- und Setup-Installation; `Install-Companion.ps1` erzeugt die Companion-Vorschau; `Restore-S3.ps1` erzeugt S3-Wiederherstellungs- und Verify-Vorschauen.
- `CONFIRMED`: Die drei Skripte rufen weder `esptool` noch einen COM-Port auf. Testausführung gab ausschließlich Warnungen und Befehlszeilen mit `<S3_PORT>` beziehungsweise `<COMPANION_PORT>` aus.
- `UNKNOWN`: vollständiges Originalabbild des Companion-Flashs und dokumentierte Sicherung des aktuellen SD-Inhalts. Bis beide vorliegen, ist eine vollständige Installation nicht vollständig reversibel.
- `CONFIRMED`: Bis zum Abschluss von Phase 6 wurde kein Build, keine Installation, kein COM-Zugriff, kein Löschen und kein Flashen durchgeführt.

## RF-Guru-Serial-Monitor vom 2026-12-07

- `CONFIRMED`: Das neue Windows-WinForms-Programm liegt vollständig unter `tools/RF-Guru-Serial-Monitor/` und öffnet keinen COM-Port. Die Quellcodesuche enthält keine Verwendung von `System.IO.Ports`, `SerialPort`, `CreateFile()` oder `WriteFile()`; die Zielauswahl liest ausschließlich Windows-Gerätemetadaten aus der Registry.
- `CONFIRMED`: Der spätere Parallelmitschnitt ist als passiver USBPcap/TShark-Pfad umgesetzt. TShark filtert auf die VID/PID des ausgewählten COM-Geräts und liefert nur USB-CDC-Daten sowie `SET_LINE_CODING` und `SET_CONTROL_LINE_STATE`; es existiert kein Sende-, Replay-, Identitäts- oder Autorisierungsantwortpfad.
- `CONFIRMED`: Die Oberfläche bietet COM- und USBPcap-Auswahl, Start/Stop, getrennte TX/RX-Zeilen, Millisekunden-Zeitstempel, HEX/ASCII, Baudrate, DTR/RTS, Anzeige löschen sowie maskierte TXT- und HEX-Exporte.
- `CONFIRMED`: Exportdaten durchlaufen zwingend `PrivacyRedactor`. Automatische Regeln erfassen E-Mail-, MAC-, UUID- und IPv4-Adressen, Autorisierungsfelder und lange Token; ausgewählte Geräteinstanz und frei eingegebene Werte werden zusätzlich bytegenau maskiert. Vollständige Roh-PCAP-Dateien werden nicht erzeugt.
- `CONFIRMED`: Release-Build mit vorhandenem .NET SDK 3.1.426 für `netcoreapp3.1` und Windows x64 erfolgreich, 0 Warnungen und 0 Fehler. Die veröffentlichte EXE liegt unter `tools/RF-Guru-Serial-Monitor/bin/Release/netcoreapp3.1/win-x64/publish/RF-Guru-Serial-Monitor.exe`, Größe 158.720 Byte, SHA-256 `1DD96CF521D631127A1312C3AB4A320B77BA7DB51D4EC37806E11F34EA74D9AE`; die Programmlogik-DLL hat SHA-256 `BE09C388382E948F8309A738E7A668AFE110B544DC360022979811DFDFD9F179`.
- `CONFIRMED`: Sechs hardwarefreie Testgruppen bestanden; die endgültige GUI-EXE blieb beim verborgenen Zwei-Sekunden-Start aktiv und wurde anschließend ausschließlich als eigener Testprozess beendet.
- `UNKNOWN`: Ein tatsächlicher paralleler Mitschnitt mit Chrome und dem RF.Guru-Gerät wurde nicht ausgeführt, weil TShark, Wireshark und USBPcap auf diesem Windows-System nicht installiert sind. COM12/COM13 wurden nicht geöffnet und Zielhardware wurde nicht angesprochen.

## Direkte S3-Installation vom 2026-12-06

- `CONFIRMED`: Die vier freigegebenen lesenden COM12-Prüfungen erkannten einen ESP32-S3 QFN56 Revision 0.2 mit 8 MB PSRAM und MAC `44:BD:8D:6E:43:E0`. Secure Boot und Flash Encryption sind deaktiviert, `SPI_BOOT_CRYPT_CNT=0`, `SECURE_VERSION=0` und `DIS_DOWNLOAD_MODE=false`. Keine eFuse wurde geschrieben.
- `CONFIRMED`: Der ausdrücklich freigegebene Befehl löschte ausschließlich den vollständigen S3-Flash auf COM12 und schrieb den offiziellen RF.Guru-Bootloader 1.34.0 bei `0x0000`, die zugehörige Partitionstabelle bei `0x8000` und MultiFlex 1.34.0 bei `0x20000`. Setup-Image und `sdwipe.bin` wurden nicht verwendet; COM13 wurde nicht geöffnet.
- `CONFIRMED`: esptool 5.6.0 meldete für alle drei Bereiche `Hash of data verified`: Bootloader 22.416 Byte, Partitionstabelle 3.072 Byte und MultiFlex 2.560.000 Byte. Anschließend wurde `Hard resetting via RTS pin...` erfolgreich ausgeführt.
- `CONFIRMED`: Die eingebaute SD-Karte wurde während des esptool-Vorgangs nicht direkt angesprochen. Das S3-Wiederherstellungsabbild blieb unverändert unter `windows-install/rfguru-multiflex-1.34.0/recovery/original-firmware.bin`, SHA-256 `C6C9E7E3F79EC24692382CFB2F252FD5E44DA9C5275E5702E6BED5CBCE59C0B2`.
- `UNKNOWN`: Der nach dem Hard-Reset erreichte Anwendungszustand, Display-/Touch-/Encoderfunktion sowie mögliche spätere SD- oder Companion-Aktivitäten wurden nicht über COM oder Hardwarebeobachtung geprüft.

## Tatsächlich umgesetzte Änderungen

- `PLAN.md` angelegt.
- `STATUS.md` angelegt.
- `DECISIONS.md` angelegt.
- `AGENTS.md` angelegt.
- `.codegraph/` mit lokalem CodeGraph-Index angelegt.
- `PLAN.md`, `STATUS.md` und `DECISIONS.md` entsprechend den freigegebenen Phasen 1 bis 6 aktualisiert.
- `windows-install/rfguru-multiflex-1.34.0` um offizielle Setup-, MultiFlex- und Companion-Artefakte, Originalmanifeste, ein konsolidiertes Paketmanifest, Offline-Prüfung, Dokumentation und nicht ausführende Windows-Befehlsgeneratoren ergänzt.
- Offiziellen RF.Guru-Bootloader, Partitionstabelle und MultiFlex 1.34.0 nach ausdrücklicher Freigabe auf den ESP32-S3 an COM12 geschrieben und durch esptool verifiziert.
- Die lokalen GitHub-Remotes `origin` und `upstream`, die Tracking-Zuordnung von `main` und den verbliebenen lokalen VS-Code-Merker auf `origin/main` nach ausdrücklicher Freigabe entfernt; lokale Dateien und Git-Historie blieben erhalten.
- Git-Integration für diesen VS-Code-Workspace über `.vscode/settings.json` deaktiviert; das lokale Git-Repository blieb erhalten.
- `tools/RF-Guru-Serial-Monitor/` mit WinForms-Quellcode, USBPcap/TShark-Backend, hardwarefreien Selbsttests, Bedienungsanleitung und veröffentlichter Windows-x64-EXE angelegt.

Keine Produktivquellcode-, Build-, ESP-IDF-, Companion-, SD-Karten- oder Backupänderung durch den Flashbefehl. Die installierte S3-Firmware wurde ersetzt.

## Offene Aufgaben

- Offizielle Guition-Schaltpläne beziehungsweise die relevanten Dateien des sehr großen Herstellerarchivs für Haptik, Companion-UART, Batterie-ADC und Audio-Routing auswerten, sobald sie gezielt zugänglich sind.
- Encoder-Signalform und stabilen ST77916-Pixeltakt in einer später freigegebenen Hardwarephase messen; eine Display-/SD-Busumschaltung ist nach der offiziellen Boarddefinition nicht erforderlich.
- Vor jeder späteren vollständigen Installation ein vollständiges Companion-Flashbackup und eine SD-Sicherung herstellen beziehungsweise deren Existenz nachweisen.

## Blockierte Arbeiten

- Weitere COM12-/COM13- und Flashvorgänge sind nicht freigegeben.
- Quellcodeänderungen: nicht freigegeben; aufgrund DEC-007 ist derzeit kein Guition-spezifischer Hardwareänderungssatz vorgesehen.
- Vollständige Companion-Installation: bis zu einem bestätigten vollständigen Original-Companion-Abbild nicht vollständig reversibel.

## Fehlgeschlagene Prüfungen

- `rtk tree -L 2` war unter Windows wegen inkompatibler Parameter nicht nutzbar; die Struktur wurde anschließend nativ und lesend erfasst.
- Die erste ESP-IDF-Git-Abfrage scheiterte an Git-Verzeichnis-Eigentümerschaft. Ohne globale Konfigurationsänderung wurde `v6.0.3` danach per einmaliger Option und `tools/cmake/version.cmake` bestätigt.
- Der erste Downloadversuch des offiziellen Waveshare-Schaltplanarchivs scheiterte im Sandbox-Kontext mit `SEC_E_NO_CREDENTIALS`. Der danach freigegebene temporäre Download außerhalb der Sandbox war erfolgreich; Größe 672.290 Byte, SHA256 `BAA5AC1BF75FBBD86A8135B123FF498BD7DB4A5C68184481DB6B82CADBACA0E5`.
- Die installierte RTK-Version konnte `rtk read` und `rtk diff` unter Windows nicht auflösen. Die konkreten Quellzeilen wurden deshalb nativ lesend ausgegeben; die Dokumentationsänderungen wurden mit dem originalen `git diff --no-index` geprüft. RTK-Installation und globale Konfiguration blieben unverändert.
- Der erste Phase-6-Download innerhalb der Sandbox scheiterte mit `Authentication failed`; derselbe ausdrücklich freigegebene Zugriff auf `raw.githubusercontent.com` war außerhalb der Sandbox erfolgreich.
- Die erste portable Paketprüfung fand zwei PowerShell-Parserstellen mit `$profileName:`. Beide wurden auf `${profileName}:` korrigiert; Basis- und Tiefenprüfung bestanden danach vollständig.
- Der erste RF-Guru-Serial-Monitor-Build wurde vor der Kompilierung durch den Sandbox-Lesezugriff auf `C:\Users\dl9oc\AppData\Roaming\NuGet\NuGet.Config` blockiert. Derselbe Build lief mit dem freigegebenen Lesezugriff ohne Paketinstallation weiter.
- Der danach erreichte erste Compilerlauf fand `tests/Program.cs` als unbeabsichtigten zweiten Einstiegspunkt. Das Hauptprojekt schließt `tests/**/*.cs` seitdem ausdrücklich aus; alle folgenden Builds waren fehlerfrei.

## Testergebnisse und Nachweise

- Kein Build und keine Tests ausgeführt
- Kein Firmware-Image erzeugt
- COM12 für vier lesende Vorprüfungen und den ausdrücklich freigegebenen S3-Flashvorgang geöffnet; COM13 nicht geöffnet.
- S3-Flash vollständig gelöscht, drei freigegebene Images geschrieben und alle drei Schreibvorgänge per Hash verifiziert; Hard-Reset ausgelöst.
- CodeGraph-Initialisierung erfolgreich: Indexzustand `complete`, 509 Dateien, 14.504 Knoten, 49.322 Kanten, `pendingRefs=0`, Reindex nicht empfohlen.
- Phase 3 war eine Dokumentations- und Quellenanalyse; kein Build, Testprogramm oder Hardwarezugriff wurde ausgeführt.
- Phase 4 war eine lesende Code-, Dokumentations- und Primärquellenanalyse. Keine Anmeldung, Serverregistrierung, Build-, Hardware- oder Flashaktion wurde ausgeführt.
- Phase 5 war eine lesende Code-, Manifest-, Binär- und Primärquellenanalyse. Zwei lokale Binärdateien wurden nur gehasht beziehungsweise dateibasiert inspiziert; kein Build, Download in das Repository, Hardware- oder Flashzugriff wurde ausgeführt.
- Phase 6: 15 Paketdateien bestanden Größen- und SHA-256-Prüfung; neun Installationsartefakte bestanden die Zuordnung zu fünf offiziellen Originalmanifesten; vier Profile bestanden Größen- und Überlappungsprüfung.
- `esptool 5.6.0 image-info`: beide Bootloader und drei Apps besitzen gültige interne Prüfsummen und Validierungshashes; Chiptyp, Flashparameter, Projekt, Version und ESP-IDF 5.5.5 stimmen.
- `espsecure 5.6.0 signature-info-v2`: Setup, MultiFlex und Companion besitzen jeweils einen gültigen RSA-Signaturblock 0 mit identischem Public-Key-Digest.
- ESP-IDF-Partitionsparser: S3- und Companion-Partitionstabellen wurden erfolgreich geparst und verifiziert.
- `Verify-Package.ps1`: Basisprüfung und Tiefenprüfung jeweils `PACKAGE VALIDATION PASSED`.
- Vorschautests von `Install-S3.ps1`, `Install-Companion.ps1` und `Restore-S3.ps1`: nur Textausgabe, kein Prozessstart von `esptool`, kein COM-Zugriff.
- GitHub-Trennung am 2026-12-07: `git remote -v` und `git for-each-ref ... refs/remotes` ohne Ausgabe; die vollständige lokale Git-Konfiguration enthält danach nur noch `core.*`-Einträge; `git status --short --branch` zeigt nur `main` ohne Upstream.
- `.vscode/settings.json` am 2026-12-07 erfolgreich als JSON eingelesen; `git.enabled` ergibt `False`, die vorhandene ESP-IDF-Einstellung blieb unverändert.
- RF-Guru-Serial-Monitor Release-Build: erfolgreich, 0 Warnungen und 0 Fehler; keine externen NuGet-Pakete.
- Hardwarefreie Selbsttests: `PASS: 6 offline tests` für TX/RX-Trennung, Millisekunden-Zeitstempel, Baudrate, DTR/RTS, automatische und benutzerdefinierte Byte-Maskierung sowie TXT-/HEX-Export ohne bekannte Geheimwerte.
- GUI-Smoke-Test der veröffentlichten EXE: `GUI_START_OK`; kein COM-Port, TShark, USBPcap oder Zielgerät wurde geöffnet.

## Genau ein nächster Arbeitsschritt

Nach gesonderter Installationsfreigabe Wireshark/TShark 4.4 oder neuer einschließlich USBPcap installieren, Windows neu starten und danach einen passiven Testmitschnitt mit Chrome durchführen; bis dahin bleibt die reale Parallelaufzeichnung `UNKNOWN`.
