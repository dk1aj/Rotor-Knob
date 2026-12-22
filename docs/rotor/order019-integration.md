# ORDER #019 — Integration und Verifikation von Rotor-Knob v0.1.12

**CONFIRMED — Visuelle Freigabe am 22.12.2026 („freigabe“).** Der Betreiber genehmigte den [Phase-A-Entwurf](order019-phase-a/report.md). Die freigegebene Gestaltung ist im produktiven HTML-Dashboard integriert. Die v0.1.11 Basis bleibt als eigenständiges, signiertes Release erhalten. Das hardwareabgenommene v0.1.9 Referenzlayout und der zuletzt dokumentierte v0.1.10 Gerätestand wurden nicht geändert.

![Freigegebene Gestaltung im integrierten Dashboard, simulierter Testdienst](previews/v0.1.12/web-800x480-de-dark.png)

## Umsetzung

- Das vorhandene `components/webcfg/www/dashboard.html` verwendet das freigegebene zweispaltige HTML/CSS/SVG-Layout aus Phase A. Der Kompass misst bei 800 × 480 Pixeln rund 322 Pixel. Die Steuerkarte ist für zwei Statuszeilen geringfügig höher, der Controller-/Einstellungen-Header enthält die vorhandene Sprach- und Themenwahl sowie den tatsächlichen Firmware-/DEMO/LIVE-Status. Die Diagnose bleibt zugänglich. Beim Bearbeiten eines Favoriten ersetzt der Editor vorübergehend die Liste innerhalb derselben Karte; alle zehn Slots bleiben weiterhin speicherbar und STOP bleibt sichtbar. Im Hochformat steht die Steuerkarte am Anfang und bleibt beim Scrollen erreichbar.
- Die Seite fragt ausschließlich die vorhandene `/api/rotor`-Schnittstelle ab. Die bisherigen `request`, `poll` und `operate`-Funktionen, die Request-Header, Basic-Authentifizierung, Generation-/Sitzungs-/Revisionsprüfungen und expliziten Aktionen bleiben die Grundlage. Normale Seitenaufrufe und Status bleiben passwordless gemäß ORDER #018. Geschützte Aktionen verwenden weiterhin die bestehenden Anmeldedaten; `/config` und `/config?login=1` bleiben erreichbar. Konfiguration, WLAN-Portal und serverseitige API wurden nicht bearbeitet. Die Phase-A-Fixtures und Simulationssteuerung befinden sich ausschließlich im isolierten Prototyp.
- ACTUAL ist frische geografische Rückmeldung (weiß im Standarddesign), TARGET der ausgewählte Sollwert 0–450° (gelb). `AZ-ÄNDERUNG` erscheint nur bei unterschiedlichen, frischen Messwerten innerhalb derselben Konfigurationsgeneration und Boot-Sitzung. `GEO. ZIEL` bedeutet, dass der geografische Winkel nach einem gemeldeten GO-Sendevorgang in der vorhandenen Anzeigetoleranz liegt. Die Darstellung bestätigt weder den mechanischen Zielerfolg noch die tatsächliche Motorbewegung. Bei ungültiger, fehlender oder veralteter Rückmeldung verschwinden ACTUAL und die Winkeldifferenz; GO/PARK werden deaktiviert. Zielwahl, Favoritenauswahl und Webseitenzugriff können keine automatische Fahrt auslösen.
- Die vollständige Produktions-API-Zuordnung, der Originaldesignvergleich und die Untersuchung der nicht unterstützten Geschwindigkeits-, Lock- und OL-Funktionen sind im [Phase-A-Bericht](order019-phase-a/report.md) dokumentiert. Die RotorControl-Referenz aus dem [Apache-2.0-Projekt](https://github.com/stefan-wr/esp-rotor-control/tree/5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44) wurde auf lokale HTML/CSS/SVG-Elemente umgesetzt. Die ursprüngliche Lizenz und der Herkunftsnachweis befinden sich in `LICENSE`, `NOTICE`, `THIRD_PARTY_LICENSES` und `web-upstream.md`. Externe Schriftdateien, CDN-Requests, Vue, FontAwesome, neue Netzwerkdienste und Motorsteuerung sind nicht enthalten.

## Browser- und Funktionsnachweise

Die folgenden Screenshots zeigen die **tatsächlich integrierte Produktions-HTML** mit einem ausschließlich lokalen HTTP-Testdienst. Es handelt sich um simulierte Rotorwerte, keine reale Messung.

| Ansicht 800 × 480 | Screenshot |
| --- | --- |
| Deutsche Standardansicht, dunkel | [Dashboard](previews/v0.1.12/web-800x480-de-dark.png) |
| Englische Standardansicht | [Dashboard](previews/v0.1.12/web-800x480-en-dark.png) |
| Deutscher Favoriteneditor, hell | [Editor](previews/v0.1.12/web-800x480-de-light-editor.png) |
| Beobachtete Azimutänderung | [Änderung](previews/v0.1.12/web-state-azimuth-change.png) |
| ACTUAL 90° bei TARGET 450°, geografische Übereinstimmung | [Geografisches Ziel](previews/v0.1.12/web-state-geographic-target.png) |
| Veraltete Rückmeldung | [Stale](previews/v0.1.12/web-state-stale.png) |
| Fehlende Rückmeldung | [Missing](previews/v0.1.12/web-state-missing.png) |
| Verbindungsabbruch | [Disconnected](previews/v0.1.12/web-state-disconnected.png) |

**CONFIRMED:** `build_rotorknob/order019-v012-browser.log` bestätigt, dass im frischen Edge-Profil weder ein Login noch gecachte Zugangsdaten für die normale Seite und eine Helligkeitsänderung nötig waren. Bei 800 × 480 sind alle 27 Controls erreichbar (12 während der Favoritenbearbeitung), ohne Scrollleisten und überdeckte Controls. Deutsch/Englisch, Hell/Dunkel, 1024 × 600, Desktop und 390 × 844 funktionieren. Zwei Browser-Sitzungen, maximale Zielwerte, lange Favoritennamen, simulierte GO/STOP/PARK-Anforderungen, Änderung der Generation, LIVE/DEMO, veraltete/fehlende Rückmeldung, Unterbrechung und Reload ohne Replay wurden geprüft. Zwei zunächst festgestellte Pixel Überlauf an den numerischen Wertefeldern wurden mit den finalen Zeilenhöhen und Abständen korrigiert und erneut geometrisch getestet.

**CONFIRMED:** `order019-v012-web-api.log` bestätigt die unverändert geschützten Produktions-HTTP-Handler, Credential-Redaktion, geschützte gemischte Einstellungen, CSRF, Revisionen und Zurückweisung nicht autorisierter Befehle. `order019-v012-web-config.log` bestätigt die bestehende Konfigurationsseite. `order019-v012-firmware-offline.log` bestätigt NVS, UDP-Feedback/Kommandos, DEMO-Isolation und 100 Verlust-/Wiederverbindungszyklen ohne zusätzliche Bewegungsbefehle. `order019-v012-udp.log` meldet 6/6 erfolgreiche Tests.

**CONFIRMED:** `order019-v012-native.log` meldet 8.593 native LVGL-Prüfungen und 0 Fehler, einschließlich beider Displayrotationen, STOP-Eingabefläche, Nadel-/Bediengeometrie, 200 CONFIG-/Editor-Zyklen und 12.800 Encoder-Rastungen. Die freien Bytes im Host-LVGL-Pool blieben bei 981.864, der größte freie Block bei 978.376. Die bestehenden 31/31 Flasher-Unit-Tests mit isolierten historischen Plan-Fixtures und den neuen verifizierten Images, der Paketvalidator und die vorhandene eingefrorene Windows-EXE bestanden den simulierten Test ohne Gerätezugriff (`order019-v012-flasher-unit.log`, `order019-v012-flasher-exe-smoke.txt`, `order019-v012-final-verification.log`).

## Ressourcen und Build

| Kennzahl | v0.1.11 | v0.1.12 |
| --- | ---: | ---: |
| Eingebettetes Dashboard HTML | 27.637 Byte | 29.179 Byte |
| Gzip-Dashboard | 8.681 Byte | 9.570 Byte (+889) |
| Signierte App | 1.773.568 Byte | 1.773.568 Byte |
| Freier Platz in 3 MiB App-Partition | 1.372.160 Byte | 1.372.160 Byte |
| Statisches IRAM | 16.384 Byte | 16.384 Byte |
| Statisches D/IRAM | 207.018 Byte | 207.018 Byte |
| Externes BSS | 84.116 Byte | 84.116 Byte |
| Simuliertes Loopback-GET, 20 Aufrufe, Median/Maximum | 18,21 / 131,69 ms | 20,80 / 42,43 ms |
| Browser 100 DOM-Updates (PC) | — | 5,2 ms JS; 19,7 ms Renderer-Task |
| Browser-JavaScript-Heap (PC) | — | 1.410.712 Byte |

Die Ressourcenmessung des ESP-IDF-ELF, das lokal signierte Image sowie der tatsächliche HTML-/Gzip-Ressourcenvergleich stammen aus `order019-v012-size.txt`, `order019-v012-build.log` und `order019-v012-web-image.log`. Die SDK-Konfiguration ist SHA-256 `0CB36C740AF02F2894D7648A5855D6538AB80C5D6CFC41E2E1C6112E256D3760` identisch. ESP-IDF 5.5.5, ESP32-S3, `VFO_RADIO=rotorknob`, LVGL 9.3 und der vorhandene RSA-3072-Schlüssel wurden genutzt. Die signierte App v0.1.12 hat SHA-256 `5693D8D74E3E36FEE6F4A35301A4686C63F8362D6EC96C172EBB3A78B74B7B68`; Image-Prüfsumme, Validierungshash und RSA-Signaturblock 0 wurden verifiziert.

**CONFIRMED:** Das Ausgangsinventar mit 134 Dateien zeigt genau die autorisierten Produktionsänderungen (`dashboard.html`, Rotor-Knob-Versionsangabe in `CMakeLists.txt`). 132 davon sind byteidentisch erhalten, darunter alle 123 zuvor vorhandenen Release-Dateien. Konfigurations-HTML (11.354 Byte inkl. Terminator), WLAN-Portal (5.965 Byte), SDK-/Partitionsdaten und Hardware-/Backend-Quellen sind unverändert. Quelle, ELF und signierte Ressourcen stimmen überein. Das erzeugte Partitionslayout und die OTA-Initialdaten entsprechen v0.1.11 bytegenau; der erzeugte Bootloader unterscheidet sich nur in sechs Zeitstempel-Bytes. Das neue Paket verwendet daher die drei bereits verifizierten Layout-Binärdateien. Der Non-Erase-Plan vergleicht `0x8000` und schreibt `0x0`, `0xf000`, `0x20000` erst bei gesondert freigegebener Installation.

**Signiertes Release:** `dist/Rotor-Knob-v0.1.12/` enthält das verifizierte App-Image, die drei Layout-Images, SHA256SUMS, Manifest, Installationsbeschreibung und Lizenz-/Herkunftshinweise. Alle vier Dateien wurden im fertigen Paket erneut auf Größe und Hash geprüft, die App-Signatur wurde erneut mit dem vorhandenen Schlüssel verifiziert. Alle 13 800 × 480 Dashboard-Captures aus Phase C haben exakt die geforderte Auflösung.

## Nachprüfung vor ORDER #021 und Hardwareabnahme

**CONFIRMED:** Am 22.12.2026 bestätigte der Betreiber ausdrücklich „v0.1.12 ist installiert und von mir hardwareseitig abgenommen“ und genehmigte danach ausschließlich lesende HTTP-GET-Prüfungen. Der Gerätestatus meldete v0.1.12, WLAN-Verbindung, LIVE und gültige Controller-Rückmeldung. Die vom Gerät ausgelieferten HTML-Ressourcen für `/` und `/config` stimmten bytegenau mit den Produktionsquellen überein. Beide Seiten und `/api/rotor` antworteten ohne Zugangsdaten mit HTTP 200; `/api/config` und `/api/report` blieben mit HTTP 401 geschützt. In zwei unabhängigen neuen Edge-Profilen passte die echte Geräte-Webseite bei 800 × 480 Pixeln ohne Scrollen. Das WLAN-Passwortfeld war leer und die Konfiguration zugänglich. Ein ausschließlich im Testbrowser simulierter Verbindungsabbruch deaktivierte GO/PARK und zeigte ACTUAL als nicht verfügbar. Die zweite Sitzung blieb verbunden. Nach Wiederverbindung waren die Werte wieder verfügbar. 47 abgefangene GET-Anfragen und 80 verfügbare Statusstichproben in der abschließenden Zwei-Sitzungs-Prüfung; keine Schreibanforderung, kein Authorization-Header, keine externe Anfrage. Boot-Sitzung, Konfigurationsgeneration und Command-Revision blieben unverändert.

| Reale Messung | Ergebnis |
| --- | ---: |
| 20 direkte HTTP-GET Statusabrufe, Median / Maximum | 78,45 / 109,39 ms |
| 5 Dashboard-Aufrufe bzw. Reloads in zwei frischen Browserprofilen, Median / Maximum | 567,6 / 698,2 ms |
| Interner Heap vor / während / nach Zwei-Sitzungs-Prüfung | 80.967 / 76.659–79.755 / 80.967 Byte |
| Interner Minimum-Freiheap | 39.828 Byte |
| Freier PSRAM vor / während / nach | 7.603.140 Byte |
| PSRAM-Minimum-Freiheap | 7.602.972 Byte |
| CPU-Auslastung ESP32-S3 | **NOT MEASURED** |

Beim ersten parallelen Test mit zwei Browserprofilen und einem zusätzlichen direkten HTTP-Client wurde eine TCP-Verbindung geschlossen. Das Gerät antwortete anschließend wieder mit gültiger Rückmeldung. In der Wiederholung wurden die Statusdaten direkt aus den beiden geöffneten Browsern ausgelesen; alle 80 Stichproben waren verfügbar und der freie interne Heap erreichte nach dem Schließen wieder den Ausgangswert. Damit ist die Zwei-Sitzungs-Prüfung bestanden. Der zusätzliche dritte Abruf ist als beobachtete Einschränkung dokumentiert. Die lokale Browserunterbrechung prüft die Web-Wiederverbindung, keine physische WLAN-Unterbrechung des Geräts.

**CONFIRMED:** Erneute Offline-Prüfungen vor ORDER #021: 8.593 LVGL-Prüfungen ohne Fehler, alle sechs UDP-Tests, 100 simulierte UDP-Verlust-/Wiederverbindungszyklen, Produktions-HTTP- und JavaScript-Prüfungen sowie die vollständigen 800 × 480 Browserregressionen bestanden. Zwei Timingprobleme in den Testwerkzeugen wurden durch korrektes Warten auf die Simulatorverarbeitung und den DOM nach Reload behoben. Beide signierten Release-Pakete v0.1.11 und v0.1.12 wurden erneut mit dem vorhandenen RSA-Schlüssel und Manifestprüfungen verifiziert. Die 36 Flasher-Unit-Tests und die installierte EXE-Simulation aus ORDER #020 bestanden erneut. Belege: `build_rotorknob/order021-review-*` einschließlich `order021-review-device-http.log`, `order021-review-device-browser-final.log`, `order021-review-browser-final.log`, `order021-review-native.log` und `order021-review-packages.log`. Die ursprünglichen Paket-Metadaten bleiben unverändert und liegen zusätzlich unter [v0.1.11](releases/v0.1.11/manifest.json) und [v0.1.12](releases/v0.1.12/manifest.json) vor.

**CONFIRMED — akzeptierte Messgrenze:** Der Betreiber hat Option 2 ausdrücklich freigegeben. CPU-Auslastung: **NOT MEASURED**. Die öffentliche Rotor-API liefert keinen CPU-Messwert. Die Hardwareabnahme ist bestätigt und die Messgrenze akzeptiert. Zusätzliche CPU-Instrumentierung, Zugriff auf Zugangsdaten und Firmwareänderungen sind ausgeschlossen. Die physische Bedienbarkeit hat der Betreiber abgenommen. Eine unabhängige Messung der Touch-Latenz oder tatsächliche WLAN-Unterbrechung am Gerät wurde nicht durchgeführt. Der 24-Stunden-Stabilitätstest bleibt gemäß früherer Betreiberentscheidung geschlossen. Mit visueller Freigabe, Firmwareintegration, Offline-Regressionsprüfungen, erneuter Signatur-/Paketprüfung, lesender Realgeräteprüfung und dokumentierter Betreiberabnahme sind die vereinbarten Phasen A, B und C abgeschlossen.
