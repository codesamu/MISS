# MISS V4 – Drehen und Kippen

Der untere HS-311 dreht den Außenring und die waagerechte Platte nach links oder rechts. Der zweite HS-311 sitzt auf dem Drehteller. Er kippt die Platte über eine 38 mm lange Koppel in die eine oder andere Richtung. Die Platte kehrt vor der nächsten Drehung in die Waagerechte zurück. Die Begrenzung auf ±45° vermeidet eine volle Kabelumdrehung.

| Drehung | Kippen | Abwurfrichtung im CAD |
|---|---|---|
| +45° | +25° | +X, +Y |
| +45° | −25° | −X, −Y |
| −45° | +25° | +X, −Y |
| −45° | −25° | −X, +Y |

Die Winkel beziehen sich auf die CAD-Achsen. Vorzeichen und Nullpunkte am realen Servo prüfen. Die Steuerung wurde nicht geändert. Die Bilder Mitte, Gedreht und Gekippt zeigen dieselbe Kameraposition ohne Kamerabügel. Die vollständige Baugruppe enthält den Bügel.

## Vor dem Druck prüfen

- Die Originalscheibe des Drehservos ist als Mitnehmer mit Ø 22 mm, 2,7 mm Höhe über dem Wellenende und zwei Bohrungen im Abstand 16 mm angenommen. Am realen Aufbau muss ihre Auflagefläche bei z = 61 mm bündig mit dem Laufring liegen. Die zentrale Öffnung Ø 7 mm dient als Werkzeugzugang. Wenn das Horn abweicht, zuerst Lochbild und Höhe anpassen. Eine verspannte Scheibe würde das Lager verklemmen oder die Welle belasten.
- Für den Kippservo sind ein Originalhorn mit 18,41 mm Hebelarm und etwa 2 mm Materialstärke sowie Laschen mit 49,6 × 9,9 mm Mittenabstand vorgesehen. Die drei Passproben dienen zur Kontrolle des Horns, der Laschen und der Beweglichkeit der Kugeln. Beide Verzahnungen und die Zentralschrauben bleiben Originalteile.
- Die Platte der V4 hat vier kurze Freischnitte am Rand. Die ursprüngliche Platte und die V3 sind für den vollen Kippweg nicht freigeprüft. Der V4-Druck benötigt etwa 350,1 × 284,2 mm Bauraum in der Ebene. Die vier Durchgänge haben Ø 3,5 mm im Quadrat 28 × 28 mm.

## Teile und Montagefolge

1. **01_Drehlager_PIP** einmal flach drucken. Der Außenring mit Ø 116 mm umfasst einen konischen Führungssteg. Der kleinste Spalt beträgt rund 0,39 mm. Beide Körper gemeinsam und ohne Support in der Fuge drucken. Die Taschen unter dem Innenring in der Vorschau auf Brücken prüfen. Den Ring nach dem Abkühlen von Hand lösen und auf Kipp- und Reibspiel prüfen. Ein schwergängiges Lager nicht mit dem Servo freifahren.
2. Drehservo in die vorhandene Basis setzen. Den Innenring über die Servolaschen legen. Die Befestigung nutzt das 49 × 10 mm große Lochbild der Basis. Vier M3-Senkschrauben passend zur vorhandenen Gewindetiefe wählen. Bei 8 mm Aufbauhöhe ist M3 × 16 ein Ausgangswert. Die im Modell verbleibende Luft unter den Laschen am Original prüfen und bei Bedarf ausgleichen. Vor der Montage des Tellers kontrollieren, dass der Innenring aufliegt und der Außenring frei ist.
3. **02_Drehteller** einmal mit der ebenen Unterseite nach unten drucken. Die Originalscheibe über zwei M2-Schrauben und Muttern montieren, als Ausgangswert M2 × 12. Den Teller auf das zentrierte Servo setzen, die originale Mittelschraube einsetzen und den Teller mit sechs M3 × 12 Senkschrauben am Laufring befestigen. Die sechs Senkungen müssen bündig bleiben. Die Leitung des mitdrehenden Servos außen mit einer lockeren Schlaufe führen und bei beiden Endstellungen prüfen.
4. Den seitlichen Kippservo mit vier M3 × 20 und vier Muttern an den beiden integrierten Wänden montieren. **03_Stuetzen_2x** zweimal flach drucken. Die Füße mit je zwei M3 × 12 am Drehteller verschrauben.
5. **04_Kippachse_PIP** einmal in der gelieferten Lage drucken. Beide Körper zusammenlassen. Lagerfugen von Support freihalten, die frei auskragenden Bereiche der Brücke bei Bedarf von außen stützen. Die Zapfen haben rund 0,35 mm Mindestabstand. Die Lasche zeigt zum Kippservo. Den Rahmen mit zwei M3 × 14 Senkschrauben auf den Stützen befestigen.
6. **05_Koppel_PIP** einmal flach mit beiden Kugeln drucken. **Distanz_4x** viermal drucken. Je eine Hülse pro Kugelseite einsetzen. Unten M3 × 20 durch Hülsen, Kugel und Horn führen, oben M3 × 25 durch Hülsen, Kugel und 7-mm-Lasche. Jeweils mit einer flachen M3-Mutter sichern. Die Achsen sollen die Kugeln halten und die Stangenaugen beweglich lassen. Die Koppel steht in der Mittelstellung senkrecht. Das Servo zuerst mittig stellen und das waagerechte Horn mit seiner Originalschraube sichern.
7. **Platte_V4** wie im Gesamtmodell ausrichten, lange Achse quer zur Kippachse. Mit vier flachen M3 × 6 von oben an den integrierten Auflagen befestigen. Die gedruckten Kernlöcher Ø 2,6 mm vor der Montage für M3 vorbereiten. Schraubenlängen und Überstände am Druck kontrollieren.

## Prüfgrenzen

Die Baugruppen sind statische FreeCAD-Modelle. Die Bewegung wurde separat aus den Achspositionen berechnet. Geprüft wurden die horizontale Drehung von −45° bis +45° in 5°-Schritten und an beiden Enden die Neigung von −30° bis +30° in 5°-Schritten. Die V4-Platte berührte dabei weder Ring noch Stützen. Bei −35° trat im Vorentwurf Kontakt zwischen Kipprahmen und Brücke auf. Deshalb zunächst ohne Last mit kleineren Winkeln testen. Für die Abbildungen wurden 25° verwendet.

Die Netzprüfung ersetzt keinen realen Lastversuch. Reibung, Spiel, Kippmoment, Kabelbewegung und das Abrutschen der Abfälle sind offen. Die Servoscheibe, der Hebel sowie die Befestigungsmittel sind teils vereinfacht oder nur als Bohrungen dargestellt. Der Drehring soll seitliche Lasten aufnehmen. Ob er das Wackeln genügend reduziert, hängt insbesondere von der Druckpassung und der Höhe des Mitnehmers ab.
