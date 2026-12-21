# MISS auf dem Raspberry Pi

Im ausgecheckten Projekt liegt das Programm unter `~/MISS/Final`. Die
folgenden Befehle verwenden diesen Pfad. Wer nur den Ordner `Final` auf
den Pi kopiert, kann die Skripte direkt in diesem Ordner ausführen.

Ziel ist der vorhandene Aufbau mit Raspberry Pi 4, Raspberry Pi OS **64 Bit**
(Bookworm oder Trixie), OV5647-Kamera, ST7796-Display, FT6336U-Touch und
zwei Servos. Die Anwendung läuft direkt auf dem SPI-Display, auch ohne Desktop.

## Update vom 21.12.2026 auf einem eingerichteten Pi

Das Paket `MISS-RaspberryPi.zip` enthält den Ordner `Final`. Die laufende
Anwendung beenden und die ZIP im Home-Verzeichnis des Pi ablegen.
Bei lokalen Änderungen an der Konfiguration diese vorher sichern.
Im folgenden Beispiel wird der bisherige Stand vor dem Entpacken gesichert.

```bash
cd ~/MISS &&
tar --exclude='Final/.venv' -czf "$HOME/MISS-vor-update-$(date +%Y%m%d-%H%M%S).tar.gz" Final &&
python3 -m zipfile -e ~/MISS-RaspberryPi.zip . &&
cd Final &&
bash start.sh --check &&
bash start.sh --dry-run
```

Die vorhandene `.venv` und die Protokolle bleiben erhalten. Bei einer
Neuinstallation den Abschnitt unten befolgen. Der CPU-Test zeigt 40 % für
die Erkennung, 85 % für die Freigabe und den Ausschnitt (101, 36, 527, 462).

**Zuerst ohne Servos prüfen.** Bei einer Serie mit einer schwarz-gelben Dose
gab es trotz der erhöhten Schwelle falsche PET-Freigaben. Diese Dose und
weitere unbekannte Verpackungen vor dem Normalbetrieb ausprobieren.
Bei zwei nahezu deckungsgleichen Boxen verschiedener Klassen bittet die
App darum, den Gegenstand zu drehen. Dabei bleibt die Sortierung gesperrt.

## Einmal einrichten

1. Mit `sudo raspi-config` unter **Interface Options** SPI und I2C einschalten.
   Falls verlangt, den Pi neu starten. Andere Kamera- und Displayprogramme beenden.
2. Im Terminal als normaler Benutzer ausführen. Für die Installation ist
   eine Internetverbindung erforderlich.

   ```bash
   cd ~/MISS/Final && bash install.sh && bash start.sh --check
   ```

   Das Installationsskript holt die Systempakete über apt, legt die Umgebung
   `.venv` an und lädt das lokale Modell für einen CPU-Test. `--check` prüft
   zusätzlich die Zugriffsrechte auf die Geräteschnittstellen und liest ein
   echtes Kamerabild. Display, Touch und Servos werden dabei nicht angesteuert.

3. Für den ersten Funktionstest ohne Servobewegung starten.

   ```bash
   bash start.sh --dry-run
   ```

   Auf dem Display erscheint **TEST · Servos aus**. Kamera, Erkennung, Anzeige,
   Touch und Zeitablauf sind aktiv. Die Anwendung öffnet weder GPIO 16 noch
   GPIO 20. Die Plattenumrandung wird eingeblendet. Je eine Dose und Flasche
   mittig auflegen. Der Test durchläuft auch die Bewertungsanzeige. Das Objekt
   von Hand entfernen und die Platte kurz frei lassen. Danach zwei Objekte und
   ein Objekt am Rand ausprobieren. Bei zwei erkannten Objekten auf der Platte
   oder einer Box über dem Rand darf kein Sortierzyklus beginnen.
   Mit **Strg+C** beenden.

## Fehlalarme untersuchen

Zuerst den laufenden Kamerabetrieb mit **Strg+C** beenden. Im Ordner
`~/MISS/Final` den geführten Test mit `.venv/bin/python diagnose.py` starten.
Er verwendet die echte Kamera, das lokale Modell und die Entscheidungslogik
der App. Er öffnet keine Servo-Pins. Die einzelnen Schritte prüfen die leere
Platte, die weiße Dose in zwei Lagen und eine Plastikflasche zum Vergleich.
Das Bild jeweils ruhig halten. Mit Enter starten oder mit `s` überspringen.

Die Konsole zeigt Klasse, Konfidenz und Lage jeder Box sowie die erste
Sortierfreigabe der jeweiligen Serie. Eine Box am Rand kann die Leerfreigabe
blockieren. Eine Box ganz außerhalb zählt für die Sortierlogik nicht.
Jede Serie beginnt mit neuem Zustand und endet bei der ersten Freigabe oder
nach acht Bildern. Die Aufnahme ist eine Stichprobe. Ein sporadischer Fehler
kann dabei ausbleiben.

Die ZIP-Datei in `data/` enthält die unveränderten Kamerabilder als PNG und
`diagnose.json` mit Zeitabständen, Boxen, Messwerten, Einstellungen und
Modellprüfsumme. Sie bleibt lokal. Vor dem Teilen den Bildinhalt prüfen.
Die Diagnose verändert weder das Modell noch die Schwellenwerte.

## Normalbetrieb

Vor dem Start die Zuordnung der Fächer, Servowege und die freie Bewegung der
Mechanik am eigenen Aufbau prüfen. Bei erfolgreichem Modell- und Kamerastart
fahren die Servos in die Mittelstellung. Danach sortiert die Anlage automatisch.

```bash
cd ~/MISS/Final && bash start.sh
```

Zum Beenden **Strg+C** drücken. Die Anwendung fordert die Mittelstellung an
und gibt die Geräte frei. Die tatsächliche Position wird nicht gemessen.
Das Programm startet manuell. Es wird kein Autostart eingerichtet.

## Anschlüsse und Einstellungen

Alle GPIO-Nummern beziehen sich auf BCM. Die Zuordnung stammt aus dem Projekt.

| Bauteil | Anschluss |
|---|---|
| ST7796, 480 × 320 | SPI0 CE0, Reset GPIO 27, DC GPIO 25, Hintergrundlicht GPIO 18 |
| FT6336U | I²C-1, Adresse `0x38`, Reset GPIO 17, Interrupt GPIO 4 |
| Horizontalservo | GPIO 16 |
| Vertikalservo | GPIO 20 |
| Kamera | CSI, `rpicam-vid`, Modus `1296:972:10`, Ausgabe 640 × 480 |

Die Datei [miss_app/config.json](miss_app/config.json) enthält die Einstellungen.
Änderungen werden beim nächsten Start geladen.

- `routes` ordnet Plastikflaschen `rf` und Aludosen `lf` zu. Bei `rf` fahren
  beide Achsen zum Minimum, bei `lf` die horizontale zum Maximum und die
  vertikale zum Minimum. Die tatsächliche Richtung hängt vom Einbau ab.
- `plate` legt links, oben, rechts und unten als Anteil des Kamerabildes fest.
  `show_plate` blendet die Umrandung auch im Normalbetrieb ein.
- Ab 40 % Konfidenz zählt eine Erkennung auf der Platte. Genau eine Box muss
  vollständig darin liegen und mindestens 85 % erreichen. Die Klasse und die
  Position müssen über mindestens drei neue Bilder und eine Sekunde stabil
  bleiben. Danach muss die Platte mindestens 0,5 Sekunden leer erkannt werden.
- Die Rückmeldung per Touch ist zehn Sekunden möglich. Der Normalbetrieb
  schreibt `data/feedback.jsonl`, der Testmodus getrennt `data/test.jsonl`.
  Die Rückmeldung bewertet die erkannte Klasse. Die Anlage besitzt keine
  Rückmeldung darüber, in welches Fach das Objekt tatsächlich gefallen ist.

## Modell und Stand der Prüfung

`model/pet.pt` ist eine eigenständige Kopie von `last.pt` aus dem YOLO26n-Lauf
`pet_8xmhw_y1`, Epoche 200, trainiert ohne vortrainierte Fremdgewichte.
Ein späteres Training im Hauptprojekt ändert diese Kopie nicht.
Der Betrieb benötigt weder einen Trainingsdatensatz noch einen Modelldownload.

Die Kamera liefert weiter 640 × 480 Pixel. Vor jeder Vorhersage schneidet
`miss_app/vision.py` den Bereich von (101, 36) bis (527, 462) aus, rechts
und unten exklusiv. Das entspricht dem Trainingsausschnitt (204, 72) bis
(1068, 936) bei 1296 × 972 Pixeln. Andere Seitenverhältnisse als 4:3 werden
abgewiesen. Die App rechnet die Boxen für Anzeige und Freigabe auf das volle
Kamerabild zurück. Das kleinere Sortierfenster `plate` bleibt unverändert.

Der [Modellvergleich](MODELLTEST.md) enthält die Ergebnisse des CPU-Tests
und des simulierten Dry-Runs. Die sechs lokalen Tests laufen im Ordner
`Final` mit `.venv/bin/python -m unittest discover -s tests`.
Kamera, Display, Touch und Servos müssen am realen Aufbau geprüft werden.

## Fehler eingrenzen

- **Modell** – `bash start.sh --check-model` prüft allein die CPU-Inferenz.
- **Kamera** – `rpicam-vid --list-cameras` zeigt verfügbare Sensoren und Modi.
  Ein anderer Sensor kann einen anderen Modus in `miss_app/hardware.py` erfordern.
- **SPI, I²C oder GPIO** – `ls -l /dev/spidev0.0 /dev/i2c-1 /dev/gpiochip0`
  und `groups` zeigen Zugriffsrechte und Gruppen. Nach Änderungen an Gruppen
  neu anmelden.
- **Keine Bewegung** – Testmodus, Plattengrenzen, mehrere Erkennungen und
  die Freigabe nach der letzten Sortierung prüfen. Ältere Kamerabilder
  werden verworfen. Die Geschwindigkeit am Pi hängt von der CPU-Auslastung ab.

Weitere Hinweise gibt es in der Raspberry-Pi-Dokumentation zu
[Kamerasoftware](https://www.raspberrypi.com/documentation/accessories/camera-software.html)
und [Schnittstellen](https://www.raspberrypi.com/documentation/computers/configuration.html).
