# Datensatzprüfung vom 21.12.2026

**Der neue Datensatz ist für einen Trainingsversuch geeignet.** Auf der
Dezemberplatte gibt es jetzt beide Objektklassen und leere Aufnahmen. Das
ist gerade für die bisherige Verwechslung von Dosen mit PET wichtig. Ob
ein neues Modell den Fehler behebt, muss ein Training mit anschließendem
Praxistest zeigen.

## Import

- Quelle ist `Smartbin-Uploaded on 12-20-26 at 11-51 pm - Auto Label.coco.zip`.
  Die ZIP bleibt lokal erhalten. Git ignoriert COCO-ZIPs direkt unter `YOLO`.
- Der vorige Ordner `dataset` liegt vollständig unter
  `backups/dataset_vor_20261221`. Die Sicherung ist lokal und von Git ausgenommen.
- `dataset/train`, `dataset/valid` und `dataset/test` enthalten den Originalexport.
  `merge_dataset.py` führt ihn in `dataset/PET` zusammen. Für die App wird
  dort `aluminium-can` zu `aluminum-can`. Die Klassen-IDs bleiben erhalten.
  Die ungenutzte Oberkategorie entfällt beim Umwandeln in YOLO-Labels.
- Alle 1.966 Bilder sind lesbar, haben 1.296 × 972 Pixel und stimmen
  dem ursprünglichen Dateinamen nach mit den Kameraaufnahmen überein.
  Es gibt keine pixelidentischen Duplikate. Die Bilddateien in `PET` wurden
  byteweise mit der ZIP verglichen. Alle 1.759 Boxen liegen im Bild.
- `python train.py --split-only` lief erfolgreich. Für alle 1.966 Bilder
  stimmen die erzeugten YOLO-Labels mit den COCO-Klassen und Koordinaten
  überein, einschließlich der 208 leeren Labeldateien. Alle sechs Tests
  in `test_train.py` bestanden.

## Bildinhalt

| Zeitraum | Aludose | PET-Flasche | Ohne Markierung | Bilder |
|---|---:|---:|---:|---:|
| September | 848 | 386 | 112 | 1.346 |
| 20. Dezember | 201 | 323 | 96 | 620 |
| Gesamt | 1.049 | 709 | 208 | 1.966 |

Es gibt 340 mehr Dosenbilder als PET-Bilder. Im Dezember überwiegen dagegen
die PET-Bilder um 122. Diese Unterschiede allein erklären die Fehlklassifikation
der bisherigen Modelle nicht. Für den nächsten Versuch würde ich alle Bilder
behalten. 1.757 Bilder haben genau eine Box. Nur ein Bild hat zwei PET-Boxen.
Die 208 unmarkierten Bilder (10,6 %) zeigten in der Miniaturübersicht eine
leere Platte. Das war keine vollständige manuelle Nachkontrolle aller Boxen.

**Sechs Bilder zur Nachkontrolle.** Sieben Boxen liegen ganz außerhalb des
Prüfbereichs der App (18–82 % der Breite und 16–88 % der Höhe). Die Aufnahmen
lassen sich über diese Zeitstempel im Dateinamen finden.

| Zeitstempel | Markierung außerhalb |
|---|---|
| `20260901_130628` | 1 PET |
| `20260901_130828` | 2 PET |
| `20260906_150241` | 1 PET |
| `20260930_151210` | 1 PET |
| `20260930_155331` | 1 Dose |
| `20260930_174028` | 1 Dose |

Weitere 100 Boxen überschneiden die Grenze. Der Prüfbereich bestimmt, wann
die App sortiert. Ein Zuschnitt auf dieses Rechteck würde Objekte abschneiden.
Deshalb blieben Bildausschnitt und Markierungen unverändert.

## Aufteilung für das Training

Im Roboflow-Export liegen 391 von 393 Validierungsbildern und 195 von 197
Testbildern höchstens zwölf Sekunden von einem Trainingsbild entfernt.
Solche Nachbarbilder können die Ergebnisse zu günstig erscheinen lassen.
Die verbindliche [split.json](dataset/PET/split.json) hält deshalb zeitlich
zusammenhängende Aufnahmen möglichst zusammen.

| Teilmenge | Dosenbilder | PET-Bilder | Ohne Markierung | Gesamt | Davon Dezember |
|---|---:|---:|---:|---:|---:|
| Training | 837 | 556 | 171 | 1.564 | 432 |
| Validierung | 125 | 65 | 20 | 210 | 63 |
| Test | 87 | 88 | 17 | 192 | 125 |

Pausen über zwölf Sekunden ergeben zunächst 15 Serien. Die längste umfasst
597 Dezemberbilder. Sie wurde an fünf Stellen bei leerer Platte weiter
unterteilt, damit beide Klassen auch im Dezember in jeder Teilmenge vorkommen.
Zwischen **markierten** Bildern verschiedener Teilmengen liegen mindestens
14,884 Sekunden. Leere Bilder können zeitlich näher beieinanderliegen.
Die Dezemberbilder stammen vom selben Abend. Beleuchtung, Hintergrund und
einzelne Verpackungen können sich zwischen den Teilmengen wiederholen.
Ein separater Test an einem anderen Tag mit weiteren Dosen und Flaschen
bleibt wichtig. Kennzahlen früherer Trainingsläufe sind wegen des geänderten
Tests nur eingeschränkt vergleichbar.

## Vergleich der bisherigen Modelle auf den 620 Dezemberbildern

Die folgende Auswertung dient der Fehlersuche vor dem neuen Training.
Sie umfasst auch Bilder, die künftig im Training liegen. Für jedes markierte
Bild zählt die erste Vorhersage mit mindestens 60 % Konfidenz und mindestens
50 % Flächenüberlappung (IoU) mit der Markierung. Bei leeren Bildern zählt
jede Erkennung ab 60 % irgendwo im Bild. Die Eingabe war 640 × 480 Pixel
mit `imgsz=640`. Es wurden Einzelbilder ohne zeitliche Freigabe und ohne
Motorsteuerung ausgewertet.

| Gewichte | Dose korrekt | Dose als PET | Dose ohne passenden Treffer | PET korrekt | Leerbild mit Fehlalarm |
|---|---:|---:|---:|---:|---:|
| `Final/model/pet.pt` | 0/201 | 197/201 | 4/201 | 320/323 | 65/96 |
| `YOLO/pet.pt` | 0/201 | 46/201 | 155/201 | 208/323 | 95/96 |

Mit der zusätzlichen Bedingung, dass genau eine Erkennung ab 25 % den
Prüfbereich berührt, vollständig darin liegt und mindestens 60 % erreicht,
blieben bei `Final` 62 von 96 leeren Bildern als PET-Kandidaten übrig,
bei `YOLO` 92 von 96. Daraus lässt sich keine Zahl tatsächlicher
Sortiervorgänge ableiten. Die App prüft mehrere aufeinanderfolgende Bilder.

**Empfehlung** Beide bisherigen Modelle verfehlen sämtliche Dosen in diesem
Versuch. Die vielen korrekten PET-Treffer des Final-Modells reichen daher
als Qualitätsnachweis nicht aus. Beim nächsten Training mit zufällig
initialisierten Gewichten sollten die Verwechslungen Dose → PET und die
Fehlalarme auf der leeren Platte getrennt von der Gesamt-mAP bewertet werden.
Die Modelle wurden beim Import nicht ersetzt und kein Training gestartet.
