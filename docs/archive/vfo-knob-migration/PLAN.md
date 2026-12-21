# RF.Guru VFO-Knob – Entwicklungsplan

## Ziel und Sicherheitsgrenze

Die RF.Guru-MultiFlex-Firmware soll für den regulären Betrieb mit FlexRadio auf dem Guition `JC3636K518C_I_YR1` untersucht und, falls erforderlich, angepasst werden. Untersucht werden Entwicklungsumgebung, Softwarearchitektur, Hardwarekompatibilität, Geräteidentifikation, Bootloader, Partitionierung und OTA.

Die funktionierende Radio-Live-Installation und die Backups bleiben unverändert. Builds, Installationen, Hardwarezugriffe und Flashvorgänge benötigen jeweils eine ausdrückliche Freigabe.

## Bestätigter Ausgangsstand

- Repository: `D:\DOKU\GURU\VFO-Knob-1`
- Branch: `main`; Ausgangs-Commit: `545b5bc`; Tag: `v1.34.2`
- Fork: `https://github.com/dk1aj/VFO-Knob.git`
- Upstream: `https://github.com/Guru-RF/VFO-Knob.git`
- Installiertes ESP-IDF: `v6.0.3` (für den unveränderten Projektstand nicht zugelassen)
- Projektanforderung: ESP-IDF `>=5.5,<6.0`; für reproduzierbare Builds `v5.5.5`
- RTK: `1.0.1`
- CodeGraph: `1.6.2`, Repository am 2026-12-04 vollständig indexiert
- Guition: ESP32-S3 v0.2, 16 MB Flash, 8 MB PSRAM
- ESP32-S3-MAC: `44:BD:8D:6E:43:E0`
- ESP32-U4WDH-MAC: `48:3F:DA:D2:AA:30`
- COM12: ESP32-S3; COM13: ESP32-U4WDH über CH340
- Original-Backup: `D:\DOKU\GURU\Guition-Backup\original-firmware.bin`
- MultiFlex-Image: `D:\DOKU\GURU\radio-live-esp32s3\vfo-knob-multiflex-1.34.0.bin`

Betreiberannahme ab Phase 5: Guition und RF.Guru werden für die weitere Entwicklung als identisch behandelt (`DEC-007`). Die technischen Phase-3-Befunde bleiben davon getrennt erhalten; insbesondere werden bestätigte Unterschiede und offene Peripheriefragen nicht rückwirkend geändert.

Bekannte Layoutunterschiede:

| Layout | Slot 0 | Slot 1 | Slotgröße |
|---|---:|---:|---:|
| Radio Live | `0x10000` | `0x310000` | `0x300000` |
| RF.Guru | `0x20000` | `0x320000` | `0x300000` |

## Freigabeprozess

Für jede Phase: Bestand prüfen, Umsetzungsvorschlag mit Dateien und Risiken vorlegen, Freigabe einholen, nur den freigegebenen Schritt ausführen, Ergebnis nachweisen, `STATUS.md` und gegebenenfalls `DECISIONS.md` aktualisieren und genau einen nächsten Schritt nennen.

## Phase 1 – Entwicklungsumgebung und ESP-IDF qualifizieren

### Ziel

Die tatsächlich erforderliche ESP-IDF-Version und ein reproduzierbares Windows-Buildverfahren bestimmen.

### Aufgaben

- `CMakeLists.txt`, Buildskripte, CI und Dokumentation auswerten.
- Komponenten- und Lock-Dateien prüfen.
- Projektanforderungen mit ESP-IDF `v6.0.3` vergleichen.
- Aktivierung, Python-Umgebung und Toolversionen dokumentieren.
- Noch keine Installation oder Konfigurationsänderung durchführen.

### Voraussetzungen

Lesender Repository- und ESP-IDF-Zugriff sowie Freigabe für Phase 1.

### Risiken

API-Inkompatibilitäten, abweichende Toolchain oder nicht reproduzierbare Abhängigkeiten.

### Abnahmekriterien

Erwartete Version und Abweichungen sind mit Fundstellen belegt; das Windows-Verfahren ist beschrieben, aber noch nicht ausgeführt.

## Phase 2 – RF.Guru-Quellcode mit RTK und CodeGraph analysieren

### Ziel

Architektur, Initialisierung und Abhängigkeiten der MultiFlex-Firmware dokumentieren.

### Aufgaben

- Nach Freigabe `codegraph init` ausführen und Indexstatus prüfen.
- `CMakeLists.txt`, `sdkconfig.*`, `partitions.csv` und `tools/install-setup.sh` analysieren.
- `main`, `board`, `hal_encoder`, `hal_touch`, `panel`, `ota` und `flex_client` untersuchen.
- Aufrufpfade für Boot, Display, Touch, Encoder, Netzwerk, OTA und FlexRadio bestimmen.
- CodeGraph-Ergebnisse am Originalcode verifizieren.

### Voraussetzungen

Freigabe für den CodeGraph-Index und ausreichendes Ergebnis aus Phase 1.

### Risiken

Dynamische oder präprozessorabhängige Pfade können im Index unvollständig sein.

### Abnahmekriterien

Komponenten, Aufrufpfade und Abhängigkeiten sind mit überprüfbaren Fundstellen dokumentiert; keine Projektdatei wurde verändert.

## Phase 3 – Waveshare- und Guition-K518-Hardware vergleichen

### Ziel

Bestimmen, welche RF.Guru-Hardwareannahmen auf dem Guition erfüllt sind.

### Aufgaben

Eine Vergleichsmatrix für ESP32-S3, Flash, PSRAM, Display, Touch, Encoder, GPIOs, Backlight, Audio, SD, Stromversorgung und zweiten ESP32 erstellen. Jeden Befund als `CONFIRMED`, `INFERRED`, `UNKNOWN` oder `CONFLICT` einstufen.

### Voraussetzungen

Phase 2 und überprüfbare Guition-Informationen.

### Risiken

Optisch ähnliche Boards können andere Controller oder GPIOs besitzen; falsche Power- oder Display-GPIOs können Fehlfunktionen verursachen.

### Abnahmekriterien

Quellenbasierte Vergleichsmatrix und Liste kritischer Konflikte liegen vor; kein Hardwarezugriff wurde durchgeführt.

### Ergebnis vom 2026-12-05

Phase 3 ist abgeschlossen. Die erneute Prüfung mit der inzwischen veröffentlichten offiziellen Guition-ESP-IDF-Boarddefinition korrigiert die Vorarbeit: Flash (16 MB QIO/80 MHz), PSRAM (8 MB Octal/80 MHz), PDM-Mikrofon (GPIO45/46) und der 4-Bit-SDMMC-Bus (GPIO4/3/5/6/42/2) entsprechen der RF.Guru-Konfiguration. Der bestätigte zwingende Treiberunterschied ist der Displaycontroller: RF.Guru initialisiert SH8601, Guition veröffentlicht ST77916 mit eigener Init-Tabelle. Audioausgang, Companion-UART, Haptik und Batterieüberwachung bleiben offen. `board_pins.h` allein reicht wegen des Panelbackends nicht aus. Vollständige Matrix, Quellenhierarchie und betroffene Komponenten stehen in `STATUS.md`.

## Phase 4 – Geräteidentifikation, MAC-Adressen und Freigaben

### Ziel

Feststellen, ob lokale oder serverseitige Gerätebeschränkungen existieren und ob der Guition mit unveränderten MAC-Adressen regulär betrieben werden kann.

Eine MAC-Sperre ist bisher nicht nachgewiesen.

### Aufgaben

- Nach Whitelists, OUIs, ESP-IDF-MAC-/eFuse-Aufrufen, Chip-IDs, Seriennummern und Geräte-IDs suchen.
- Datenflüsse zu FlexRadio, SmartLink, RF.Guru- und OTA-Diensten verfolgen.
- Lokale und serverseitige Autorisierung getrennt dokumentieren.
- Signaturen, OTA-Metadaten, Image-Typprüfungen und Zertifikat-Pinning untersuchen.
- Prüfen, ob der zweite ESP32 eine eigene Identifikation einbringt.
- Gerätebeschränkung und Hardwareinkompatibilität strikt trennen.

### Regulärer Lösungsrahmen

1. Ohne Beschränkung: MAC-Adressen unverändert lassen und Hardwarekonfiguration untersuchen.
2. Bei konfigurierbarer Freigabe: offiziellen Registrierungs- oder Konfigurationsweg verwenden.
3. Bei serverseitiger Registrierung: dokumentierte Freigabe einholen; keine Prüfung umgehen.
4. Bei Image-Erkennung: korrekte Variante und vorgesehene Signaturkette verwenden.
5. Bei Hardwareinkompatibilität: Boarddefinition und Treiber getrennt anpassen.

### Voraussetzungen

CodeGraph-Index und Phase-2-Analyse; externe Serverprüfungen nur nach gesonderter Freigabe.

### Risiken

Netzwerkfehler können als Sperre fehlgedeutet werden; lokale Analyse kann serverseitige Regeln nicht vollständig ausschließen.

### Abnahmekriterien

Identifikationsdatenflüsse sind belegt, lokale/serverseitige/OTA-Prüfungen getrennt und ein regulärer Weg mit unveränderten MAC-Adressen beschrieben oder die verbleibende Blockade nachgewiesen. Kein Schutzmechanismus wurde entfernt.

### Ergebnis vom 2026-12-05

Phase 4 ist abgeschlossen. Im MultiFlex-Pfad existiert keine lokale MAC-Whitelist, Blacklist oder Laufzeitsperre. Die S3-eFuse-MAC wird für die Zuordnung einer SD-Einstellungskarte, die lokale USB-Seriennummer und eine ausdrücklich angeforderte serielle WLAN-Auskunft verwendet; keine dieser Verwendungen autorisiert den Firmwarestart oder den FlexRadio-Betrieb. SmartLink autorisiert ein FlexRadio-Konto und die Seriennummer des registrierten Radios, nicht die MAC des Bedienknopfs. Der öffentliche GitHub-OTA-Feed verlangt kein Gerätekonto; seine Schranken sind RSA-Signatur und passender `project_name`. Ein eigener MultiFlex-Build kann daher grundsätzlich mit der werkseitigen Guition-MAC betrieben werden. Für reguläre OTA-Fortsetzung muss jedoch eine eigene, konsistente Signatur-Vertrauenskette geplant werden, weil der private RF.Guru-Schlüssel nicht im Repository enthalten ist. Vollständige Mechanismenmatrix, Aufrufpfade und verbleibende Grenzen stehen in `STATUS.md`.

## Phase 5 – Bootloader, Partitionstabelle und OTA-Konzept

### Ziel

Ein konsistentes RF.Guru-Flashlayout für das Guition bestimmen.

### Aufgaben

- Bootloader-Konfiguration, Flashmodus, Frequenz und Größe prüfen.
- Bootloader- und Partitionstabellenadresse feststellen.
- `partitions.csv`, OTA-Daten, App-Slots und NVS auswerten.
- Radio-Live- und RF.Guru-Layout vergleichen.
- Windows-Erzeugung von `bootloader.bin`, `partition-table.bin` und App-Image beschreiben.
- Signatur- und Secure-Boot-Einstellungen prüfen.
- Nur einen Flashplan entwerfen, nicht ausführen.

### Voraussetzungen

Phasen 1 bis 3 und bestätigte Flash-/PSRAM-Eigenschaften.

### Risiken

Falsche Adressen, Flashparameter oder Signaturannahmen können das Gerät unbootbar machen oder Daten überschreiben.

### Abnahmekriterien

Vollständige Adresstabelle und reproduzierbares Windows-Erzeugungsverfahren liegen vor; kein Flashvorgang wurde gestartet.

### Ergebnis vom 2026-12-05

Phase 5 ist als Analyse- und Planungsphase abgeschlossen. Der RF.Guru-S3 verwendet einen unveränderten ESP-IDF-Second-Stage-Bootloader, eine Partitionstabelle bei `0x8000`, zwei 3-MiB-OTA-Slots bei `0x20000` und `0x320000`, signierte RSA-3072-App-Images ohne Hardware-Secure-Boot sowie einen 20-Sekunden-Gesundheitstest mit automatischem Rollback. Die offiziellen Installationsartefakte werden mit DIO/80 MHz geschrieben, obwohl `sdkconfig.defaults` QIO/80 MHz als Builddefault setzt; der explizite esptool-Parameter ändert den Bootloader-Imageheader beim Schreiben an `0x0`.

Das vorhandene `vfo-knob-multiflex-1.34.0.bin` ist ein offizielles, gültig signiertes ESP-IDF-5.5.5-App-Image und stimmt exakt mit dem offiziellen Manifest überein, ist aber ohne Bootloader und Partitionstabelle keine vollständige Installation. Variante A mit offiziellen Binärartefakten hat den geringsten Entwicklungsaufwand. Variante B benötigt zusätzlich einen eigenen dauerhaft gesicherten RSA-3072-Schlüssel und einen eigenen OTA-Releasekanal. Der vollständige Windows-Installations-, OTA- und Wiederherstellungsplan samt Prüfsummen, Risiken und offenen Voraussetzungen steht in `STATUS.md`. Es wurde weder gebaut noch auf COM12/COM13 oder Flash zugegriffen.

## Phase 6 – Offizielle Installationsartefakte offline qualifizieren

### Ziel

Die empfohlene Variante A als prüfbares Windows-Installationspaket vorbereiten, ohne Hardwarezugriff. Aufgrund DEC-007 werden keine Guition-spezifischen Hardwaretreiberänderungen vorgenommen.

### Aufgaben

- Offizielle Setup-Bench-, Setup-, MultiFlex- und Companion-Artefakte mit Manifesten beziehen.
- Dateigrößen, SHA-256, Image-Metadaten, Signaturblöcke und Partitionsgrenzen offline verifizieren.
- Einen Windows-PowerShell-Ablauf mit getrennten S3-, Companion- und Wiederherstellungsbefehlen erstellen; keine Befehle gegen COM-Ports ausführen.
- Die fehlende Companion- und SD-Wiederherstellungsbasis als Voraussetzung für eine spätere vollständige Installation behandeln.

### Voraussetzungen

Phasen 1 bis 5 und ausdrückliche Freigabe zum lokalen Herunterladen und Zusammenstellen der offiziellen Artefakte.

### Risiken

Veraltete oder nicht zusammengehörige Releaseartefakte können ein unbootbares Paket ergeben; Prüfsummen und Manifestversionen müssen deshalb vor jedem Hardwarevorgang erneut bestätigt werden.

### Abnahmekriterien

Alle Artefakte sind ihren offiziellen Manifesten zugeordnet und offline geprüft; der Windows-Ablauf enthält noch keinen ausgeführten Hardware- oder Flashschritt.

### Ergebnis vom 2026-12-06

Phase 6 ist abgeschlossen. Variante A wurde verbindlich gewählt und als vollständiges Offline-Paket unter `windows-install/rfguru-multiflex-1.34.0` zusammengestellt. Die offiziellen Setup-1.34.0-, MultiFlex-1.34.0- und Companion-1.33.0-Artefakte einschließlich beider Bench-Sätze sind ihren Originalmanifesten zugeordnet. Größen, SHA-256, Imageheader, interne Validierungshashes, RSA-Signaturblöcke, Chiptypen, Partitionstabellen und Profilgrenzen wurden offline geprüft. Die PowerShell-Abläufe erzeugen nur Befehlsvorschauen und führen keinen COM-, Lösch- oder Flashzugriff aus. Companion-Originalbackup und SD-Sicherung bleiben Voraussetzungen für eine vollständig reversible Hardwareinstallation.

## Phase 7 – Firmware bauen und offline testen

### Ziel

Ein reproduzierbares MultiFlex-Build erzeugen und ohne Hardwarezugriff prüfen.

### Aufgaben

- Freigegebene ESP-IDF-Version verwenden.
- Setup und MultiFlex soweit nötig getrennt bauen.
- Warnungen, Größen und Partitionsgrenzen prüfen.
- Artefakte zuordnen und SHA256-Prüfsummen erzeugen.
- Vorhandene Host- und statische Tests ausführen.
- Nichts flashen.

### Voraussetzungen

Freigegebene Phasen 1 bis 6 und separate Buildfreigabe.

### Risiken

Ein erfolgreicher Build beweist keine Hardwarekompatibilität.

### Abnahmekriterien

Build, Artefakte, Größen, Prüfsummen und Tests sind dokumentiert; kein COM-Port wurde verwendet.

## Phase 8 – Hardwaretest und FlexRadio-Inbetriebnahme

### Ziel

Die freigegebene Firmware kontrolliert auf der Zielhardware testen.

### Aufgaben

Erst nach separater Freigabe: Backup und Wiederherstellung prüfen, Images und Adressen bestätigen, COM-Ports zuordnen, Flashplan erneut vorlegen, anschließend Boot, Display, Touch, Encoder, Netzwerk und FlexRadio testen.

### Voraussetzungen

Alle vorherigen Phasen, erfolgreicher Offline-Build, Wiederherstellungsplan und separate Hardware-/Flashfreigabe.

### Risiken

Falsches Layout oder inkompatible Hardware kann den Start verhindern; Radio Live wird bei einer vollständigen Installation ersetzt.

### Abnahmekriterien

Gerät und Peripherie funktionieren reproduzierbar, FlexRadio verbindet sich regulär, MAC-Adressen bleiben unverändert und der Wiederherstellungsweg ist dokumentiert.
