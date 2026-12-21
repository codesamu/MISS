# Modellprüfung vom 21.12.2026

Der Trainingslauf `pet_8xmhw_y1` erreichte 200 von 200 Epochen. Die Modelle
wurden auf Basis von `yolo26n.yaml` mit zufällig initialisierten Gewichten
trainiert. Die beiden Klassen sind `aluminum-can` und `plastic-bottle`.

## Auswahl

Der Vergleich auf den 210 Validierungsbildern verwendete die bisherige
Erkennung ab 25 % und Freigabe ab 60 %. Für die Simulation wurde jedes
Originalbild auf 640 × 480 skaliert und mit dem Plattenausschnitt verarbeitet.
Die App hätte bei gleichbleibender Erkennung mit `best.pt` sieben falsche
und 164 richtige Freigaben erteilt, mit `last.pt` zwei falsche und 177 richtige.
Deshalb enthält `model/pet.pt` den Stand aus Epoche 200.

SHA-256 von `model/pet.pt` ist
`4396e1fdbbc4d17039316d8af8efe2f7e7c2fbb28ad7982cc307dc2510044d23`.

## YOLO-Auswertung auf den 192 Testbildern

| Modell | Precision | Recall | mAP50 | mAP50–95 |
|---|---:|---:|---:|---:|
| Epoche 175, best.pt | 85,16 % | 96,55 % | 91,37 % | 85,67 % |
| Epoche 200, last.pt | 86,75 % | 97,70 % | 92,42 % | 87,04 % |

Die YOLO-Metriken werden auf den zugeschnittenen Testbildern berechnet.
Sie geben keine direkte Auskunft über die Fehlerquote der Mechanik.

## Freigaberegeln der App

Die Erkennung beginnt jetzt bei **40 %**, die Freigabe bei **85 %**.
Bei 85 % blieben auf der Validierungsmenge 177 richtige Freigaben erhalten.
Bei 90 % wären es 156 gewesen. Für die Simulation auf dem PC wurde pro
Einzelbild jeweils eine CPU-Vorhersage dreimal mit 0,55 Sekunden Abstand
an den Ablauf übergeben. So lässt sich prüfen, was bei unveränderter
Erkennung passieren würde. Das misst keine Stabilität über echte Videobilder.

| Testmotiv | Bilder | Richtig freigegeben | Falsch freigegeben | Keine Freigabe |
|---|---:|---:|---:|---:|
| Dose | 87 | 62 | 18 | 7 |
| PET-Flasche | 88 | 77 | 0 | 11 |
| Leere Platte | 17 | 0 | 0 | 17 |

Alle 18 Fehlfreigaben betreffen eine Serie mit einer schwarz-gelben Dose
vom 30.09.2026. Die App würde sie als PET sortieren. Mit 25 % und 60 % gab
es in dieser Serie 21 Fehlfreigaben. Die Bilder zeigen verschiedene Lagen
derselben Verpackungsart. Eine höhere Schwelle allein löst das Problem
nicht. Für die nächste Prüfung weitere Exemplare bei anderen Lichtverhältnissen
aufnehmen und in der Praxis ohne Servos testen. Die Testdaten wurden beim
Schwellenvergleich mitbetrachtet.

## Gespeicherte Pi-Kamerabilder

Für den zweiten Test wurden die 17 echten Kamerabilder der vier Serien aus
`diagnose_20261220_174045.zip` mit den gespeicherten Zeitabständen ausgewertet.
Die leere Platte blieb ohne Erkennung. Die weiße Monster-Dose wurde in der
ersten Lage wegen widersprüchlicher Klassen blockiert. Nach dem Drehen wurde
sie korrekt als Dose freigegeben. Die Flasche wurde korrekt als PET freigegeben.

Ein zusätzlicher Dry-Run mit nachgebildeter Kamera, Display und Touch lief am
PC durch und protokollierte die simulierte Dosenfreigabe nach links vorne.
Das Paket enthält weder die Diagnoseaufnahmen noch lokale Protokolle.
