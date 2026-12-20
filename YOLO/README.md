# Plastikflaschen und Aludosen trainieren

MISS trainiert YOLO26n mit neu initialisierten Gewichten. Ultralytics stellt
die Architektur und den Trainingsablauf bereit. Die Datei `yolo26n.pt` wird
nicht benötigt. [Änderungen und Prüfungen vom 19.12.2026](TRAININGSUMBAU.md)

Der zusammengeführte Datensatz liegt bereits in `dataset/PET`. Für das
bestehende Projekt direkt mit [Training starten](#training-starten) beginnen.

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
Boxen, Klassen, Lizenzen und weitere Metadaten bleiben erhalten.

Der neue Export enthaelt 1741 Bilder und 4478 Markierungen fuer Plastikflaschen
(`plastic-bottle`) und Aludosen (` aluminum-can`). Der Zielordner heisst wie
bisher `PET`, enthaelt aber **beide Klassen**. Die urspruenglichen Teilmengen
werden nicht geloescht. Ein vorhandener Zielordner wird nicht ueberschrieben.
Das Skript benoetigt nur Python, keine zusaetzlichen Bibliotheken.

Andere Ordner lassen sich so angeben:

```powershell
python merge_dataset.py --source "pfad/zum/export" --output "pfad/zum/gesamt"
```

Die Zusammenfuehrung hebt die bisherige Trennung der Testdaten auf. Ein spaeterer
neuer Split ist deshalb eine neue Versuchsaufteilung.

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

Ein Bild mit dem trainierten Modell pruefen:

```powershell
yolo predict model=pet.pt source="pfad/zum/bild.jpg" save=True
```

Training und Auswertung verwenden die [Ultralytics-API](https://docs.ultralytics.com/tasks/detect/).

## Dataset und Vorbereitung

Das zusammengefuehrte Dataset enthaelt 1741 Bilder und 4478 Markierungen.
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

Die Dateinamen müssen einen Zeitstempel wie `muell_20260930_181048_632`
enthalten. Nach einer Pause von mehr als 12 Sekunden beginnt eine neue Serie.
Das Skript vergleicht mit Seed 42 insgesamt 5.000 Aufteilungen ganzer Serien.
Ziel sind etwa 80/10/10 % der Bilder und ähnliche Klassenanteile. Jede Klasse
muss in allen drei Teilmengen vorkommen. Für die aktuellen Daten ergeben sich
1.367 Trainingsbilder, 189 Validierungsbilder und 185 Testbilder.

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

Optimierer, Lernrate und Datenaugmentation verwenden die Standardwerte der
installierten Ultralytics-Version.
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
