# ORDER #019 — Phase A, RotorControl-Weboberfläche 800 × 480

**Ergebnis: CONFIRMED — Visueller Prototyp fertig. Der Betreiber hat am 22.12.2026 die visuelle Freigabe erteilt.** Dieser Bericht dokumentiert die abgeschlossene Phase A. Der [Integrationsbericht](../order019-integration.md) dokumentiert Phase B/C.

[Interaktiven HTML-Prototyp öffnen](prototype.html) · [Originalreferenz](reference-controller.png) · [Prüfmessungen](verification.json)

Die Vorschau arbeitet ausschließlich mit lokalen Beispieldaten. Über „Einstellungen“ lassen sich die sieben Simulationszustände, Deutsch/Englisch sowie das helle oder dunkle Design auswählen. Die Kompassskala, alle zehn Favoritenplätze, der Zieleingang und die drei Befehle sind bedienbar. Die Simulation ist im Header durchgehend gekennzeichnet. Die Seite enthält keine Netzwerkaufrufe und sperrt Verbindungen zusätzlich per Content Security Policy. Eine Installation ist für die Vorschau nicht erforderlich.

## 1. Voruntersuchung und Ausgangsstand

- **CONFIRMED:** In `STATUS.md` und `SPEC.md` ist v0.1.9 als vom Betreiber hardwareabgenommene Version dokumentiert. v0.1.10 ist die zuletzt dokumentierte Geräteidentifikation aus ORDER #017. Der 24-Stunden-Test wurde auf Betreiberanweisung beendet. Der tatsächliche gegenwärtige Gerätestand ist in Phase A unbekannt.
- **CONFIRMED:** ORDER #018 ist softwareseitig abgeschlossen. v0.1.11 ist das aktuelle lokal signierte, offline geprüfte Release. `CMakeLists.txt` und `dist/Rotor-Knob-v0.1.11/manifest.json` bestätigen diese Version. SHA-256 der signierten App: `D587A263C21BBE81AF009C79065BE4F66BD1F70106C364407A258806D204EB8D`. Die Hardwareabnahme von v0.1.11 ist offen. Eine spätere Integration würde bei unverändertem Versionsstand als v0.1.12 vorgesehen; die Versionsanhebung erfolgt erst nach entsprechender Freigabe.
- AGENTS, RTK, SPEC, PLAN, STATUS, DECISIONS, CHANGELOG, TODO und RUNBOOK wurden berücksichtigt. CodeGraph zeigte die Abhängigkeiten `root_get`, `config_page`, `rotor_get`, `rotor_json`, `rotor_post`, `rotor_public_save`, `rotor_client_status` und `rotor_client_command_checked`. Die bestehende Struktur nutzt `components/webcfg/www/dashboard.html` mit inline CSS, SVG und JavaScript, `rotor.html` für CONFIG und `portal.html` für WLAN-Einrichtung. `components/webcfg/CMakeLists.txt` komprimiert das Dashboard mit Python/gzip und bindet es nur im Rotor-Knob-Build ein. Die HTTP-Anfragen bleiben die Verbindung zur Firmware; der UDP-Client spricht mit der Produktionssteuerung.

## 2. Originaldesign

**CONFIRMED:** GitHub `main` und der bereits dokumentierte Stand `5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44` stimmen bei Screenshot, `main.scss`, `MainView.vue` und LICENSE überein. Das Originalbild hat 1106 × 804 Pixel. Die Git-Blob-ID `828870989393ba1acef3e9e9d1471807492d51d2` wurde mit der lokal abgelegten Kopie verglichen. Das Bild dient nur zum visuellen Vergleich. [Originalprojekt und Screenshot](https://github.com/stefan-wr/esp-rotor-control/blob/main/assets/controller-rot.png), [Apache-2.0-Lizenz](https://github.com/stefan-wr/esp-rotor-control/blob/main/LICENSE).

| Original | Übernahme in die Vorschau |
| --- | --- |
| `main.scss` definiert Petrol `#1a3a42`, `#214752`, `#285562`, `#306676`, Gelb `#f5d33c` und Weiß `#f7f7f7`. | Dieselbe Palette für Header, Hintergrund, Karten, Wertefläche und Aktionsknöpfe. Ein roter unterer Rand kennzeichnet STOP zusätzlich. |
| Inter 400/700, lokal eingebettete WOFF2-Dateien; Icons aus FontAwesome. | Leichte lokale Schriftkette `Inter, Segoe UI, Arial, sans-serif`, Schriftstärken 400/700, eigene kleine SVG-Icons. Keine Font- oder Icon-Datei wird eingebettet oder aus dem Internet geholt. |
| `MainView.vue`: große Kompasskarte links, rechte Karten für Handdrehen, Geschwindigkeit, Sperre und Favoriten; responsive Spaltenbreiten und einspaltige Ansicht bei kleineren Breiten. | Zweispaltige Anordnung für den Zielbildschirm mit Rotorsteuerung und Favoriten rechts. Die 800 × 480 Ansicht passt den Inhalt an die feste Höhe an. Kleinere Ansichten umbrechen. |
| `Compass.vue`: petrolfarbener Kreis, weißer Außenring, Haupt- und Nebenstriche, acht Spitzen, innere Achsen/Kreis, Kompassrichtungen und nummerierte gelbe Favoritenpunkte. Weißer großer Zeiger, transparenter Zielzeiger, mittige Richtungs-/Winkelanzeige. | Neu berechnete SVG-Geometrie mit denselben prägenden Elementen. Weißer ACTUAL- und gelber, transparenter TARGET-Zeiger bleiben auch bei gleichem Winkel unterscheidbar. Gedämpfte Grade und Himmelsrichtungen sind für 800 × 480 lesbarer. Favoritenmarken zeigen gespeicherte Ziele geografisch an. Bei eng benachbarten Marken bleibt jeweils eine sichtbar. Alle Favoriten sind über die rechte Liste verfügbar. |
| `CompassInfoBox.vue`: Position, Zielposition und Zeit. | ACTUAL, TARGET und geografische Winkeldifferenz in der helleren petrolfarbenen Wertebox. Die vorhandene Winkeldifferenz hat Vorrang vor einer Uhr. |
| `Header.vue`: Verbindungs-LED, schmale Kopfzeile, unterstrichene aktive Controller-Navigation. | Dieselbe Gestaltung mit Rotor-Knob, Version, Status, Kennzeichnung SIMULATION und Einstellungen. |

Quellbelege: [CSS](https://github.com/stefan-wr/esp-rotor-control/blob/5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44/vue-app/src/assets/main.scss), [MainView](https://github.com/stefan-wr/esp-rotor-control/blob/5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44/vue-app/src/views/MainView.vue), [Header](https://github.com/stefan-wr/esp-rotor-control/blob/5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44/vue-app/src/components/Header.vue), [Compass SVG](https://github.com/stefan-wr/esp-rotor-control/blob/5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44/vue-app/src/components/Compass.vue), [Kompasswerte](https://github.com/stefan-wr/esp-rotor-control/blob/5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44/vue-app/src/components/CompassInfoBox.vue), [Kartenstil](https://github.com/stefan-wr/esp-rotor-control/blob/5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44/vue-app/src/components/CardCollapsable.vue).

### Visueller Vergleich

**Original RotorControl, 1106 × 804:**

![Originalreferenz](reference-controller.png)

**Rotor-Knob-Prototyp, 800 × 480:**

![Zwei verschiedene Winkel](800x480-different.png)

Die Proportionen und die verschachtelten Petrolflächen orientieren sich am Vorbild. Der Platz der nicht unterstützten Karten kommt dem größeren Kompass und der vollständig erreichbaren Favoritenliste zugute. Die zehn Favoritenplätze erscheinen als zwei mal fünf Zeilen. Der unterstrichene Controller-Tab, gelbe Buttons, runde Panelkanten, der weiße Skalenring, das Fadenkreuz und die mittige Anzeige bleiben prägend. Die aufbereitete Vorschau verwendet echte HTML-Elemente und SVG-Knoten; es gibt kein eingebundenes Hintergrundbild.

## 3. Funktionen und vorhandene Schnittstellen

**CONFIRMED —** Die folgenden Funktionen sind im aktuellen Quellcode verfügbar. Phase A führt lediglich passende lokale Simulationen aus. Die konkrete spätere Bindung nutzt die bereits geprüften Handler in `components/webcfg/webcfg.c`.

| Funktion im Entwurf | Vorhandene Rotor-Knob-Schnittstelle |
| --- | --- |
| Startseite, Konfiguration, Status | `GET /`, `GET /config`, `GET /api/rotor` ohne Login gemäß ORDER #018. Geschützter Login bewusst über `/config?login=1`. |
| Verbindung, ACTUAL, TARGET, Differenz | JSON-Felder `wifi_connected`, `position_valid`, `position_tenths`, `feedback_age_ms`, `link_ok`, `target`, `simulated`, `fields.demo`. 3 s maximale Feedback-Frische. `position_tenths` beschreibt ausschließlich geografische Grad. Der TARGET ist ein mechanischer Sollwert 0–450°. Die Differenz ist die kürzeste geografische Winkelabweichung modulo 360°. |
| Zielwahl per Skala oder Eingabefeld | `POST /api/rotor`, `action: target`, `target: 0…450` als Ganzzahl. Kompasswahl 0…359. Authentifizierung erforderlich. Die Zielwahl allein startet keine Fahrt. |
| GO | `action: go`, `target`, aktuelle `generation`, `web_session`, `command_revision`. Server prüft aktuelle Auswahl, Verfügbarkeit und Revision. UDP-Sendestatus ist keine Controller-Bestätigung. |
| STOP | `action: stop`, priorisiert den bestehenden Pending-Befehl. Authentifizierung erforderlich. STOP bleibt sichtbar; bei Browsertrennung wird die fehlende Verbindung angezeigt. |
| PARK | `action: park`, aktuelle `generation`, `web_session`, `command_revision`. Controller entscheidet über die tatsächliche Durchführung. |
| Favoriten | `favorites` und `favorite_revision`. Zehn vorhandene NVS-Plätze. `action: favorite`, `slot`, `revision`, `name`, `target`. Leerer Name löscht den Platz. Auswahl bleibt `action: target`; Editieren/Löschen erfordert Login. Namen maximal 30 UTF-8-Bytes. |
| Bewegungshinweis | **INFERRED:** Aufeinanderfolgende frische geografische Messwerte können eine Azimutänderung zeigen. Der Prototyp zeigt `AZ-ÄNDERUNG` aus den simulierten aufeinanderfolgenden Werten. Die API enthält keinen bestätigten Motorzustand, keine Drehrichtung und keine Bewegungsbestätigung. Bei geografisch übereinstimmenden Werten erscheint im Beispielszenario `GEO. ZIEL`. Der tatsächliche mechanische Zielerfolg ist damit nicht bestätigt. |

Alle POST-Anfragen nutzen bei späterer Integration weiterhin `X-Rotor-Request: 1`; die Serverautorisierung für Zielwahl, Favoriten, GO/STOP/PARK und administrative Funktionen sowie die vorhandene CSRF-, Revisions- und Validierungslogik bleiben erhalten. Es gibt keine automatische Wiederholung oder Wiederaufnahme einer Bewegung. Die Konfigurationsseite aus ORDER #018 bleibt erhalten; im Prototyp öffnet die Schaltfläche lediglich einen lokalen Einstellungsdialog für die Vorschau. Die spätere Funktion wird wieder auf die bestehende Konfigurationsseite verwiesen. Die API und das eingebettete Dashboard wurden in Phase A nicht bearbeitet. Die von ORDER #018 als nicht geheim freigegebenen Exportfelder bleiben die einzige Grundlage für einen zugangslosen Export; gespeicherte WLAN-Passwörter und andere Zugangsdaten werden weiterhin serverseitig geschützt.

### Nicht unterstützte Funktionen

- **CONFIRMED — Geschwindigkeit:** Geprüfter Controller-Stand `e2ce989e8b78493b83eb21828f885c96f4ef542c`. Das Original [SpeedControl.vue](https://github.com/stefan-wr/esp-rotor-control/blob/main/vue-app/src/components/SpeedControl.vue) bietet 0–100 in 10er Schritten; es sendet einen Speed-Wert per WebSocket. In `src/rotctld.cpp`, `moveCommand()` der Produktionssteuerung werden die Richtungen 8/16 und Geschwindigkeit −1 oder 1–100 syntaktisch akzeptiert, der Speed-Wert wird jedoch nicht weiterverwendet. `requestManual` erhält nur Richtung und Zeitpunkt. `src/manual_motor_control.cpp`, `writeOutputs()` steuert digitale CW/CCW-Ausgänge. Der PST-Kanal und der Rotor-Knob-HTTP-Handler haben keine Geschwindigkeitsfunktion. Es gibt daher keinen funktionsfähigen Geschwindigkeitsregler. [Controller rotctld](https://github.com/dk1aj/Yaesu-G1000DXC-Remote/blob/e2ce989e8b78493b83eb21828f885c96f4ef542c/src/rotctld.cpp#L214), [Motorsteuerung](https://github.com/dk1aj/Yaesu-G1000DXC-Remote/blob/e2ce989e8b78493b83eb21828f885c96f4ef542c/src/manual_motor_control.cpp#L10), [PST-Kommandos](https://github.com/dk1aj/Yaesu-G1000DXC-Remote/blob/e2ce989e8b78493b83eb21828f885c96f4ef542c/src/azimuth_control.cpp#L49).
- **CONFIRMED — Handdrehen und Sperre:** Das Original bietet gehaltene Links-/Rechtsdrehknöpfe, Geschwindigkeitssteuerung und eine Mehrbenutzersperre nach Bedienername. Die präzise Zielwahl und GO/STOP/PARK des Rotor-Knob sind verfügbar. Die bestehende API hat keinen CW/CCW-Handdrehbefehl und keinen Mehrbenutzer-Lock. Gegen veraltete Befehle wirken bereits Generation, Web-Sitzung und Revisionen; es gibt keinen zusätzlichen Lock-Mechanismus. [Original Handdrehen](https://github.com/stefan-wr/esp-rotor-control/blob/main/vue-app/src/components/ManualRotation.vue), [Original Lock](https://github.com/stefan-wr/esp-rotor-control/blob/main/vue-app/src/components/Lock.vue), [Original Favoriten](https://github.com/stefan-wr/esp-rotor-control/blob/main/vue-app/src/components/Favorites.vue).
- **CONFIRMED — Überlappung:** Die Rückmeldung auf UDP 12001 `AZ:x.y` ist geografisch modulo 360. Die mechanischen Umdrehungsanteile und Endlagen sind daraus nicht bestimmbar. Die OL-Anzeige des Vorbildes entfällt. Die Controller-Priorität für frische WSJT-X-Ziele bleibt bei GO bestehen. [Controller README](https://github.com/dk1aj/Yaesu-G1000DXC-Remote), [PST-Rückmeldung](https://github.com/dk1aj/Yaesu-G1000DXC-Remote/blob/e2ce989e8b78493b83eb21828f885c96f4ef542c/src/pstrotator.cpp#L139).
- Antenna Bearing ist weiterhin CANCELLED / NOT PLANNED. Kalibrierung, mechanische Motorsteuerung, externe Dienste und Internet-Fernsteuerung gehören nicht zum Prototypumfang. Die vorhandenen Favoriten bleiben die einzige Datenbasis.

## 4. Layout und Bildschirmzustände

**CONFIRMED:** Edge mit Gerätefaktor 1 und einer Browserinhaltsfläche von exakt 800 × 480 Pixeln. Kein Browser-Zoom. Kopfzeile 40 Pixel, Außenabstand 8 Pixel, Spaltengap 8 Pixel. Linkes Panel 434,5 × 424 Pixel, rechtes 341,5 × 424 Pixel mit Steuerkarte 146 Pixel und Favoritenkarte 270 Pixel, Abstand 8 Pixel. Äußerer Kompassdurchmesser einschließlich Skalenmarkierungen 321,6 Pixel. Die drei Befehle sind mindestens 42 Pixel hoch, die Navigation und Editierbuttons mindestens 40 Pixel. Der STOP-Knopf bleibt während der Favoritenbearbeitung und in den Fehlerzuständen sichtbar und bedienbar.

| Zustand (alle simuliert) | Screenshot |
| --- | --- |
| Verbunden, bereit, beide Zeiger auf 72° | [800 × 480 — verbunden](800x480-normal.png) |
| ACTUAL 72°, TARGET 128°, 56° geografische Differenz | [800 × 480 — verschiedene Winkel](800x480-different.png) |
| Sich ändernde simulierte Rückmeldung, ACTUAL 218,4°, TARGET 248° | [800 × 480 — Azimutänderung](800x480-moving.png) |
| Geografische Übereinstimmung bei 128° | [800 × 480 — geografisches Ziel](800x480-reached.png) |
| Browserverbindung getrennt, letzter TARGET sichtbar | [800 × 480 — getrennt](800x480-offline.png) |
| Veraltete Rückmeldung, ACTUAL verborgen | [800 × 480 — veraltet](800x480-stale.png) |
| Fehlende Rückmeldung, ACTUAL verborgen | [800 × 480 — fehlend](800x480-missing.png) |

Die Bezeichnung `SIMULATION` ist in jeder Ansicht sichtbar. Die Differenz und ACTUAL werden bei fehlender/veralteter Rückmeldung durch `---` ersetzt; der TARGET bleibt als Anforderung erkennbar. Bei getrennter Verbindung erscheint `LETZTER TARGET`. GO und PARK sind ohne frisches Feedback deaktiviert. STOP ist weiterhin bedienbar; bei getrennter Verbindung meldet die Vorschau die Nichtverfügbarkeit. Es wird kein reales Signal gesendet. Die Simulationszustände werden im Browser über den Einstellungsdialog oder den Parameter `?state=normal|different|moving|reached|offline|stale|missing` gewählt. `&capture=1` fixiert den Screenshotzustand.

## 5. Ressourcen und Prüfungen

| Kennzahl | Ausgangsbasis v0.1.11 | Phase-A-Prototyp |
| --- | ---: | ---: |
| Dashboard HTML | 27.637 Byte | 29.190 Byte, einschließlich Simulation |
| gzip, deterministisch | 8.681 Byte | 9.399 Byte (+718, etwa 8,3 %) |
| Signierte App / frei in OTA-App-Partition | 1.773.568 / 1.372.160 Byte | Ohne Firmware-Build |
| Statisches IRAM / D/IRAM / externes BSS | 16.384 / 207.018 / 84.116 Byte | Messung erst nach Integration |
| HTTP GET-Antwortzeit | 18,21 ms Median und 131,69 ms Maximum, 20 Aufrufe des ORDER-018-Loopback-Mocks | Lokaler Datei-Load im Edge-Test, Median 101,4 ms einschließlich Testnavigation/Warteabfrage |
| Browser-rendernder JavaScript-Heap | Vorhandener Bericht enthält keine Browser-Heap-Messung | 4.647.216 Byte (Edge auf dem PC) |
| 100 Aktualisierungen der DOM-Werte/Nadeln | Nicht vergleichend gemessen | 4,1 ms JavaScript-Messdauer; 4,7 ms Renderer-Task-Differenz im aktiven Tab. Keine Messung der gesamten Pixel-Ausgabe |

Belege: `dist/Rotor-Knob-v0.1.11/manifest.json`, `build_rotorknob/order018-browser.log`, `build_rotorknob/order018-size.txt`, `build_rotorknob/order019-final-capture.log`, `verification.json`. Die Phase-A-Kompressionsgröße ist eine Schätzung, da Fixtures, Szenarioauswahl und Simulationslogik später aus dem Produktions-Dashboard entfernt werden. Es gibt keine externen Fonts, Vue-Laufzeit, Iconsammlungen oder CDN-Aufrufe.

**CONFIRMED — Offline-Browserprüfung:** Sieben Szenarien × 27 sichtbare, per Browser-Hit-Test erreichbare Controls. Dokument- und Viewportgröße stimmen in allen Szenarien exakt überein; keine überlappenden Status-/Skalenbeschriftungen. Geprüft wurden wiederholtes Laden, zwei unabhängige Browser-Tabs, Wiederverbindung mit Fixtures, Zielauswahl per Kompass, Eingabe und Favorit, 0–450-Grenzen, Bearbeitung/Löschen bestehender Slots und explizite simulierte GO/STOP/PARK-Aktionen. Der initiale Entwurf zeigte eine Überdeckung am 330°-Label im Bewegungsbeispiel. Das verkürzte Statuslabel und korrigierte Panelhöhe beseitigen sie; der finale Test enthält eine geometrische Überlappungsprüfung. Alle Browser-Szenarien wurden erneut gerendert. Keine externen Seitenrequests; kein Befehls- oder HTTP-Zugriff zum Rotor. Die ergänzenden Responsive-Prüfungen bei 1024 × 600 und 390 × 844 bestanden ebenfalls; STOP blieb im Hochformat vor und nach dem Scrollen erreichbar. 134 vorhandene Release- und relevante Firmware-/Build-Eingabedateien wurden vor und nach Phase A per SHA-256 verglichen und stimmen bytegenau überein.

**UNKNOWN — Geräteabhängige Messungen:** Aktueller ESP32-S3-Freiheap, Low-Watermark, CPU-Auslastung, reale HTTP-Zeiten, Reaktionsfähigkeit des physischen Knobs unter mehreren Browser-Sitzungen und reale Netzwerkunterbrechung/-wiederherstellung können im isolierten Prototyp nicht erhoben werden. Die vorhandenen 8.593 erfolgreichen LVGL-Checks und UDP-/HTTP-Regressionsbelege aus ORDER #018 bilden die Offline-Basis. Phase C prüft die Gerätebedienbarkeit separat nach Integration und autorisierter Hardware-Diagnostik. Für Heap stehen bereits `internal_free`, `internal_min_free`, `psram_free` und `psram_min_free` in `/api/rotor` bereit. Eine gerätespezifische CPU-Messmethode muss separat verifiziert werden. Die abgebrochene Langzeitmessung bleibt abgeschlossen.

Reproduktion im Projektverzeichnis mit den bereits verfügbaren Python-Abhängigkeiten:

```powershell
python docs/rotor/order019-phase-a/capture.py
```

Das Skript öffnet den Prototyp als lokale Datei in einem frischen Edge-Profil, misst und prüft die Elementgeometrie, speichert die sieben PNG-Bilder ohne Skalierung und schreibt `verification.json`.

## 6. Lizenz und Freigabe

RotorControl ist Apache-2.0-lizenziert. Die hier verwendeten Stilmerkmale, Compass-Darstellung und mathematischen Methoden sind in `prototype.html` als angepasst gekennzeichnet. Die Original-Lizenz und die zutreffenden Projekt- bzw. Herkunftshinweise liegen als `LICENSE` und `NOTICE` bei. Die Bilder sind visuelle Testartefakte. Die vollständige Firmware, Produktions-API, physische Anzeige, Controller-Kommunikation, bestehende Release-Images und Hardware sind bis zur Freigabe unverändert. **Phase A endet hier.**

**Freigabe erteilt:** Der Betreiber hat den Entwurf am 22.12.2026 ausdrücklich visuell freigegeben. Die Integration folgt der freigegebenen Gestaltung und dem im Auftrag beschriebenen API- und Sicherheitsumfang.
