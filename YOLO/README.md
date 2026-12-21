# Plastikflaschen und Aludosen trainieren

MISS trainiert YOLO26n mit neu initialisierten Gewichten. Ultralytics stellt
die Architektur und den Trainingsablauf bereit. Die Datei `yolo26n.pt` wird
nicht benötigt. [Änderungen und Prüfungen vom 19.12.2026](TRAININGSUMBAU.md)

Der zusammengeführte Datensatz liegt bereits in `dataset/PET`. Für das
bestehende Projekt direkt mit [Training starten](#training-starten) beginnen.
Der [Prüfbericht vom 21.12.2026](DATENSATZ_20261221.md) beschreibt den
neuen Export, die Serienaufteilung und die Ergebnisse der bisherigen Modelle.

## Neuen Datensatz wieder zusammenfuehren

Wenn der COCO-Export bereits in `dataset/train`, `dataset/valid` (oder `val`)
und `dataset/test` aufgeteilt ist, im Ordner `YOLO` ausfuehren:

```powershell
python merge_dataset.py
```

Das Programm kopiert alle Bilder nach `dataset/PET` und erstellt dort eine
gemeinsame `_annotations.coco.json`. Bild- und Markierungs-IDs werden eindeutig
neu vergeben; die Zuordnung der Markierungen zu ihren Bildern bleibt erhalten.
Dateinamen bekommen den bisherigen Split als Praefix, etwa `train_bild.jpg`.
Die zusammengeführte Datei verwendet für `aluminium-can` den von der
Raspberry-Pi-App erwarteten Namen `aluminum-can`. Boxen und Klassen-IDs bleiben
erhalten. Der Zielordner `PET` enthält **beide Klassen**. Die ursprünglichen
Teilmengen bleiben unverändert. Ein vorhandener Zielordner wird nicht überschrieben.
Das Skript benoetigt nur Python, keine zusaetzlichen Bibliotheken.

Andere Ordner lassen sich so angeben:

```powershell
python merge_dataset.py --source "pfad/zum/export" --output "pfad/zum/gesamt"
```

Das Zusammenführen erzeugt keine `split.json`. Für eine Wiederholung mit
demselben Export die zugehörige Datei aufbewahren und wieder in `PET` ablegen.

## Training starten

Im Terminal im Ordner `YOLO` ausfuehren:

```powershell
python -m pip install -r requirements.txt
python train.py
```

Das Skript liest `dataset/PET/_annotations.coco.json`, wandelt die Boxen ins
YOLO-Format um und teilt ganze Aufnahmeserien auf. Jeder Aufruf erstellt
einen eigenen Ordner unter `YOLO/runs/`. Die Originaldaten bleiben erhalten.
Das Training startet bei jedem Aufruf neu und dauert maximal 200 Epochen.
Erst nach der abschließenden Testauswertung ersetzt das beste Modell
`YOLO/pet.pt`. Das bisherige Modell bleibt unter `YOLO/backups/` erhalten.

Optional:

```powershell
python train.py --device 0
python train.py --epochs 1 --no-export
python train.py --split-only
```

`--device 0` wählt die erste CUDA-GPU. Der zweite Befehl prüft den Ablauf
mit einer Epoche und lässt das Modell der App unverändert. `--split-only`
bereitet ausschließlich die Daten vor und benötigt keine Trainingsbibliotheken.

### Plattenversuch vom 21.12.2026

Im Ordner `YOLO` startet dieser Befehl einen eigenen Lauf auf der ersten GPU.

```powershell
python train.py --device 0 --plate-crop --no-export
```

Jeder Lauf mischt die Bilder innerhalb von Training, Validierung und Test
separat mit Seed 42 und dem Namen der Teilmenge. Die Serienzuordnung in
`split.json` bleibt erhalten. Der nummerierte Dateipräfix bildet die
gemischte Reihenfolge beim Einlesen ab. `preprocessing.json` im Laufordner
speichert die Zuordnung zu den Quelldateien. Ultralytics mischt die
Trainingsbatches je Epoche erneut.

`--plate-crop` schneidet in allen drei Teilmengen die Platte mit etwas
Rand aus. Für 1.296 × 972 Pixel gilt der Bereich von (204, 72) bis
(1068, 936), rechts und unten exklusiv. Der Ausschnitt ist 864 × 864
Pixel groß. Für diese Option wird Pillow benötigt. Das Skript verschiebt
die Boxen, begrenzt sie auf den Ausschnitt und entfernt Boxen mit weniger
als 50 % sichtbarer Fläche. Auch Bilder ohne verbleibende Box werden
verwendet. Die Originaldaten bleiben unverändert.

Der Lauf [pet_8xmhw_y1](runs/pet_8xmhw_y1/) schreibt sein bestes Modell
nach `train/weights/best.pt`. `--no-export` schützt das bisherige
`YOLO/pet.pt`. Das Modell in `Final` bleibt ebenfalls unverändert.
Für einen späteren Live-Test muss vor der Vorhersage derselbe Ausschnitt
mit `plate_bounds` angewendet werden. Bei 640 × 480 Pixeln entspricht das
`frame[36:462, 101:527]`. Anschließend müssen die Boxen für die Prüfung
der Sortierposition um 101 Pixel nach rechts und 36 nach unten in das
volle Kamerabild zurückverschoben werden.

### Unterbrochenes Training fortsetzen

Für den unterbrochenen Plattenversuch im Ordner `YOLO` wurde dieser Aufruf verwendet.

```powershell
python train.py --resume-run runs/pet_8xmhw_y1 --device 0 --no-export
```

Nur bei gestopptem Training aufrufen. Das Skript lädt das eigene
`train/weights/last.pt` einschließlich Optimierungszustand. Die letzte
vollständig gespeicherte Epoche muss zu `train/results.csv` passen.
Die unterbrochene Epoche beginnt von vorn. Daten, Zuschnitt, Aufteilung und
Epochenziel stammen aus dem bestehenden Lauf. Nach Abschluss werden das
beste Modell getestet und der Bericht im selben Ordner geschrieben.
Bei einer Fortsetzung bleibt `YOLO/pet.pt` immer unverändert.

Ein Bild mit dem trainierten Modell pruefen:

```powershell
yolo predict model=pet.pt source="pfad/zum/bild.jpg" save=True
```

Training und Auswertung verwenden die [Ultralytics-API](https://docs.ultralytics.com/tasks/detect/).

## Dataset und Vorbereitung

Der Datensatz in `dataset/PET` enthält 1.966 Bilder und 1.759 Markierungen.
Für das Training gilt [split.json](dataset/PET/split.json). Die Präfixe der
Dateinamen zeigen nur die Zuordnung im ursprünglichen Roboflow-Export.
Die Tabelle zählt Bilder pro Klasse. Ein Trainingsbild enthält zwei PET-Boxen.

| Teilmenge | Bilder | Aludosen | Plastikflaschen | Bilder ohne Markierung |
|---|---:|---:|---:|---:|
| Training | 1.564 | 837 | 556 | 171 |
| Validierung | 210 | 125 | 65 | 20 |
| Test | 192 | 87 | 88 | 17 |
| Gesamt | 1.966 | 1.049 | 709 | 208 |

Die Markierungen stehen im COCO-Format in `_annotations.coco.json`.
Das Training uebernimmt automatisch alle Klassen mit Markierungen und vergibt
fortlaufende YOLO-Klassen-IDs. Leerzeichen am Rand der Klassennamen werden entfernt:

| COCO-ID | YOLO-ID | Klasse |
| --- | --- | --- |
| 1 | 0 | `aluminum-can` (Aludose) |
| 2 | 1 | `plastic-bottle` (Plastikflasche) |

Die unbenutzte Oberkategorie `smartbin` wird nicht als Erkennungsklasse trainiert.

Eine COCO-Box beschreibt `x, y, Breite, Hoehe` in Pixeln, wobei `x, y` die
linke obere Ecke angeben. Eine YOLO-Labelzeile enthaelt dagegen:

```text
Klasse Mittelpunkt_X Mittelpunkt_Y Breite Hoehe
```

Alle vier Koordinaten werden durch die jeweilige Bildbreite bzw. Bildhoehe
geteilt. Sie liegen damit zwischen 0 und 1. Fuer jedes markierte Objekt entsteht
eine Zeile; Bilder ohne Markierung erhalten eine leere Labeldatei.

Bei Änderungen am Datensatz müssen Bilder, COCO-Datei und `split.json`
zusammenpassen. Das Skript prüft, dass jedes COCO-Bild in genau einer
Teilmenge vorkommt. Mit `python train.py --split-only` lässt sich diese
Zuordnung vor dem Training prüfen.

Für neue Datensätze ohne `split.json` müssen die Dateinamen einen Zeitstempel
wie `muell_20260930_181048_632` enthalten. Nach einer Pause von mehr als
12 Sekunden beginnt eine neue Serie.
Das Skript vergleicht mit Seed 42 insgesamt 5.000 Aufteilungen ganzer Serien.
Ziel sind etwa 80/10/10 % der Bilder und ähnliche Klassenanteile. Jede Klasse
muss in allen drei Teilmengen vorkommen.

| Teilmenge | Verwendung |
| --- | --- |
| Training | Anpassung der Modellgewichte |
| Validierung | Kontrolle nach den Epochen und Auswahl des besten Modells |
| Test | Abschliessende Auswertung des besten Modells auf zurueckgehaltenen Bildern |

Bei unveraenderten Quelldaten bleibt die Aufteilung bei jedem Aufruf gleich.
Das Training selbst kann je nach Hardware und Bibliotheksversion leicht
unterschiedliche Ergebnisse liefern.

## Trainingseinstellungen

| Einstellung | Wert | Bedeutung |
| --- | --- | --- |
| Architektur | `yolo26n.yaml` | Ultralytics erzeugt das Netz neu |
| pretrained / resume | `False` / `False` | Keine vortrainierten Gewichte, kein Fortsetzen |
| AMP | `False` | Vermeidet den CUDA-Selbsttest mit fremden Gewichten |
| Epochen | 200 | Obergrenze, mit `--epochs` änderbar |
| patience | 30 | Vorzeitiges Ende nach 30 Epochen ohne Verbesserung |
| Bildgroesse | 640 | Zielgroesse fuer die Bildaufbereitung; Originaldateien bleiben unveraendert |
| Batch | 8 | Bilder pro Trainingsschritt |
| Workers | 0 | Laden der Daten im Hauptprozess, einfach unter Windows |
| Seed | 42 | Zufallsstartwert fuer Split und Training |
| Geraet | automatisch | Ultralytics waehlt das verfuegbare Geraet |

Für die fest montierte Kamera ist Mosaic deaktiviert. Das Training kombiniert
dadurch keine Bilder verschiedener Plattenansichten zu einer Collage. Es dreht
Bilder um bis zu 15°, verschiebt sie um bis zu 5 % und variiert die Größe
um bis zu 20 %. Die HSV-Parameter sind `hsv_h=0.015` für den Farbton,
`hsv_s=0.50` für die Sättigung und `hsv_v=0.65` für die Helligkeit.
Diese Änderungen gelten nur für das Training. Validierungs- und Testbilder
bleiben unverändert. Optimierer und Lernrate wählt Ultralytics wie bisher
automatisch.
Die konkret aufgeloesten Werte werden in `train/args.yaml` gespeichert.
Die tatsaechlich abgeschlossenen Epochen stehen in `train/results.csv`.
Auf der CPU kann das Training deutlich laenger dauern als auf einer GPU.

Die Validierung bestimmt, welche Gewichte in `train/weights/best.pt` landen.
`last.pt` enthält den zuletzt gespeicherten Trainingsstand. Die Testmenge
dient erst am Ende der Bewertung von `best.pt`. Ein erfolgreicher Export
bestätigt den technischen Ablauf. Die Erkennungsqualität vor dem Einsatz
an der Hardware anhand der Metriken und neuer Kamerabilder prüfen.

## Automatische Dokumentation

Jeder Lauf erhaelt unter `YOLO/runs/pet_.../` einen eigenen Ordner:

```text
pet_.../
  split.json           Originaldateinamen je Teilmenge und Aufnahmeserie
  bericht.md           Zusammenfassung mit Einstellungen, Laufzeit und Metriken
  dataset/
    data.yaml          Dataset-Pfad, Teilmengen und Klassennamen
    images/            Bilder in train/, val/ und test/
    labels/            Passende YOLO-Labels in train/, val/ und test/
  train/
    args.yaml          Vollstaendige Trainingseinstellungen
    results.csv        Verluste und Metriken pro Epoche
    results.png        Diagramme zum Trainingsverlauf
    weights/
      best.pt          Bestes Modell nach Validierung
      last.pt          Zuletzt gespeicherter Trainingsstand
  test/                Diagramme und Beispielbilder der Testauswertung
```

Ultralytics erzeugt zusaetzlich unter anderem Konfusionsmatrizen, Kurven zur
Erkennungsqualitaet und Bilder mit eingezeichneten Vorhersagen. Die genauen
Dateinamen haengen von der installierten Version ab. `bericht.md` wird nach
erfolgreichem Abschluss der Testauswertung geschrieben. Bei `--split-only`
entstehen nur der Dataset-Ordner und `split.json`. Neue Läufe und Sicherungen
sind lokal von Git ausgenommen. Bereits versionierte Dateien bleiben erhalten.

## Ergebnisse verstehen

| Metrik | Bedeutung |
| --- | --- |
| Precision | Welcher Anteil der erkannten Objekte tatsaechlich korrekt ist; hoch bedeutet wenige Fehlalarme |
| Recall | Welcher Anteil der markierten Objekte gefunden wird; hoch bedeutet wenige uebersehene Objekte |
| mAP50 | Erkennungsqualitaet bei mindestens 50 % Ueberlappung (IoU) zwischen vorhergesagter und echter Box |
| mAP50-95 | Mittlere Erkennungsqualitaet ueber IoU-Schwellen von 0,50 bis 0,95; bewertet die Genauigkeit der Boxen strenger |
| Trainings-/Validierungsverlust | Fehlerfunktion beim Lernen bzw. Pruefen; kleinere Werte sind meist besser |

Precision, Recall und mAP liegen zwischen 0 und 1; groessere Werte sind besser.
Sinkender Trainingsverlust bei schlechter werdender Validierung kann auf
Ueberanpassung hinweisen. Zusaetzlich immer einige Vorhersagebilder anschauen:
Werden Flaschen oder Dosen uebersehen, verwechselt, doppelt markiert oder andere Gegenstaende erkannt?

## Grenzen der Auswertung

Zeitabstände sind eine Näherung für Aufnahmeserien. Dieselbe Verpackung kann
in mehreren Serien vorkommen. Für eine belastbare Beurteilung zusätzlich mit
neuen Aufnahmeserien, Lichtverhältnissen und Verpackungen testen.

Das Modell lernt die Klassen Plastikflasche und Aludose. Fuer den Einsatz im
Smartbin sind auch Testbilder mit anderem Muell und ohne diese Objekte sinnvoll,
um Fehlalarme zu messen.
Die Testmenge sollte fuer die abschliessende Beurteilung dienen; Einstellungen
anhand der Validierung auswaehlen.

Fuer einen nachvollziehbaren Versuch den gesamten Laufordner zusammen mit der
verwendeten Version von `train.py` und den Originaldaten aufbewahren.
