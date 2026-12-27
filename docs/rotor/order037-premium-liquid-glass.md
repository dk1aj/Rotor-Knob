# ORDER #037 — Premium Liquid Glass

Das Web-Dashboard ist ab einer Viewport-Breite von 800 CSS-Pixeln genau 800 × 480 Pixel groß und beginnt bei X=0, Y=0. Cyanfarbene Lichtreflexe, abgestufte Glasflächen und gewölbte Amber-Schaltflächen prägen beide Themes. Schmale Viewports verwenden weiterhin das bestehende responsive Layout. CONFIG übernimmt die Oberflächen und bleibt scrollbar.

## Screenshots der Produktionsseiten

Playwright 1.66.1 hat die eingebetteten HTML-Quellen mit Edge Chromium 159.0.4402.78 gerendert. Die lokale Simulation lieferte den abgebildeten Rotorzustand und die Favoritendaten.

| Ansicht | Abmessungen | Screenshots |
| --- | --- | --- |
| Dashboard | 800 × 480 | [Dark](previews/order037/dashboard-dark.png) · [Light](previews/order037/dashboard-light.png) |
| CONFIG, vollständige Seite | 800 × 2156 | [Dark](previews/order037/config-dark.png) · [Light](previews/order037/config-light.png) |
| Dashboard, vollständige mobile Seite | 390 × 914 | [Dark](previews/order037/mobile-dark.png) |

## Offline-Prüfung

| Prüfung | Ergebnis |
| --- | --- |
| Playwright-Geometrievergleich | PASS. 14 Vergleiche mit dem Produktionsstand vor der Änderung. Darunter sind acht Desktop-Dashboard-Ansichten bei 800 × 480 mit beiden Themes, beiden Sprachen und geöffnetem oder geschlossenem Favoriteneditor, zwei CONFIG- sowie vier Mobilansichten. Verglichen wurden Positionen, Abmessungen und berechnete Typografie. Alle zehn Favoriten waren in der normalen Desktop-Ansicht sichtbar und bedienbar. |
| Desktop-Verankerung und CSS-Fallback | PASS. X=0, Y=0 und 800 × 480 bei 1024 × 600 und 1440 × 900 in beiden Themes. Zwei zusätzliche Vergleiche bestätigten die Geometrie beim Fallback ohne Hintergrundfilter. |
| Kontraststichprobe | PASS. Je Theme 171 Messpunkte für 19 Beschriftungen, Werte und Bedienelemente im englischen Desktop-Dashboard. Niedrigste Verhältnisse 6,00:1 (Dark) und 5,21:1 (Light). |
| Browser-Interaktionen | PASS. Manuelle Zielwahl, Kompass, Favoriten, explizite GO-, STOP- und PARK-Befehle, Speicherung von Sprache und Theme, ADMIN-Anmeldung sowie Wiederverbindung nach ausbleibender Rotor-Rückmeldung. |
| HTTP, CONFIG und UDP | PASS. Produktive HTTP-Handler im Host-Test mit 4.000 Antworten, unverändertem Zugriffsschutz und Favoriten-Persistenz. CONFIG-Logik und 100 simulierte UDP-Verbindungsabbrüche mit Wiederverbindung bestanden. |
| Änderungsgrenze | PASS. HTML, SVG-Geometrie und JavaScript außerhalb der Style-Blöcke sind byteidentisch. Die Prüfsummen aller 23 Quelldateien unter `components/ui` stimmen mit dem Ausgangsstand überein. |

Die Prüfung lief offline. Ein Firmware-Build, ein Hardwaretest und eine Installation waren nicht Teil dieser Fortsetzung.
