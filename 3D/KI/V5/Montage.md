# MISS V5 · Kompakter Dreh- und Kippmechanismus

Der untere Servo dreht über eine Servoscheibe den Teller und den darauf stehenden Kippservo. Eine 26 mm lange Koppel verbindet das obere Horn mit der gelagerten Kippbrücke. Der Kippservo dreht samt Kabel mit. V5 benötigt die Platte mit den vier Freischnitten aus V4. Die beiliegende Platte hat die gleiche Geometrie.

## Einbau und Passproben

1. Vor dem Druck die Originalhörner prüfen. Unten ist eine Scheibe Ø 22 mm mit 16 mm Lochabstand, 2,7 mm Höhe über dem Wellenende und Auflage bei z = 61 mm angenommen. Oben sitzt ein 2 mm dicker Hebel mit 18,41 mm Achsabstand. Die Hebellehre hilft beim Vergleich. Der Abstand der vier Befestigungspunkte am Kippservo beträgt 49,6 × 9,9 mm. Sind diese Maße anders, zuerst die Anbindung anpassen. Die Originalverzahnungen und Zentralschrauben werden wiederverwendet.
2. **01_Fuss** über dem Drehservo auf die vorhandene Basis setzen. Vier passende Senkschrauben am Lochbild 49 × 10 mm verwenden. Die Schraubenlänge nach der Gewindetiefe des Bestands wählen. Die Laschen müssen spielfrei aufliegen.
3. **02_Drehlager_PIP** mit der flachen Seite nach unten in einem Stück drucken. Den Innenring mit vier M3 × 12 Senkschrauben auf dem Fuß befestigen. Die Schrauben dürfen nicht in den Servo ragen. Der Außenring muss sich frei und ohne fühlbares Kippeln drehen. Den Lauf zunächst von Hand und dann unter leichter außermittiger Last prüfen.
4. **03_Teller** mit zwei passenden M2-Senkschrauben an der Originalscheibe montieren. Die Köpfe müssen bündig sitzen. Die Mittelschraube ist durch die Öffnung im Teller zugänglich. Den Teller mit sechs M3 × 10 Senkschrauben am Außenring sichern. Die Scheibenhöhe muss zum Drehring passen, ohne ihn zu verspannen.
5. Den aufrecht stehenden Kippservo von der offenen Vorderseite in **04_Servokaefig** einsetzen und mit vier M3 × 10 an den Querstreben befestigen. Der Abtrieb zeigt zur offenen Seite. Den Käfig mit vier M3 × 10 am Teller montieren. Die Leitung mit einer freien Schlaufe zur Basis führen. Die Befestigungen des Käfigs dürfen unten nicht am Drehring schleifen.
6. **05_Kippachse_PIP** in der gelieferten Lage drucken. Die zwei Senkschrauben M3 × 12 durch die Werkzeugöffnungen der Brücke am Käfig befestigen. Die äußere Lasche weist zum Servohebel. Die Kippbrücke muss sich ohne Kontakt zu Käfig und Servo bewegen.
7. **06_Koppel_PIP** einmal und **Distanz_4x** viermal drucken. Je eine Hülse auf jede Kugelseite setzen. Unten mit M3 × 20 und oben mit M3 × 25 verbinden, jeweils mit flacher Mutter. Die Kugeln festhalten, die Augen frei schwenken lassen. Das Horn bei neutralem Servo waagerecht montieren. Die Koppel steht dann senkrecht. Für die obere Schraube bei Bedarf die Einsteckrichtung umkehren und den Freigang prüfen.
8. **Platte_V5** mit vier flachen M3 × 6 an den Auflagen montieren. Lochbild 28 × 28 mm. Vorhandene V4-Platten sind verwendbar. Die originale ungekürzte Platte kann beim Kippen an den Stützen anschlagen.

Die Schraubenlängen sind Richtwerte. M3-Kernlöcher Ø 2,6 mm für die gewählte Schraubverbindung vorbereiten. Schraubenköpfe, Muttern, Kabel und Servohörner sind teils vereinfacht oder nur als Anschlüsse dargestellt.

## Druckhinweise und Prüfung

Alle Teile mit PIP im Dateinamen als gemeinsames Objekt laden. Die getrennten Körper weder vereinigen noch neu anordnen. Das Drehlager hat etwa 0,39 mm Mindestspalt, Kippachse und Kugelgelenke etwa 0,35 mm. Mit dem Testgelenk beginnen. Bei 0,4-mm-Düse sind 0,16 mm Schichthöhe und vier Wandlinien ein Ausgangspunkt. Keine Stützen in den Gelenkspalten erzeugen. Freie Arme der Kippbrücke außen abstützen. Die obere Querstrebe des Käfigs überbrückt rund 21 mm. Die Schichten vor dem Druck im Slicer kontrollieren.

Die FreeCAD-Dateien zeigen den statischen Aufbau. Die separate Netzprüfung umfasste Drehungen von −45° bis +45° bei waagerechter Platte und Neigungen von −30° bis +30° in beiden Endlagen, jeweils in 5°-Schritten. Bei Kontaktflächen an Servo und Hebel wurden 0,01 mm Prüfabstand angesetzt. Zuerst waagerecht drehen, dann kippen, vor dem Zurückdrehen wieder waagerecht stellen. Die Steuerung blieb unverändert. Zwischenstellungen, Tragfähigkeit, Spiel, Kabelweg und Reibung sind am realen Aufbau zu prüfen.

Vergleich.png zeigt V4 links und V5 rechts bei identischem Maßstab. Die rechteckige Grundfläche der mitdrehenden Mechanik ohne Platte beträgt in Neutralstellung etwa 78 × 86,3 mm statt 116 × 147 mm. Der maximale Abstand zur Drehachse in dieser Stellung sinkt von 93,4 auf 52,1 mm. Die Montagehöhe der Platte bleibt gleich.
