# MISS – YOLO26n ohne vortrainierte Gewichte

Am 19. Dezember 2026 wurde das Training für Aludosen und Plastikflaschen umgestellt.
Der erste Lauf mit dieser Änderung heißt `pet_wlyu7_6a`. Die folgenden Pfade
gelten ab dem Ordner `YOLO`.

## Woher kommen die Gewichte?

Ultralytics ist das Framework. `yolo26n.yaml` beschreibt die YOLO26n-Architektur.
Ultralytics initialisiert das Netz neu. Die trainierbaren Parameter lernen
aus den MISS-Aufnahmen. Die Architektur bleibt die von Ultralytics.

Zuvor startete `train.py` mit `YOLO("yolo26n.pt")`. Die beiden vorhandenen
Dateien `yolo26n.pt` und `weights/yolo26n.pt` bleiben als Altbestand erhalten.
Der neue Trainingsablauf lädt keine davon. Auch das bisherige App-Modell
`pet.pt` liefert keine Startgewichte.

| Änderung in `train.py` | Wirkung |
|---|---|
| `YOLO("yolo26n.yaml")` und `pretrained=False` | Neues Netz ohne fremde Modellgewichte |
| `resume=False` | Jeder Start beginnt von vorn |
| `amp=False` | Verhindert auch den separaten CUDA-Prüflauf, für den diese Ultralytics-Version `yolo26n.pt` laden würde. Das kann das Training verlangsamen. |
| 200 statt 30 Epochen | Mehr Zeit zum Lernen ab der Initialisierung |
| `patience=30` | Vorzeitiges Ende nach 30 Epochen ohne Verbesserung der Validierungsbewertung |
| `--device 0` | Erste CUDA-GPU gezielt auswählen |
| `--no-export` | Einen Versuch durchführen, ohne das App-Modell zu ersetzen |

Die Bildgröße von 640 Pixeln, Batchgröße 8, `workers=0` und Seed 42 bleiben
erhalten. Der gestartete Lauf verwendet Ultralytics 8.4.146, Python 3.9.21,
PyTorch 2.5.1+cu121 und die NVIDIA GeForce RTX 4070 in der Conda-Umgebung
`tf`. Ultralytics hat AdamW als Optimierer gewählt.

## Neue Aufteilung der Aufnahmen

Bei der bisherigen Einzelbildmischung gab es für 113 von 175 Testbildern
ein Trainingsbild mit weniger als fünf Sekunden Abstand. Ähnliche Bilder
konnten dadurch die Bewertung begünstigen.

Die Kamera nahm meist alle fünf Sekunden ein Bild auf. Wir verwenden eine
Pause von mehr als zwölf Sekunden als Grenze zwischen zwei Serien. So bleibt
auch bei einem ausgelassenen Bild die Serie zusammen. Grundlage ist der
Zeitstempel im Dateinamen. Fehlt er, bricht das Skript mit dem Dateinamen ab.

Das Skript vergleicht 5.000 mögliche Aufteilungen mit festem Seed. Es gewichtet
die Abweichung von der gewünschten Bildzahl am stärksten. Zusätzlich zählt es
Bilder pro Klasse sowie Bilder ohne oder mit mehreren Markierungen. Eine Klasse
zählt pro Bild nur einmal, auch wenn zehn Flaschen auf dem Bild liegen. Beide
Klassen müssen in jeder Teilmenge vorkommen. Die Zahl der markierten Objekte
bleibt ungleich verteilt. Es gibt keine künstliche Vervielfachung der Dosenbilder.

| Teilmenge | Serien | Bilder | Ohne Markierung | Dosenboxen | Flaschenboxen |
|---|---:|---:|---:|---:|---:|
| Training | 11 | 1.367 | 74 | 672 | 3.045 |
| Validierung | 4 | 189 | 14 | 106 | 408 |
| Test | 3 | 185 | 20 | 88 | 159 |
| Gesamt | 18 | 1.741 | 108 | 866 | 3.612 |

Die Liste der Originaldateien je Serie steht in `runs/pet_wlyu7_6a/split.json`.
Die Prüfung ergab mindestens 14,858 Sekunden Abstand zwischen verschiedenen
Teilmengen. Dieselbe Verpackung kann in mehreren Serien vorkommen. Für einen
fairen Vergleich mit dem Vorgänger braucht man einen gemeinsamen, für beide
Modelle unbekannten Testsatz. Die bisherigen Kennzahlen sind wegen der
geänderten Aufteilung nur eingeschränkt vergleichbar.

## Fortschritt und Ergebnisse

Der Lauf wurde am 19.12.2026 um 15:14 Uhr mit `python -u train.py --device 0`
gestartet. Die Live-Anzeige liest jede Sekunde das Protokoll und die
Validierungswerte. Sie zeigt den Fortschritt **innerhalb der aktuellen Epoche**.
Die Restzeit bezieht sich auf alle 200 Epochen. Ein vorzeitiges Ende ist möglich.

Das Fenster kann unabhängig vom Training geschlossen und in PowerShell aus dem
Projektordner MISS wieder geöffnet werden.

```powershell
python YOLO/live_status.py
```

Die Anzeige wählt das zuletzt aktualisierte `runs/scratch_*.log`. Für spätere
Läufe mit Live-Anzeige lässt sich das Protokoll im Ordner `YOLO` so erzeugen.
Dieser Befehl startet ein **neues** Training. Erst nach Ende des laufenden
Trainings verwenden.

```powershell
$log = Join-Path (Resolve-Path .\runs) ("scratch_" + (Get-Date -Format yyyyMMdd_HHmmss))
$env:PYTHONUTF8 = "1"
Start-Process -FilePath "$env:USERPROFILE\.conda\envs\tf\python.exe" -WindowStyle Hidden -ArgumentList "-u", "train.py", "--device", "0" -RedirectStandardOutput "$log.log" -RedirectStandardError "$log.err"
```

| Datei | Inhalt |
|---|---|
| `runs/scratch_20261219_151428.log` und `.err` | Fortschritt und Fehlermeldungen |
| `runs/pet_wlyu7_6a/train/args.yaml` | Tatsächlich verwendete Einstellungen |
| `runs/pet_wlyu7_6a/train/results.csv` | Verluste und Validierungswerte je abgeschlossener Epoche |
| `runs/pet_wlyu7_6a/train/weights/best.pt` | Beste Gewichte laut Validierung |
| `runs/pet_wlyu7_6a/bericht.md` | Entsteht nach Abschluss mit Initialisierung, Einstellungen, Laufzeit, Validierungs- und Testwerten |

Die App verwendet weiterhin `YOLO/pet.pt`. Erst wenn die Testauswertung von
`best.pt` erfolgreich durchgelaufen ist, ersetzt das Skript die Datei über
eine temporäre Kopie. Es gibt keine automatische Mindestgüte. Vor dem Einsatz
an der Anlage die Erkennung auf der echten Sortierplatte prüfen. Eine bereits
laufende App muss neu gestartet werden, um die neuen Gewichte zu laden.

Das vorherige Modell wurde unter `backups/pet_2ee59aa39fd3.pt` gesichert und
byteweise mit dem Original verglichen. Weitere Sicherungen erhalten einen
Namen aus dem SHA-256-Prüfwert. Neue Laufordner und Sicherungen bleiben lokal.
Die ursprünglichen Aufnahmen und die Sortierlogik wurden nicht geändert.

## Durchgeführte Prüfungen

- Die gespeicherte Konfiguration des GPU-Laufs enthält `model: yolo26n.yaml`,
  `pretrained: false`, `resume: false` und `amp: false`.
- Alle 1.741 Originaldateinamen sind genau einer Teilmenge zugeordnet.
  Die 4.478 exportierten Boxen wurden auf Klassen und normierte Werte geprüft.
- Vier automatisierte Tests in `test_train.py` prüfen Seriengrenzen und
  Reproduzierbarkeit, Trainingsparameter und Sicherung, den Lauf ohne Export
  sowie den Schutz des App-Modells bei fehlerhafter Testauswertung. Sie liefen
  erfolgreich durch. Der Modellaufruf wird in diesen Tests simuliert.
- Im realen GPU-Lauf wurden die ersten Epochen abgeschlossen und beide
  Gewichtsdateien `best.pt` und `last.pt` geschrieben. Die endgültige Bewertung
  folgt nach dem Training im automatisch erzeugten Bericht.

Die Tests lassen sich aus dem Projektordner MISS mit
`python -m unittest YOLO.test_train -v` wiederholen.
