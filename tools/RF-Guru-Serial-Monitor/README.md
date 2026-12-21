# RF-Guru-Serial-Monitor

Windows-Programm zur passiven Diagnose der USB-Serial-Kommunikation zwischen
Chrome/Web Serial und einem RF.Guru VFO-Knob. Das Programm öffnet den gewählten
COM-Port **nicht** und besitzt keinen Sende- oder Replay-Pfad. Chrome bleibt der
einzige Besitzer des exklusiven COM-Handles; die Beobachtung erfolgt darunter
über USBPcap und TShark.

## Funktionen

- Auswahl eines erkannten COM-Ports und einer USBPcap-Schnittstelle
- passive TX-/RX-Aufzeichnung mit Millisekunden-Zeitstempeln
- getrennte HEX- und ASCII-Darstellung
- Anzeige der über USB gesetzten Baudrate (`SET_LINE_CODING`)
- Erfassung von DTR/RTS-Änderungen (`SET_CONTROL_LINE_STATE`)
- Start, Stop und Löschen der Anzeige
- maskierter Export als TXT oder HEX
- automatische Maskierung von E-Mail-, MAC-, UUID- und IP-Adressen,
  Autorisierungsfeldern sowie langen Token
- zusätzliche frei eingebbare Maskierwerte; die Windows-Geräteinstanz des
  gewählten COM-Ports wird automatisch aufgenommen

Es werden keine vollständigen PCAP-Dateien gespeichert. Der Live-Bildschirm
zeigt Rohdaten zur lokalen Diagnose; **nur die Exporte werden maskiert**.

## Voraussetzungen für einen echten Mitschnitt

1. Windows 10 oder Windows 11 x64.
2. Microsoft .NET Core Desktop Runtime 3.1 x64. Sie ist auf dem derzeitigen
   Entwicklungsrechner bereits vorhanden; die gelieferte EXE ist
   frameworkabhängig.
3. Wireshark/TShark 4.4 oder neuer. Die Anwendung benötigt insbesondere die
   Felder `usbcom.data.in_payload` und `usbcom.data.out_payload`.
4. USBPcap samt Treiber und mindestens ein anschließender Windows-Neustart.
   Bei der Wireshark-Installation muss die optionale USBPcap-Komponente gewählt
   werden.
5. Das RF.Guru-Gerät muss als Windows-COM-Port erscheinen.
6. Je nach USBPcap-Konfiguration ist eine Windows-UAC-Bestätigung erforderlich.

Die Anwendung installiert keine Treiber und nimmt keine globalen Änderungen
vor. Fehlen TShark oder USBPcap, bleibt **Start** deaktiviert und die Statuszeile
nennt die fehlende Voraussetzung.

## Bedienung

1. `RF-Guru-Serial-Monitor.exe` starten.
2. **Aktualisieren** wählen.
3. Den RF.Guru-COM-Port auswählen. VID und PID werden aus den lesenden
   Windows-Gerätemetadaten übernommen und können kontrolliert werden.
4. Diejenige `USBPcapN`-Schnittstelle auswählen, an deren Root-Hub das Gerät
   angeschlossen ist. Bei mehreren Einträgen hilft ein Testlauf; ohne passende
   Schnittstelle bleiben keine RF.Guru-Daten sichtbar.
5. Persönliche Werte, die zusätzlich maskiert werden sollen, jeweils in eine
   eigene Zeile des Maskierfelds schreiben.
6. **Start** drücken und anschließend den offiziellen Provisionierer in Chrome
   benutzen. Der Monitor öffnet den COM-Port nicht und beeinflusst DTR/RTS nicht.
7. Mit **Stop** beenden. Über **TXT speichern** oder **HEX speichern** wird
   ausschließlich ein maskiertes Diagnoseprotokoll erzeugt.

Wenn mehrere USB-Geräte mit identischer VID/PID am selben Root-Hub vorhanden
sind, können deren Pakete technisch nicht allein anhand der COM-Auswahl
unterschieden werden. Für einen eindeutigen Mitschnitt nur einen passenden
RF.Guru-Knob an diesem Hub betreiben.

## Datenschutz und Grenzen der Maskierung

Die Exportmaskierung arbeitet konservativ und ersetzt erkannte Bytes durch
`XX` beziehungsweise `*`. Unbekannte proprietäre Binärformate können nicht
inhaltlich erraten werden. Deshalb vor dem Mitschnitt bekannte Seriennummern,
Kontokennungen und sonstige geheime Werte in das Maskierfeld eintragen und das
exportierte Protokoll vor einer Weitergabe zusätzlich prüfen. Roh-PCAP-Dateien
werden bewusst nicht erzeugt.

## Offline bauen und testen

Im Projektverzeichnis:

```powershell
dotnet build .\RF-Guru-Serial-Monitor.csproj -c Release
dotnet run --project .\tests\RF-Guru-Serial-Monitor.Tests.csproj -c Release
dotnet publish .\RF-Guru-Serial-Monitor.csproj -c Release -r win-x64 --self-contained false
```

Die veröffentlichte EXE liegt danach unter:

```text
bin\Release\netcoreapp3.1\win-x64\publish\RF-Guru-Serial-Monitor.exe
```

Der Build verwendet ausschließlich das vorhandene .NET SDK und keine
NuGet-Pakete. Die Selbsttests öffnen keinen COM-Port, starten kein TShark und
greifen nicht auf Zielhardware zu.

## Technischer Aufbau

TShark liest live von einer `USBPcapN`-Extcap-Schnittstelle und gibt nur
RF.Guru-Pakete der ausgewählten VID/PID als tabulatorgetrennte Felder aus. Die
Anwendung wertet CDC-Datenfelder sowie `SET_LINE_CODING` und
`SET_CONTROL_LINE_STATE` aus. Sie enthält keinen Code zum Schreiben auf einen
COM-Port, zum Erzeugen von USB-Paketen oder zum Wiederverwenden aufgezeichneter
Antworten.
