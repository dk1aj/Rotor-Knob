# ORDER #033 — Start ohne Funkgerät

## Final operator acceptance

On 2026-12-26 the operator accepted the installed Rotor-Knob v0.1.20 and confirmed that all functions work correctly. ORDER #033 is **DONE / ACCEPTED**, and v0.1.20 is the stable primary baseline.

| Operator check | Result |
|---|---|
| Installation | PASS |
| Hardware verification | PASS |
| Startup without a transceiver | PASS |
| WLAN connectivity | PASS |
| Rotor-controller connectivity | PASS |
| Dashboard and rotor operation | PASS |

This acceptance is based on the operator's report. The table below records the earlier offline verification before installation. The existing RSA-3072-signed non-erase package and its build-time manifest are preserved as issued.

## Ursache in v0.1.19

- **CONFIRMED** — Der aus VFO-Knob übernommene `net_task()` rief nach dem WLAN-Beitritt `pick_transport()` auf. Die Rotor-Knob-Variante erreichte dabei den allgemeinen Zweig für `cfg->radio_host`. Der zugehörige NVS-Wert `rthost` war standardmäßig leer. Damit blieb der Task vor dem Clientstart und meldete `no radio address set`. Bei einem gespeicherten alten Hostnamen konnte der Task DNS beziehungsweise mDNS mit einem Zeitfenster von 2.000 ms abfragen und die Suche bei späteren Durchläufen wiederholen. Das aufgerufene `radio_start()` war ein Clock-Kompatibilitätsstub, der sofort Erfolg zurückgab, ohne eine Verbindung aufzubauen. Belege sind `main/app_main.c`, `components/net_prov/net_prov.c`, `components/clock_client/clock_client.c` und das v0.1.19-ELF.
- **CONFIRMED** — `app_main()` startete HTTP über `webcfg_start()` bereits vor der Transportauswahl. Der UI-Task startete `rotor_client_start()` separat. Die Dashboard-Route `root_get()` bediente außerhalb des Einrichtungs-Hotspots die eingebettete Seite direkt. Der Rotor-Client verwendete seinen eigenen Controller-Host und den WLAN-Zustand. Eine physische Blockade von Dashboard oder Rotorsteuerung durch ein ausgeschaltetes Funkgerät ist für v0.1.19 **UNKNOWN**.
- **CONFIRMED** — Der Clock-Stub lieferte `RADIO_LINK_READY` auch bei ausbleibender Rotorrückmeldung. Der Fehlerbericht und `/api/status` zeigten diesen Platzhalter als Verbindungszustand. Der serielle Statusbefehl gab PTT-Diagnosen aus. Auf dem physischen Display signalisiert `NO LINK` fehlende aktuelle Rotor-UDP-Daten. `WIFI SETUP` gehört zur WLAN-Einrichtung.

## Änderung in v0.1.20

Der eigene `rotor_net_task()` verwendet die vorhandenen WLAN-Profile, den Einrichtungs-Hotspot und die Display-Dimmung. Funkgeräteadresse, Namensauflösung und Clientstart entfallen aus diesem Startpfad. Der optionale NVS-Alteintrag und der gemeinsame Kompatibilitätsstub bleiben für bestehende Daten und Schnittstellen erhalten.

Serielle Diagnose und Fehlerbericht zeigen WLAN und aktuelle LIVE-Rückmeldung des Rotorcontrollers getrennt. DEMO wird separat ausgewiesen. `/api/status` behält seine JSON-Struktur. `link` ist bei aktueller LIVE-Rückmeldung `READY` und sonst `DOWN`. Dashboard und CONFIG verwenden diesen Diagnose-Endpunkt nicht. Die Anzeige und die Kommandofreigaben verwenden weiterhin den vorhandenen Rotorstatus. Die Companion-Diagnose verwendet den bestehenden UART1-Status.

Der Build verwendet ESP-IDF 5.5.5, ESP32-S3, `VFO_RADIO=rotorknob`, LVGL 9.3.0 und `sdkconfig.rotorknob`. Build und Prüfprotokolle liegen unter `build_order033/`.

## Abnahmematrix

| ID | Offline-Prüfung | Ergebnis | Hardwarestatus bei Paketerstellung |
|---|---|---|---|
| AC-01 | Produktionstask mit gespeichertem WLAN und ohne Funkgeräteclient oder Resolver | PASS | NOT TESTED |
| AC-02 | Produktionstask ohne erreichbaren Funkgeräte-Endpunkt oder Funkgeräte-Fixture | PASS | NOT TESTED |
| AC-03 | Signiertes Image ohne alten Transceiver-Startpfad. WLAN-Einrichtung weiterhin erreichbar. | PASS | NOT TESTED |
| AC-04 | Gespeichertes WLAN, Einrichtungs-Hotspot mit anschließendem Beitritt und nicht erreichbares WLAN simuliert | PASS | NOT TESTED |
| AC-05 | Gültige LIVE-Antwort auf `AZ?`, getrennt vom WLAN-Zustand erfasst | PASS | NOT TESTED |
| AC-06 | Zielwahl, manuelles GO und PARK, STOP-Priorität und Schutz gegen wiederholte Befehle im Simulator | PASS | NOT TESTED |
| AC-07 | Azimut, Feedbackstatus, DEMO und Drehwinkel im Browser und mit nativem LVGL | PASS | NOT TESTED |
| AC-08 | Fehlende, alte und ungültige Rotorantwort. Wiederverbindung fragt die Position ab. | PASS | NOT TESTED |
| AC-09 | Encoder und Touch-Trefferflächen im nativen LVGL-Test | PASS | NOT TESTED |
| AC-10 | Produktive HTTP-Handler, UDP-Task und gekoppelter UART-Protokolltest | PASS | NOT TESTED |
| AC-11 | Eingebettetes Dashboard, CONFIG und WLAN-Portal bytegleich. Layout-, UI- und Boot-Tests bestanden. | PASS | NOT TESTED |
| AC-12 | ESP32-S3-Build, RSA-3072-Signatur, Manifest, SHA-256 und Flasher-Simulation | PASS | NOT TESTED |

## Regressionen und Nachweise

| Prüfung | Bestätigtes Ergebnis | Protokoll unter `build_order033/` |
|---|---|---|
| WLAN-Start | Drei Fälle mit produktivem WLAN-Task und ohne Funkgeräteclient | `regressions/startup.log` |
| HTTP und NVS | 4.000 HTTP-Antworten ohne zurückbleibende Allokationen. WLAN, LIVE und DEMO getrennt. Authentifizierung, Anforderungsprüfung, Legacy-Migration, Wiederherstellung und Persistenz geprüft. | `regressions/http-status-udp-nvs.log` |
| UDP | Produktiver UDP-Task mit 100 simulierten Ausfällen und Wiederverbindungen ohne Wiederholung von Rotorbefehlen. Zusätzlich sechs Simulator-Tests. | `regressions/http-status-udp-nvs.log`, `regressions/udp.log` |
| UART1 | HELLO, PING und korreliertes PONG, Fragmentierung, CRC und Längenfehler, Timeout und automatische Wiederverbindung. Primär- und Companion-Firmware im Host-Test gekoppelt. | `regressions/uart.log` |
| Browser und CONFIG | Dark/Light, Deutsch/Englisch, 800×480 und Mobilansicht, Trefferflächen, Favoriten, Zielwahl, GO/STOP/PARK und aktuelle Positionsrückmeldung. Geschützte CONFIG-Funktionen und Speicherung geprüft. | `regressions/browser.log`, `regressions/web-config.log` |
| Signiertes Web und Startpfad | Dashboard-Gzip mit 12.067 Bytes, CONFIG mit 23.857 Bytes und Portal mit 5.969 Bytes jeweils identisch mit der signierten v0.1.19. Das v0.1.20-ELF enthält WLAN-Task, HTTP, Rotor-Client und UART-Diagnose. Der alte Funkgeräte-Startpfad sowie seine Adressmeldung fehlen. | `regressions/linked-web.log`, `regressions/linked-startup.log` |
| Natives LVGL | 8.593 Rotorprüfungen, 11.665 Uhrprüfungen und 66 DK1AJ-Bootprüfungen bestanden. 200 CONFIG-/Editor-Zyklen mit 12.800 Encoder-Rastungen bei gleichbleibendem freien LVGL-Speicher. | `regressions/lvgl.log` |
| Flasher | 36 Unit-Tests mit dem archivierten Referenzpaket und zwei GUI-Simulationen der v0.1.20 mit Quellversion und portabler EXE bestanden. | `regressions/flasher-unit.log`, `regressions/flasher-source.txt`, `regressions/flasher-portable.txt` |
| Build und Paket | 169 geschützte Dateien und frühere Paketdateien stimmen mit der vorab erfassten Referenz überein. Native Prüfsumme, Validierungshash und RSA-3072-Signatur sind gültig. | `baseline-hashes.json`, `idf-build.log`, `image-info.log`, `app-signature.log`, `package-verification.json` |

Ein zusätzlicher Screenshot-Pixelvergleich war bei separat gerenderten Aufnahmen nicht reproduzierbar. AC-11 stützt sich offline auf die bytegleichen signierten Ressourcen und die bestandenen Layout- und Eingabetests.

## Signiertes Installationspaket

Das Paket liegt unter `dist/Rotor-Knob-v0.1.20/`. Die signierte App ist 2.035.712 Bytes groß. Ihr SHA-256 lautet `62FFF637721C727798E4BC44FD81F0F00436C32EACDD16C2E4F94D1B5E14CED2`. Größe und SHA-256 aller vier Binärdateien stimmen mit Manifest und Prüfsummendatei überein.

Der bestehende Installationsplan schreibt ohne Full Erase den Bootloader bei `0x0`, die initialen OTA-Daten bei `0xf000` und die primäre App bei `0x20000`. Die vorhandene Partitionstabelle bei `0x8000` wird geprüft und bleibt erhalten. Das Paket enthält die bisherigen Lizenz- und Urheberhinweise. Die Companion-Firmware bleibt auf v0.1.0.

Die Prüfprozedur für weitere autorisierte Installationen steht im [RUNBOOK](../../RUNBOOK.md). Die Hardwareergebnisse der installierten v0.1.20 sind oben unter [Final operator acceptance](#final-operator-acceptance) erfasst.
