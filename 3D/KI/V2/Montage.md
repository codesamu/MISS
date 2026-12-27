# MISS V2 – seitliche Servobefestigung

Beide Varianten verwenden denselben Sockel mit vier integrierten Haltewänden. Die früheren Servoblöcke und Befestigungsbänder entfallen. Die Sockeldatei nur einmal drucken. Die Montagehinweise im übergeordneten Ordner beschreiben die ältere Version.

## Passprobe und Montage

1. Zunächst nur **Passprobe-Servo.stl** drucken. Der kleine U-Bügel bildet die Anschlagflächen und vier Bohrungen eines Halters ab. Prüfen, ob der reale Servo zwischen die Wände passt, beide Laschen aufliegen und alle Schrauben ohne Verspannung durchgehen. Die Probe wird später nicht verbaut. Das Projektmodell ergibt 49,6 × 9,9 mm Mittenabstand, 40,6 mm lichte Weite und 2,7 mm Laschendicke. Gummitüllen und Distanzhülsen sind nicht berücksichtigt.
2. **01_Sockel.stl** flach drucken. Die acht waagerechten Durchgänge sind mit Ø 3,4 mm modelliert. Bei Bedarf nach dem Druck freimachen. Den Sockel mit vier bündig versenkten Schrauben am vorhandenen Lochbild 49 × 10 mm befestigen. Die Vertikalbohrungen für die beiden Turmvarianten sind unterschiedlich. Jeweils nur einen Satz verwenden.
3. Vor dem Anbau des Turms die Servos mit den Abtrieben zur Mitte von innen in die Halter schieben. Von der Laschenseite je vier M3 × 20 einsetzen und außen mit M3-Muttern sichern. Die Schrauben im Wechsel anziehen. Keine Kunststofflasche verformen. Die modellierte Schraubenlänge gilt für 14 mm Wandstärke und direkt anliegende Laschen.

## Print-in-Place

Die drei STLs unter **Print-in-Place/STL-Prototyp** bilden Sockel, Turm und das bewegliche Kardangelenk. Die Alternative unter **STL-Prototyp** ist für separate Lagerbuchsen und einen Metallkern ausgelegt.

- **PIP_01_Turm.stl** auf den Füßen drucken. Die vier Fußbohrungen liegen auf 36 × 28 mm. Für die M3-Schrauben sind Ø 2,6 mm Kernlöcher im Sockel vorgesehen. Gewinde passend zum Material herstellen. Für die 6 mm hohen Füße sind M3 × 12 als Ausgangspunkt vorgesehen.
- **PIP_02_Kardan_zusammen.stl** in der gelieferten Lage importieren. Die drei geschlossenen Körper in gemeinsamer Position belassen. Kein automatisches Anordnen einzelner Körper und keine Vereinigung der Spalte. Rahmen, Kreuz und Brücke beginnen auf der Druckplatte. Vier konische Zapfen halten die Teile zusammen.
- Als Startwerte für eine 0,4-mm-Düse eignen sich 0,16 mm Schichthöhe und vier Wandlinien. Die ersten Schichten auf verbreiterte Kanten prüfen. Der kleinste konstruktive Abstand an den Kegeln beträgt 0,354 mm. In der Schichtvorschau die Lager und Trennfugen für Stützmaterial sperren. Die freien Enden der Brücke außen abstützen. Der mittlere Bereich überspannt 25 mm zwischen den beiden Wangen. Brückenrichtung dort entlang der langen Y-Achse einstellen und die Vorschau prüfen.
- Das Gelenk abkühlen lassen, äußere Stützen entfernen und beide Achsen von Hand einzeln prüfen. Für eine Passprobe das Gelenk ohne Servos montieren. Die zwei M3-Senkschrauben vor dem Aufsetzen in den Rahmen einsetzen. M3 × 14 ergibt etwa 9 mm Eingriff im Turm. Die Öffnung in der Brücke ist als Werkzeugzugang gedacht. Die Schraubenköpfe müssen bündig sitzen.

## Prüfstand

Die drei Körper des Gelenks und der Turm wurden im Dreiecksmodell bei 441 Winkelkombinationen von −20° bis +20° je Achse in 2°-Schritten ohne erkannte Überschneidung geprüft. Die Servolaschen liegen am Sockel an. Bei 0,01 mm Abstand zur Anschlagfläche ergab die Netzprüfung keine Überschneidung beider Servogehäuse mit dem Sockel.

Das ist ein Druckprototyp. Die Prüfung umfasst weder Last, Spiel und Verschleiß noch den vollständigen Hub der Anlenkung. Die Hebel, Kugelköpfe, Koppelstangen und Verbindung zur angepassten Sortierplatte sind im Gesamtmodell schematisch dargestellt. Sie gehören nicht zum Print-in-Place-Druck. Die ursprüngliche Platte hat unterhalb von 146 mm eine andere Aufnahme. Vor dem Umbau die tatsächlichen Maße prüfen.
