# MISS – Kardan-Prototyp

Stand 23c6ebb. Die Dateien dienen zur Passprobe. Die neue Mechanik ersetzt beide bisherigen Servohalter und das Print-in-Place-Gestänge. Die Achsen kreuzen sich 130 mm über der Unterseite der Basis. Die Außenmaße von Basis, Ring und Kameraträger bleiben erhalten.

## Vor dem Druck

Zuerst das Lochbild am realen Sockel prüfen. In FreeCAD liegen die vier Bohrungen bei x = −13 und +36 mm sowie y = ±5 mm. Der Abstand beträgt 49 × 10 mm. Die Oberseite liegt bei z = 41 mm. Der Sockel hat vier Durchgänge mit Ø 3,4 mm und Senkungen. Die vorhandenen Kernlöcher haben Ø 2,5 mm. Schrauben und Kopfform am Aufbau abgleichen.

Die Sortierplatte ist um 90° gedreht und um 1 bzw. 2 mm nachzentriert. Die alte Aufnahme unterhalb z = 146 mm entfällt im Modell. Vor einem Umbau die Aufnahme und die Kontaktfläche an einer Kopie überprüfen. Die Originalplatte für die erste Passprobe unversehrt lassen.

## Druck und Montage

Die STL-Dateien liegen bereits in Druckorientierung vor. Startwerte für den Probedruck sind 0,2 mm Schichthöhe und vier Wandlinien. Die waagerechten Bohrungen der Brücke auf Überhänge prüfen. Alle fünf STL-Dateien wurden als geschlossene Netze geprüft.

1. **01_Sockel × 1** zuerst alleine drucken. Schrauben bündig versenken. Überstand über Raspberry Pi, Stecker und Kabel prüfen. Befestigungsbänder vor dem Aufschrauben durch die Schlitze fädeln.
2. **02_Wange × 2 und 05_Steg × 1** flach drucken. Steg zwischen die Wangen setzen und mit zwei M3-Durchgangsschrauben samt Muttern verbinden. Die Breite beträgt zusammen 25,8 mm. Die Füße haben vier Durchgänge für M3. Die Kernlöcher im Sockel vor der Montage passend zum verwendeten Gewinde vorbereiten. Schrauben dürfen unten nicht vorstehen.
3. **03_Bruecke × 1** mit der Plattenseite auf dem Druckbett drucken. Vier Lagersitze mit Ø 6,2 mm sind für Buchsen mit 6 mm außen, 4 mm innen und 6 mm Länge vorgesehen. Die Passung zuerst an einer Wange prüfen. Die nominelle Luft erfordert je nach Druck eine Anpassung oder Fixierung. Die Buchsen dürfen im Sitz nicht wackeln.
4. **04_Servoblock × 2** unter die beiden liegenden Servos setzen. Die Schlitze im Sockel sind für eine provisorische Befestigung mit schmalen Bändern vorgesehen. Prüfen, ob die Servolaschen und Kabel frei bleiben. Die vorhandenen Servomodelle dienen als Platzhalter.
5. Zuerst ohne Platte von Hand bewegen. Den Lagerkern, die Befestigung der Zapfen, die Kugelköpfe, die Servohebel und die Verbindung zur Sortierplatte vor einer Belastung auslegen. Diese Teile sind in FreeCAD vereinfacht dargestellt. Die STL-Dateien allein ergeben keinen funktionsfähigen Bausatz.

## Bewegungsprüfung

Die Platte wurde in allen vier diagonalen Richtungen in 5°-Schritten von 0 bis 25° je Achse auf Schnitt mit den Netzen von Ring, Basis, Kameraträger, Adaptern, Displayhalter, Gehäuse, Servos, Servoblöcken und Lagerwangen geprüft. Die Brücke wurde gegen die Wangen geprüft. An diesen Stützstellen wurde keine Überschneidung gefunden. Zwischenwinkel, vollständige Gelenkbewegung, Fertigungstoleranzen, Kabel und Belastungen sind offen.

Bei 20 mm Hebelradius, 46 mm Anlenkradius und 59 mm Abstand der Kugelmitten ergeben sich bei 15° je Achse ungefähr 34–38° Hebelweg aus der Mitte. Das entspricht etwa 21° Gesamtneigung. Bei 25° je Achse sind mehrere Eckstellungen geometrisch unerreichbar. Die erforderliche Neigung zum Abrutschen sowie die Steifigkeit müssen am Prototyp geprüft werden.
