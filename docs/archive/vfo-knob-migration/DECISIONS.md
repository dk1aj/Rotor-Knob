# RF.Guru VFO-Knob – Technische Entscheidungen

Statuswerte: `PROPOSED`, `APPROVED`, `REJECTED`, `SUPERSEDED`

## DEC-001 – Schrittweiser Freigabeprozess

- **Status:** `APPROVED`
- **Ausgangslage:** Fehler an Bootloader, Partitionierung oder Hardwaretreibern können die funktionierende Installation gefährden.
- **Alternativen:** Gesamtbearbeitung in einem Durchgang; getrennte Untersuchungs-, Änderungs-, Build- und Hardwarephasen.
- **Entscheidung:** Jede Phase benötigt einen Vorschlag, eine ausdrückliche Freigabe und einen Nachweis.
- **Begründung:** Begrenztes Risiko und nachvollziehbare Zwischenstände.
- **Risiken:** Mehrere Freigaben verlangsamen den Ablauf.
- **Freigabestatus:** Durch die Projektvorgaben freigegeben.

## DEC-002 – MAC-Adressen unverändert lassen

- **Status:** `APPROVED`
- **Ausgangslage:** Zwei Geräte-MACs sind bekannt; eine MAC-Sperre ist nicht nachgewiesen.
- **Alternativen:** MAC vorsorglich ändern; Prüfungen entfernen; Identifikation zuerst untersuchen und regulären Weg verwenden.
- **Entscheidung:** MAC-Adressen bleiben unverändert; Schutz-, Signatur- und Autorisierungsprüfungen werden nicht umgangen.
- **Begründung:** Phase 4 findet keine lokale MAC-Sperre. Die S3-MAC ordnet lediglich SD-Einstellungen und lokale USB-/Konsolidentitäten zu; LAN-MultiFlex, SmartLink und OTA verwenden sie nicht als Gerätefreigabe. SmartLink registriert das FlexRadio beim Konto, nicht den Bedienknopf.
- **Risiken:** Nicht einsehbare serverinterne Regeln bleiben grundsätzlich unbekannt. Für eigene OTA-Releases ist unabhängig von der MAC eine konsistente Signatur-Vertrauenskette erforderlich, da der private RF.Guru-Schlüssel nicht im Repository liegt.
- **Freigabestatus:** Durch die Projektvorgaben freigegeben; durch Phase 4 am 2026-12-05 bestätigt.

## DEC-003 – CodeGraph-Index erzeugen und verwenden

- **Status:** `APPROVED`
- **Ausgangslage:** CodeGraph ist verfügbar, aber kein `.codegraph`-Index vorhanden.
- **Alternativen:** Nur Textsuche; lokaler Index nach Freigabe; ungefragte Initialisierung.
- **Entscheidung:** `codegraph init` wurde nach ausdrücklicher Freigabe ausgeführt. CodeGraph wird für Quellcode- und Abhängigkeitsanalysen bevorzugt; Ergebnisse werden am Originalcode verifiziert.
- **Begründung:** Bessere komponentenübergreifende Aufruf- und Abhängigkeitsanalyse.
- **Risiken:** Neue Indexdateien verändern den Arbeitsbereich; Präprozessorpfade können unvollständig sein.
- **Freigabestatus:** Durch den Master-Auftrag freigegeben und am 2026-12-04 umgesetzt.

## DEC-004 – Offline-Build und Hardwaretest trennen

- **Status:** `APPROVED`
- **Ausgangslage:** Ein erfolgreicher Build beweist keine Hardwarekompatibilität.
- **Alternativen:** Direkt nach Build flashen; Artefaktprüfung und Hardwaretest separat freigeben.
- **Entscheidung:** Phase 7 bleibt offline; COM- und Flashzugriff frühestens in Phase 8.
- **Begründung:** Größen-, Layout- und Artefaktfehler können vorher erkannt werden.
- **Risiken:** Hardwarefehler werden erst in Phase 8 sichtbar.
- **Freigabestatus:** Durch die Projektvorgaben freigegeben.

## DEC-005 – Guition als getrennte Boardkonfiguration

- **Status:** `SUPERSEDED`
- **Ausgangslage:** Phase 3 bestätigt gleiche S3-/Speicher-, Displaybus-, Touch-, Encoder-, Mikrofon- und SD-Grundkonfigurationen. Der Displaycontroller ist jedoch verschieden: RF.Guru verwendet den SH8601-Treiber, während Guition für `jc3636k518` ST77916 mit eigener Init-Tabelle veröffentlicht. Audio-Routing, Companion-UART, Haptik und Batterieüberwachung sind nicht vollständig geklärt.
- **Alternativen:** Guition als Waveshare behandeln; Waveshare-Definition verändern; getrennte Boardkonfiguration erstellen.
- **Vorschlag:** Eine klar abgegrenzte Boardvariante `guition_k518` mit ST77916-Panelbackend und Featureflags für noch unbestätigte Peripherie implementieren. Die vorhandenen PDM- und SDMMC-Backends zunächst wiederverwenden. `board_pins.h` allein wird nicht als ausreichende Anpassung behandelt.
- **Begründung:** Die fest verdrahtete SH8601-Abhängigkeit und Init-Tabelle liegen außerhalb einer reinen Pinbelegung. Die Waveshare-Unterstützung bleibt mit einer getrennten Variante geschützt und wartbar; bereits kompatible Backends werden nicht unnötig dupliziert.
- **Risiken:** Zusätzlicher Build- und Testumfang; eine voreilige Aktivierung von SD, Audio, Haptik oder Companion-UART könnte GPIO-Konflikte oder Fehlfunktionen verursachen.
- **Freigabestatus:** Technisch durch die am 2026-12-05 verifizierte Phase 3 begründet. Der Änderungsvorschlag wurde durch die spätere Betreiberentscheidung DEC-007 für die weitere Entwicklung abgelöst; die technischen Befunde bleiben gültig und werden nicht umklassifiziert.

## DEC-006 – Radio Live und Backups schützen

- **Status:** `APPROVED`
- **Ausgangslage:** Radio Live funktioniert; ein vollständiges Backup existiert.
- **Alternativen:** Frühzeitig testweise flashen; Installation bis zur abgeschlossenen Offline-Analyse unverändert lassen.
- **Entscheidung:** Radio Live, Backups und COM-Geräte bleiben bis zur Hardwarefreigabe unangetastet.
- **Begründung:** Die funktionierende Installation ist Wiederherstellungs- und Vergleichsbasis.
- **Risiken:** Hardwareinformationen müssen zunächst aus Dokumentation und Quellcode gewonnen werden.
- **Freigabestatus:** Durch die Projektvorgaben freigegeben.

## DEC-007 – Guition und RF.Guru in der weiteren Entwicklung als identisch behandeln

- **Status:** `APPROVED`
- **Ausgangslage:** Phase 3 hat gemeinsame Grundparameter und zugleich einen bestätigten Displaycontroller-Unterschied sowie mehrere offene Peripheriefragen dokumentiert. Der Betreiber entscheidet nach Abschluss dieser Analyse, beide Hardwareplattformen für die weitere Entwicklung als identisch zu behandeln.
- **Alternativen:** Die in DEC-005 vorgeschlagene getrennte Boardkonfiguration `guition_k518` implementieren; weitere Hardwarevergleichsanalysen durchführen; den unveränderten RF.Guru-Hardwarepfad verwenden.
- **Entscheidung:** Für alle folgenden Entwicklungs- und Installationsplanungen wird der unveränderte RF.Guru-Hardwarepfad verwendet. Es wird keine neue Hardwarevergleichsanalyse begonnen und aus den Phase-3-Befunden kein Guition-spezifischer Treiberänderungssatz abgeleitet.
- **Begründung:** Verbindliche Betreiberentscheidung im Auftrag zu Phase 5.
- **Risiken:** Die Entscheidung ändert keine physikalischen Eigenschaften. Die in Phase 3 als `CONFIRMED`, `CONFLICT` oder `UNKNOWN` dokumentierten Befunde bleiben technisch bestehen; insbesondere beweist die Planungsannahme keine reale Display-, Audio-, Companion- oder Stromversorgungsfunktion. Diese Risiken werden für die weitere Entwicklung bewusst getrennt von der technischen Evidenz geführt.
- **Freigabestatus:** Vom Betreiber am 2026-12-05 ausdrücklich freigegeben.

## DEC-008 – Offizielle MultiFlex-Binärdatei als bevorzugte Installationsvariante

- **Status:** `APPROVED`
- **Ausgangslage:** Variante A verwendet das vorhandene, offiziell signierte MultiFlex-Image `v1.34.0`; Variante B erfordert einen ESP-IDF-5.5.5-Build, einen eigenen privaten RSA-3072-Schlüssel und eine getrennte OTA-Vertrauenskette.
- **Alternativen:** A – offizielles Image mit offiziellen Setup-Bench-Grundartefakten; B – eigener vollständiger Build und eigener OTA-Feed.
- **Entscheidung:** Variante A wird verbindlich verwendet und zunächst rein offline als Windows-Installationspaket qualifiziert. Variante B wird nicht weiterverfolgt, solange keine neue, ausdrücklich freigegebene Entscheidung eigene Quelländerungen oder eine unabhängig betriebene OTA-Kette verlangt.
- **Begründung:** Das vorhandene Image stimmt mit dem offiziellen RF.Guru-Manifest überein und ist gültig signiert. Es vermeidet Build-, Schlüsselverwaltungs- und Feed-Anpassungen; Bootloader und Partitionstabelle können aus dem offiziellen Setup-Bench-Paket eindeutig ergänzt werden.
- **Risiken:** Das Image allein ist kein vollständiges Flash-Abbild. Der offizielle Browser-Provisionierer prüft RF.Guru-Geräte per MAC; für Guition ist daher eine reguläre RF.Guru-Freigabe oder später ein lokal freigegebener Installationsweg nötig. Eine vollständige Companion-Installation ist erst nach Sicherung der ursprünglichen Companion-Firmware vollständig reversibel.
- **Freigabestatus:** Vom Betreiber am 2026-12-06 ausdrücklich als Variante A freigegeben; Phase 6 wurde im freigegebenen Umfang umgesetzt und offline validiert.

## DEC-009 – Durchgehende Freigabe und RAM-Werkzeug für die SD-Karten-Reparatur

- **Status:** `APPROVED`
- **Ausgangslage:** Die eingebaute SD-Karte ist nicht zugänglich. SDMMC und FATFS funktionieren, aber fragmentierte KV-Dateien in den ausgeschöpften Generationen `A9` und `B9` verursachen `SD CARD FAULT`. Die Bestandsfirmware besitzt keinen gezielten Datei- oder Verzeichniszugriff; `prepare` formatiert die gesamte Karte und `fresh` ist im Zustand `KV_CARD_FAILED` nicht zulässig.
- **Alternativen:** Gesamte Karte über `/api/card` mit `prepare` formatieren; MultiFlex erneut flashen; eine temporäre Reparatur-App in den Flash schreiben; ein minimales Reparaturprogramm nur in RAM laden und `VFO-CFG` verlustarm umbenennen.
- **Entscheidung:** Ein minimales ESP32-S3-RAM-Programm wird offline erstellt und validiert, über COM12 ausschließlich flüchtig geladen und benennt `VFO-CFG` kollisionsfrei in ein Sicherungsverzeichnis um. Nach dem Neustart der unveränderten offiziellen MultiFlex-Firmware wird deren vorhandene `fresh`-Funktion verwendet, um neue zusammenhängende KV-Dateien anzulegen. Die Gesamtfreigabe umfasst alle hierfür erforderlichen Builds, COM12-/USB- und SD-Zugriffe, Neustarts, Web-API-Aufrufe, Wiederholungen, Prüfungen und Dokumentationsänderungen; erneute Zwischenfreigaben sind nicht erforderlich.
- **Begründung:** Der Weg erhält die offizielle RF.Guru-Firmware und alle SD-Inhalte außerhalb von `VFO-CFG`; die bisherigen KV-Dateien bleiben unter einem Sicherungsnamen erhalten. Er vermeidet sowohl einen Flash-Schreibvorgang als auch die vollständige SD-Formatierung.
- **Risiken:** Ein Stromausfall während einer FAT-Verzeichnisänderung kann das Dateisystem beschädigen. Das RAM-Programm muss deshalb vor dem Hardwareeinsatz auf ausschließlich RAM-residente Segmente, die exakten SDMMC-Pins, kollisionsfreies Umbenennen, sauberes Unmounten und fehlende Flash-Schreibpfade geprüft werden. Reicht kein zusammenhängender freier 16-KiB-Bereich aus, kann die KV-Neuanlage weiterhin scheitern; erst dann darf innerhalb der Gesamtfreigabe ein weitergehender Reparaturweg gewählt werden.
- **Freigabestatus:** Vom Betreiber am 2026-12-06 ausdrücklich für den gesamten SD-Karten-Reparaturprozess freigegeben.

## DEC-010 – Lokales Projekt von GitHub trennen

- **Status:** `APPROVED`
- **Ausgangslage:** Das lokale Repository war über `origin` mit `https://github.com/dk1aj/VFO-Knob.git` und über `upstream` mit `https://github.com/Guru-RF/VFO-Knob.git` verbunden; `main` verfolgte `origin/main`.
- **Alternativen:** Verbindungen beibehalten; nur einen Remote entfernen; beide Remotes und die Upstream-Zuordnung entfernen; das gesamte lokale Git-Repository löschen.
- **Entscheidung:** Beide GitHub-Remotes, die Tracking-Zuordnung und lokale IDE-Verweise auf `origin/main` werden entfernt. Das lokale Git-Repository einschließlich Historie, Branches, Dateien und vorhandener Benutzeränderungen bleibt erhalten. Auf GitHub vorhandene Repositories werden nicht gelöscht oder verändert.
- **Begründung:** Damit ist das lokale Projekt technisch von GitHub getrennt, bleibt aber lokal vollständig versionierbar und kann bei Bedarf später wieder mit einem bewusst gewählten Remote verbunden werden.
- **Risiken:** `fetch`, `pull` und `push` sind ohne erneute Remote-Konfiguration nicht möglich. Die Trennung widerruft keine bereits zu GitHub übertragenen Inhalte und löscht keine GitHub-Repositories.
- **Freigabestatus:** Vom Betreiber am 2026-12-07 mit „es wird alles freigegeben“ ausdrücklich freigegeben und am selben Tag umgesetzt.

## DEC-011 – Git-Integration im VS-Code-Workspace deaktivieren

- **Status:** `APPROVED`
- **Ausgangslage:** Nach Entfernung aller GitHub-Verbindungen zeigte VS Code weiterhin lokale, unversionierte Dateien und wartete auf einen Commit, weil das lokale Git-Repository absichtlich erhalten geblieben war.
- **Alternativen:** Lokale Änderungen committen; das lokale `.git`-Verzeichnis samt Historie entfernen; Git ausschließlich für diesen VS-Code-Workspace deaktivieren.
- **Entscheidung:** `.vscode/settings.json` erhält `"git.enabled": false`. Das lokale Repository, seine Historie und die Terminal-Git-Funktionen bleiben erhalten.
- **Begründung:** Die Source-Control-Anzeige und Commit-Aufforderung verschwinden, ohne lokale Versionsdaten destruktiv zu löschen.
- **Risiken:** Git-Funktionen sind in VS Code für diesen Workspace nicht verfügbar, bis die Einstellung wieder aktiviert oder entfernt wird. Gegebenenfalls ist ein Neuladen des VS-Code-Fensters erforderlich.
- **Freigabestatus:** Vom Betreiber am 2026-12-07 mit der Aufforderung „schreib doch selber dorthinn“ freigegeben und am selben Tag umgesetzt.

## DEC-012 – Passiver USB-Mitschnitt statt zweitem COM-Zugriff

- **Status:** `APPROVED`
- **Ausgangslage:** Chrome/Web Serial öffnet den Windows-COM-Port exklusiv. Ein zweiter normaler Serial-Port-Leser könnte deshalb nicht parallel arbeiten und würde beim Öffnen beziehungsweise bei DTR/RTS-Initialisierung das Gerät möglicherweise beeinflussen.
- **Alternativen:** Zweiter COM-Zugriff; virtueller COM-Splitter; eigener Kernel-Seriellfilter; externer Hardware-USB-Analyzer; passiver USBPcap/TShark-Mitschnitt unterhalb des COM-Treibers.
- **Entscheidung:** `RF-Guru-Serial-Monitor` verwendet ausschließlich USBPcap/TShark als späteren Capture-Unterbau. Der COM-Port dient nur als lesend ermittelte Geräteauswahl; die Anwendung enthält keinen COM-Open-, Sende- oder Replay-Pfad. TShark-Ausgabe wird live in TX/RX, Baudrate und DTR/RTS umgesetzt. Exporte laufen zwingend durch die Maskierung und vollständige Roh-PCAP-Dateien werden nicht gespeichert.
- **Begründung:** USBPcap kann USB-Transfers unabhängig vom exklusiven Chrome-COM-Handle beobachten. USB-CDC-Daten und die Steueranforderungen `SET_LINE_CODING` sowie `SET_CONTROL_LINE_STATE` liefern die geforderten Nutzdaten-, Baudraten- und Signalinformationen, ohne Daten in Richtung Gerät zu erzeugen.
- **Risiken:** USBPcap ist ein Kernel-Filtertreiber und kann erst nach separater Installation samt Neustart real geprüft werden. Bei mehreren Geräten mit identischer VID/PID am selben Root-Hub ist die Zuordnung nicht eindeutig. Unbekannte proprietäre Binärkennungen können nur über zusätzliche Maskierwerte zuverlässig erkannt werden; exportierte Dateien müssen vor Weitergabe kontrolliert werden.
- **Freigabestatus:** Vom Betreiber am 2026-12-07 ausdrücklich zur vollständigen Implementierung und zum Offline-Test ohne weitere Zwischenfreigaben freigegeben; im freigegebenen Umfang umgesetzt und offline nachgewiesen.
