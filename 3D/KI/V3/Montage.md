# MISS V3 · Montage des Druckprototyps

Zuerst die beiden Passproben drucken. Der Entwurf verwendet die zwei vorhandenen Servos mit ihren passenden Originalhörnern. Deren Verzahnung und tatsächliche Abmessungen sind im Projekt nicht vollständig modelliert. Die orange Hebelform in FreeCAD ist eine Referenz für die Einbaulage.

## 1 · Vor dem großen Druck

- **Hebellehre** mit der kleinen Öffnung auf die Drehachse des realen Horns legen. Die zweite Öffnung muss zur Anlenkung passen. Der Entwurf setzt 18,41 mm Achsabstand, ein etwa 2 mm dickes Horn, eine M3-Durchführung und Platz für eine Mutter auf der Rückseite voraus. Der Mittelpunkt der unteren Kugel liegt 7,5 mm vor der Auflagefläche des Horns. Bei abweichendem Horn zuerst die Anbindung anpassen. Kein Loch in eine zu schmale Lasche bohren.
- **Testgelenk** mit beiden Körpern als ein Objekt flach drucken. Die Kugel muss sich nach dem Abkühlen mit einer durchgesteckten Schraube bewegen lassen und im Auge bleiben. Der radiale Spalt beträgt 0,35 mm. Gedrucktes Spiel und Losbrechkraft hängen vom Drucker ab.
- Die Servolaschen im CAD haben 49,6 × 9,9 mm Mittenabstand. Die lichte Weite der Halter ist 40,6 mm. Die Servo-Passprobe entspricht dem V2-Sockel.

## 2 · Druckliste

| Datei | Stück | Hinweise |
|---|---:|---|
| 01_Sockel | 1 | Halter integriert. Der Sockel der V2 passt ebenfalls. |
| PIP_01_Turm | 1 | Stehend auf den Füßen. Die Fenster überbrücken jeweils 11 mm. |
| PIP_02_Kardan_zusammen | 1 | Drei verschachtelte Körper. Die Auflagen für die Platte sind Teil der beweglichen Brücke. |
| PIP_03_Koppel_2x | 2 | Jede Stange enthält zwei gefangene Kugeln. Achsabstand 50,688 mm. |
| Distanz_8x | 8 | Je eine Hülse links und rechts jeder Kugel. Ø 5,2 × 2,5 mm, Bohrung Ø 3,3 mm. |
| Platte_V3 | 1 | Optionaler Neudruck, etwa 350,1 × 284,2 mm. Außendurchmesser des vorhandenen Rings 400 mm. |
| Schablone_Platte | 1 | Nur zum Nachrüsten einer kompatiblen vorhandenen Platte. |

Die gelieferten STL-Lagen beibehalten. Als Startwert bei 0,4-mm-Düse 0,16 mm Schichthöhe und vier Wandlinien verwenden. Bei allen Print-in-Place-Teilen die Körper gemeinsam importieren. Keine automatische Trennung, Vereinigung oder Stützstruktur in den Lagerspalten. In der Vorschau prüfen, ob der erste Layer die Spalte offen lässt. Die flach liegenden Koppeln ohne Support drucken. Beim Kardan die freien Unterseiten der Arme von außen abstützen, die mittlere Brücke in Y-Richtung über die 25 mm zwischen den Wangen führen. Keinen schwer entfernbaren Support zwischen Kreuz und Brücke einschließen. Die gekrümmte Platte braucht je nach Verfahren zusätzliche Abstützung. Bei zu kleinem Druckbett zuerst die vorhandene Platte prüfen.

## 3 · Zukaufteile und Bestand

| Verbindung | Menge und Richtmaß |
|---|---|
| Sockel an vorhandener Basis | 4 bündig sitzende Senkschrauben passend zu den vorhandenen Kernlöchern, Lochbild 49 × 10 mm |
| Servo an Sockel | 8 × M3 × 20 und 8 M3-Muttern |
| Turm an Sockel | 4 × M3 × 12 |
| Kardanrahmen an Turm | 2 × M3 × 14 Senkkopf |
| Untere Kugel an Originalhorn | 2 × M3 × 20 mit niedrigem Kopf und 2 M3-Muttern |
| Obere Kugel an Brücke | 2 × M3 × 25 mit niedrigem Kopf und 2 M3-Muttern |
| Platte an Brücke | 4 × M3 × 6 mit flachem, breitem Kopf |

Zusätzlich zwei Servos mit Originalhörnern und deren Zentralschrauben. Die M3-Muttern sind mit 2,4 mm Höhe modelliert. Für abweichende Muttern oder Hornstärken die Schraubenlänge und den Freigang neu prüfen. Die gedruckten Kernlöcher Ø 2,6 mm für M3 vorbereiten. Keine Schraube in den Bewegungsraum durchstehen lassen.

## 4 · Einbau

1. Sockel bündig auf der vorhandenen Basis befestigen. Die Servos von innen einsetzen, Abtriebe zur Mitte. Durch jede Lasche zwei Schrauben führen und außen mit Muttern sichern. Steckern und Kabeln Platz lassen.
2. Beide Originalhörner zunächst abgenommen lassen. Untere Verbindung von innen nach außen aufbauen — Schraubenkopf, Distanz, Kugel, Distanz, Horn, Mutter. Die Schraube klemmt nur die Kugel zwischen den Distanzen. Das Stangenauge muss frei schwenken. Beide Hörner bei mechanischer Mittelstellung waagerecht wie in Mechanik.png aufsetzen und mit den Originalschrauben sichern.
3. Turm mit vier Schrauben am Sockel befestigen. Kardan von Stützresten befreien und beide Achsen einzeln prüfen. Die zwei Senkschrauben vor dem Aufsetzen in den Rahmen setzen und über die seitlichen Werkzeugöffnungen der Brücke anziehen.
4. An beiden oberen Aufnahmen eine Distanz auf jede Seite der Kugel setzen. Bei wenig Platz die M3 × 25 von außen durch die orange Lasche, Distanz, Kugel und Distanz schieben und innen mit der Mutter sichern. Das kehrt die Schraubenrichtung gegenüber der CAD-Darstellung um. Freigang der Mutter anschließend prüfen. Für die gezeichnete Richtung den Bolzen vorab durch die Kugel stecken und die Stange von innen an die Lasche heranführen.
5. Die vier Auflagen der beweglichen Brücke bilden ein 28 × 28 mm großes Lochquadrat. Die Platte mit vier Ø-3,5-mm-Durchgängen von oben verschrauben. Die lange Plattenachse liegt in der Gesamtdatei entlang X. Bei Nachrüstung die Schablone mittig ausrichten. Die V3-Platte hat eine gekürzte Mittelaufnahme und ist gegenüber dem ursprünglichen Zusammenbau um 90° gedreht. Die Schablone allein korrigiert die alte Aufnahme nicht. Vor dem Bohren prüfen, ob die Platte auf allen vier Auflagen sitzt und mittig frei ist.
6. Vor dem Betrieb ohne Last prüfen, ob beide Stangen frei laufen und die Platte in der Mitte waagerecht steht. Die Hörner für eine freie Handprobe von der Verzahnung lösen. Zuerst kleine Wege prüfen. Bei Klemmen, lockeren Kugeln oder Kontakt mit dem Ring abbrechen.

## 5 · Prüfumfang

Die FreeCAD-Dateien enthalten statische Einbaulagen. Die Kinematik wurde separat mit starren Stangen und der Servoachse aus dem Projektmodell gerechnet. Das Prüfraster umfasst alle 25 Kombinationen aus −15°, −10°, 0°, +10° und +15° je Achse. Geprüft wurden unter anderem die Stangen gegen ihre Umgebung, die bewegliche Brücke gegen den Rahmen und die Platte gegen Ring und Stützen. Die plan anliegenden Hebel wurden für die Kontaktprüfung 0,01 mm von der Servo-Stirnfläche abgerückt. Die Probe erfasst weder alle Zwischenstellungen noch Verformung, Getriebespiel, Schraubensicherung, tatsächlichen Servoweg oder Belastbarkeit. Die Reibung der Kugelgelenke und die Eignung für das reale Sortiergut sind offen.
