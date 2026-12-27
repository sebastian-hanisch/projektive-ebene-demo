# Projektive Ebenen: wann Rechnen das Suchen ersetzt – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-projektive-ebene-demo.streamlit.app/)**

Teil der Reihe **Blockpläne und Designtheorie** in der „Konzepte“-Reihe der Website „Sebastian Hanisch – Operations Research und Machine Learning“. Die Frage der Reihe: **Wann gibt es den ausgewogenen Plan, und was hilft beim Finden: eine Vorgabe,
eine andere Darstellung oder ein anderes Suchverfahren?** In der [Kramer-Mesner-Demo](https://github.com/sebastian-hanisch/kramer-mesner-demo) muss man die Gruppe probieren und weiß vorher nicht, ob sie Lösungen verliert. Hier, für Ebenen, ist für Primzahlpotenzen eine passende Gruppe bekannt, ein weiterer Schritt (Multiplikator) ist durch einen Satz verlustfrei, und eine Formel braucht gar keine Suche. Weiter geht es mit [orthogonalen lateinischen Quadraten](https://github.com/sebastian-hanisch/orthogonale-quadrate-demo): Eine Ebene der Ordnung n ist dasselbe wie n − 1 paarweise orthogonale Quadrate.

## Warum dieses Problem

Aus jeder projektiven Ebene wird ein Kartenspiel, in dem **je zwei Karten genau ein gemeinsames Symbol** haben: Karten sind Geraden, Symbole sind Punkte. Umgekehrt braucht es mehr; die drei Karten {0,1,2}, {0,3,4} und {0,5,6} haben diese Eigenschaft und sind keine projektive Ebene (verlangt ist etwa auch, dass je zwei Symbole auf genau einer Karte stehen und dass nicht alles an einer Karte oder einem Symbol hängt). An dieser einen Familie stehen vier Stufen der Vorgabe nebeneinander: Suche ohne Gruppe, zyklische Gruppe, Multiplikator und Formel über endliche Körper. Wie weit eine Suche dabei kommt, ist ein Ergebnis der gemessenen Einstellungen, **keine Grenze ihrer Stufe**.

## Modell

Eine **projektive Ebene der Ordnung n** ist ein 2-(n² + n + 1, n + 1, 1)-Blockplan, eine **affine Ebene** ein 2-(n², n, 1). Eine Gerade samt ihren Punkten streichen führt von projektiv zu affin; je Parallelklasse ein neuer Punkt, dazu eine Gerade durch die neuen Punkte, führt zurück. Gleichwertig sind affine Ebene, projektive Ebene und n − 1 paarweise orthogonale lateinische Quadrate (Rosa, Tagungsskript 2014).

**Die Leiter der Vorgaben:** Stufe 0 keine Vorgabe · 1 Symmetriebrechung (ohne Lösungsverlust) · 2 vorgegebene Automorphismengruppe (Kramer-Mesner-Methode; Differenzfamilien als Spezialfall; kann Lösungen verlieren) · 3 zusätzlich Multiplikator · 4 Formel oder Konstruktion (nur eine Familie). **Die Leiter ordnet nach Vorgabe, nicht nach Erfolg.** Stufe 0 für Ebenen steht in der Kramer-Mesner-Demo.

**Drei Antworten zur Existenz:** gibt es nicht (mit dem Beweis, der es zeigt), gibt es (mit Plan), offen. Ein aufgebrauchtes Budget ist keine davon, und „keine zyklische Ebene“ ist nicht „gibt es nicht“.

## Methodik

Die Zufallsreihenfolge mit Neustarts ist der naheliegende Gegner zur festen Reihenfolge. Sie läuft deshalb auf jeder Stufe, auf der eine eigene Suche rechnet.

| Stufe | Verfahren | Zähleinheit |
|---|---|---|
| 1 | **Gitterform:** Zeilen und Spalten sind zwei Parallelklassen, jede weitere Gerade eine Permutation, die Diagonale vorab; Matrixsuche über die Punktpaare. Dass dabei keine affine Ebene verloren geht, ist hier hergeleitet (in jedem 2-(n², n, 1) gibt es zu Block und Punkt außerhalb genau eine Parallele) und an allen 840 benannten 2-(9,3,1) nachgezählt. | gesetzte Geraden |
| 2 | **Differenzmengensuche:** n + 1 Zahlen modulo n² + n + 1, 0 und 1 vorab, Bitmasken mit Vorausprüfung | angenommene Zahlen |
| 3 | **Multiplikatorsuche:** Vereinigung ganzer Bahnen von x → p·x (p Primteiler von n); wahlweise mit vorab gewählter Bahn der 1 | gewählte Bahnen |
| 4 | **Singer** (zyklische Gestalt) und **Koordinaten** über GF(q); primitive Polynome als geprüfte Tabelle | ohne Suche |
| 1–3 | **Zufallsreihenfolge mit Neustarts** (gespeichert): dieselbe Suche der Stufe, je Versuch neu gemischt und mit fester Knotengrenze; Stufe 1 mischt Gleichstände und Kandidaten, Stufe 2 die Folge der Elemente, Stufe 3 die Folge der Bahnen. Drei (Stufe 1) bzw. fünf (Stufen 2 und 3) feste Zufalls-Seeds (SplitMix64) | Knoten wie in der Stufe |
| – | **Tabusuche auf den Paarzahlen** (gespeichert, für 2-(64,8,1) ohne Gruppe) | Züge |
| – | **CP-SAT** (nur gespeichert, `tools/pge_make_cpsat.py`) | Läufe mit Zeitlimit |

**Multiplikatorsatz** (nach Wikipedia „Difference set“ und Miller, Vorabdruck arXiv:2511.10231): Ist p prim, teilt n, nicht v, und ist p > λ = 1, so ist p·D eine Verschiebung von D. Weil ggT(v, n + 1) = 1 ist, hat genau eine Verschiebung die Elementsumme 0, und die bleibt unter x → p·x fest (hier hergeleitet und an allen Differenzmengen für n ≤ 4 nachgezählt). **Bahn der 1:** Mit D ist auch u·D (u teilerfremd zu v) eine Vereinigung ganzer Bahnen. Enthält D eine solche Einheit, kann man also die 1 in D legen. Nicht jede Menge enthält eine: Für n = 4 hat {3,6,7,12,14} keine, und dort kann die Vorwahl nichts finden. Mit Vorwahl ist ein leeres Ergebnis deshalb kein Beweis.

**Gleiche Regeln je Stufe:** Jede Stufe mit eigener Suche tritt in zwei Weisen an, in fester Reihenfolge und in Zufallsreihenfolge mit Neustarts. Für die Neustarts ist die Zahl der Versuche so begrenzt, dass ein Zufalls-Seed höchstens das Budget der festen Reihenfolge verbraucht (Stufe 1: 300.000, Stufe 2: 5.000.000, Stufe 3: 1.000.000 Knoten), und zusätzlich höchstens das Dreifache. Auf Stufe 1 ist 300.000 das Budget der festen Reihenfolge bei Ordnung 8; bis Ordnung 7 lief die feste Reihenfolge mit 10.000.000 Knoten und setzte mit fester Diagonale höchstens 374 Geraden, ohne sie höchstens 9.000. Die Knotengrenze je Versuch (1.000, 1.000 und 2.000) stammt aus einem Vorlauf mit den Zufalls-Seeds 101 bis 103, die in der Messung nicht vorkommen, und ist je Stufe für alle Ordnungen dieselbe. Der Vorlauf ist nicht gespeichert, und andere Grenzen sind nur grob durchprobiert. Die Grenzen sind nicht je Stufe gleich gut abgestimmt.

Die Knotenzahlen der Stufen sind **nicht** miteinander verrechenbar; auch ein Knoten derselben Stufe kostet in Zufallsreihenfolge nicht gleich viel Zeit wie in fester (bei der Gitterform deutlich mehr). Die Budgets der eigenen Verfahren zählen Knoten oder Züge, nie Sekunden. Jede gefundene Ebene wird gegen die Definition geprüft.

## Befunde (gemessen, keine Behauptungen)

**Welche Ordnungen finden die eigenen Verfahren in ihren Budgets?** Die Antwort hängt an Reihenfolge, Knotengrenze je Versuch, Zufalls-Seeds und Budget, nicht allein an der Stufe. Gemessen sind Stufe 1 bis Ordnung 8, Stufe 2 bis 13 und dazu 16, Stufe 3 und 4 bis 32; das Budget gilt je Lauf.

**Die Ordnungsgrenzen in dieser Tabelle sind Ergebnisse der gemessenen Einstellungen** (eine Knotengrenze je Versuch und Stufe, wenige Zufalls-Seeds), **keine Grenzen der Stufen.** Eine nicht gespeicherte Gegenmessung hat gezeigt: Mit anderen Knotengrenzen je Versuch oder anderen Zufalls-Seeds verschieben sich die Trefferzahlen und auch die größte gefundene Ordnung einer Stufe.

| Stufe (Budget je Lauf; Knotengrenze je Versuch der Neustarts) | feste Reihenfolge | Zufallsreihenfolge mit Neustarts, gleiches Budget | Neustarts, dreifaches Budget |
|---|---|---|---|
| 1 Gitterform (300.000 Knoten, feste Reihenfolge bis Ordnung 7 mit 10.000.000; je Versuch 1.000) | gefunden bis 7 (6 hat keine Ebene), 8 in diesem Budget nicht | bis 7 bei 3 von 3 Zufalls-Seeds, 8 bei keinem der drei Zufalls-Seeds | 8 bei keinem der drei Zufalls-Seeds (900.000 Knoten) |
| 2 zyklisch (5.000.000 Knoten; je Versuch 1.000) | alle Primzahlpotenzen bis 11 gefunden, 13 und 16 in diesem Budget nicht | alle Primzahlpotenzen bis 11 bei 5 von 5; 13 bei 2 von 5; 16 bei keinem der fünf Zufalls-Seeds | 13 bei 3 von 5, 16 bei keinem der fünf Zufalls-Seeds (15.000.000 Knoten) |
| 3 Multiplikator (1.000.000 Knoten; je Versuch 2.000) | alle Primzahlpotenzen bis 19, dazu 25, 27 und 32; 23 nur mit vorab gewählter Bahn der 1; 29 und 31 in diesem Budget nicht | ohne Vorwahl: alle bis 27 und 32 bei 5 von 5 (also auch 23); 29 bei 2 von 5; 31 bei 1 von 5. Mit Bahn der 1: 29 bei 3 von 5, 31 bei keinem der fünf Zufalls-Seeds | ohne Vorwahl: 29 bei 5 von 5, 31 bei 2 von 5. Mit Bahn der 1: 29 bei 4, 31 bei 1 (3.000.000 Knoten) |
| 4 Formel | jede Primzahlpotenz bis 32, ohne Suche | – | – |

* **Ordnet die Leiter noch?** Beantworten lässt sich das nur für die gespeicherten Läufe. Die größte Primzahlpotenz, die ein gespeicherter Lauf im Budget seiner Stufe fand, ist 7 auf Stufe 1, 13 auf Stufe 2 und 32 auf Stufe 3; gemessen sind die Stufen verschieden weit, und die drei Zahlen sind **keine Grenzen der Stufen**. Bei 32 endet die gemessene Liste, und Stufe 4 liefert jede Primzahlpotenz bis dorthin ohne Suche. Auch die Suche der Stufe 3 fand jede dieser Primzahlpotenzen in mindestens einem gespeicherten Lauf im Budget. Was die beiden in diesen Läufen trennt, ist die **Verlässlichkeit unserer Suche:** 31 fand Stufe 3 mit 2.000 Knoten je Versuch im gleichen Budget ohne Vorwahl bei 1 von 5 Zufalls-Seeds, die Formel liefert sie ohne Suche. Zählt man in den gespeicherten Läufen nur Funde bei jedem gemessenen Zufalls-Seed oder nur die feste Reihenfolge, ist die größte Primzahlpotenz mit Fund auf Stufe 1 die 7 und auf Stufe 2 die 11. Auf Stufe 3 sind es bei jedem der fünf Zufalls-Seeds alle Primzahlpotenzen bis 27 und die 32, in fester Reihenfolge ohne Vorwahl alle bis 19 sowie 25, 27 und 32. Die Budgets der Stufen sind verschieden und zählen Verschiedenes. Über 32 ist nichts gemessen.
* **Zufallsreihenfolge ist nicht überall besser.** Bei der Gitterform der Ordnung 7 braucht die feste Reihenfolge 41 gesetzte Geraden, die Neustarts 752 bis 10.771; auf Stufe 2 bei Ordnung 8 sind es 132 gegen 2.124 bis 21.827. Auf Stufe 3 bei Ordnung 17 ist es umgekehrt: 149.208 Knoten in fester Reihenfolge gegen 135 bis 2.693.
* **Was nicht gefunden wurde, ist keine Grenze der Aufgabe.** CP-SAT findet auf Stufe 3 ebenfalls 29 und 31 (siehe unten).

| Frage | Befund |
|---|---|
| Gitterform ohne Gruppe | In fester Reihenfolge Ebenen der Ordnungen 3, 4, 5 und 7 mit 5, 11, 29 und 41 gesetzten Geraden (n = 2 sofort). Ordnung 8: kein Fund in 300.000 Knoten (29.665 Geraden-Kandidaten). |
| Weitere Versuche bei Ordnung 8 ohne Gruppe | Alle ohne Fund: zweite Symmetriebrechung (eine weitere Gerade durch (0,0), bis auf Umnummerieren) in 4 Zweige zu je 100.000 Knoten; Zufallsreihenfolge mit Neustarts bei 3 Zufalls-Seeds zu je 900.000 Knoten; 3 Läufe der Tabusuche auf den Paarzahlen zu je 20.000 Zügen (kleinstes erreichtes S: 362 bis 372). Das gilt für diese Einstellungen; es ist keine Grenze der Stufe 1. |
| Ordnung 6 | **Es gibt keine Ebene:** Die Gitterform ist vollständig durchsucht, 374 Knoten (ohne feste Diagonale 9.000). Gegenprobe mit zweiter Symmetriebrechung (gleicher Suchkern): 19 und 39 Knoten, beide ohne Fund. Eine getrennt geschriebene Suche in den Orakeltests kommt zum selben Ergebnis. Damit gibt es auch keinen 2-(36,6,1) und keinen 2-(43,7,1). Bruck-Ryser sagt dasselbe ohne Suche. |
| Stufe 2, zyklisch, feste Reihenfolge | Alle Primzahlpotenzen bis 11, am teuersten 1.149.657 angenommene Zahlen bei n = 11. Ordnung 6: keine zyklische Ebene (2.730 Knoten, vollständig). Bei 10, 12, 13 und 16 ist das Budget von 5.000.000 Knoten aufgebraucht (für 10 und 12 gibt es nach dem Multiplikatorsatz keine zyklische). Alle Differenzmengen mit 0 und 1 für n = 2, 3, 4, 5, 7, 8: 2, 4, 2, 10, 12 und 8. |
| Stufe 2 mit Neustarts (1.000 Knoten je Versuch) | Ordnung 11 bei 5 von 5 Zufalls-Seeds nach 46.869 bis 1.000.117 Knoten. Ordnung 13 bei 2 von 5 im Budget von 5.000.000 Knoten und bei 3 von 5 in 15.000.000. Ordnung 16 bei keinem der fünf Zufalls-Seeds. |
| Stufe 3, Multiplikator, feste Reihenfolge (1.000.000 Knoten) | Bei Primzahlen p ist p³ ≡ 1 (mod p² + p + 1), die Bahnen haben höchstens Länge 3: 185 Bahnen bei 23, 291 bei 29. Bei Potenzen sind sie länger (bei 16 bis zu 12, bei 27 bis zu 9). Die Zahl der Bahnen allein erklärt die Knoten nicht: 17 braucht 149.208 Knoten, 19 nur 1.779. Ohne Fund bleiben 23, 29 und 31. Mit der Bahn der 1 vorab findet die feste Reihenfolge 23 nach 559.272 Knoten, 29 und 31 nicht. |
| Stufe 3 mit Neustarts (2.000 Knoten je Versuch) | Ordnung 23 bei 5 von 5 Zufalls-Seeds, ohne Vorwahl nach 3.216 bis 57.146 Knoten, mit Bahn der 1 nach 21.212 bis 88.301. Ordnungen 29 und 31 im Budget der Stufe nicht bei jedem Zufalls-Seed (Tabelle oben). |
| CP-SAT als Gegner | siehe Tabelle unten |
| Formel | Singer-Menge und Koordinatenebene für jede Primzahlpotenz bis 32. |
| Ordnungen 6, 10, 12 | Die Bahnen unter allen Multiplikatoren haben die Größen {1, 42}, {1, 2, 36, 36, 36} und {1, 156}; keine Auswahl hat 7, 11 bzw. 13 Elemente. Also gibt es **keine zyklische Ebene** dieser Ordnungen. Das beantwortet nicht, ob es überhaupt eine gibt: 6 nein (oben), 10 nein (Rechnerbeweis, siehe Grenzen), 12 offen. |
| Ordnung 3 von Hand | Unter x → 3x modulo 13 gibt es vier Kandidaten statt 715 Mengen, und alle vier sind Differenzmengen; insgesamt sind 52 der 715 Mengen Differenzmengen. |
| Kartenspiel Ordnung 7 | Lässt man zwei von 57 Karten weg, gilt für alle 1.596 Wahlen: Die 55 übrigen teilen paarweise genau ein Symbol; 42 Symbole 8-mal, 14 Symbole 7-mal, eines 6-mal; 56 von 1.596 Symbolpaaren stehen auf keiner Karte mehr zusammen; beide fehlenden Karten lassen sich zurückgewinnen. |
| Rechnen modulo 4 | Kein Körper (2·2 = 0): Die Mengen y = m·x + c und x = c decken 16 Punktpaare doppelt oder öfter und 16 nie. |

**CP-SAT** (gespeicherter Lauf vom 2026-11-28, CP-SAT 9.15, 8 Threads, je 3 Zufalls-Seeds zu 60 s; Zeiten hängen am Rechner):

| Fall | gefunden | Median der Funde |
|---|---|---|
| Stufe 2, n = 11 | 3 von 3 | 3,1 s |
| Stufe 2, n = 13 | 2 von 3 | 32,9 s |
| Stufe 2, n = 16 | 0 von 3 | – |
| Stufe 3, n = 23 | 3 von 3 | 5,8 s |
| Stufe 3, n = 23, Bahn der 1 vorab | 3 von 3 | 6,2 s |
| Stufe 3, n = 29 | 2 von 3 | 24,6 s |
| Stufe 3, n = 29, Bahn der 1 vorab | 1 von 3 | 20,8 s |
| Stufe 3, n = 31 | 3 von 3 | 17,3 s |
| Stufe 3, n = 31, Bahn der 1 vorab | 2 von 3 | 33,0 s |
| Gitterform, n = 8 | 0 von 3 | – |

In den gespeicherten Läufen findet CP-SAT auf Stufe 2 die Ordnung 13 in 2 von 3 Läufen und 16 in keinem der drei. Die eigene Suche mit Neustarts findet 13 bei 2 von 5 Zufalls-Seeds im Budget der Stufe und 16 bei keinem der fünf Zufalls-Seeds. Auf Stufe 3 findet CP-SAT 29 und 31 mit und ohne Vorwahl, nicht durchweg in jedem Lauf; die eigene Suche mit Neustarts findet beide ebenfalls, im Budget der Stufe nicht bei jedem Zufalls-Seed (31 mit Bahn der 1 bei den fünf gemessenen Zufalls-Seeds erst im dreifachen Budget). Zeitlimit mit 8 Threads und Knotenbudget eines einzelnen Prozesses sind nicht gleich bemessen, die Trefferzahlen deshalb kein Rangvergleich. Die Gitterform der Ordnung 8 löste CP-SAT in den drei gespeicherten Läufen zu 60 s nicht. **Die Leiter bleibt damit eine Aussage über Vorgaben, nicht über das stärkste denkbare Verfahren.**

Zahlen und Tests: `tests/test_claims.py` rechnet die Zahlen nach oder liest sie aus den gespeicherten Dateien. `tools/pge_make_tabellen.py --check` rechnet den Inhalt von `pge_tabellen.json` neu. Bei CP-SAT prüft `--check` nur die gespeicherten Funde gegen die Definition; Trefferzahlen und Zeiten rechnet es nicht neu.

## Befunde und Korrekturen gegenüber früheren Rechnungen

- **„Der Multiplikator versagt bei 23 und 29“ ist zu stark.** Das galt für die feste Reihenfolge der Bahnen. In Zufallsreihenfolge mit Neustarts (2.000 Knoten je Versuch) findet dieselbe Suche 23 bei 5 von 5 Zufalls-Seeds und 29 bei 2 von 5 im selben Budget.
- **„Zyklisch bis 11“ ist ebenso eine Aussage über die feste Reihenfolge, keine Grenze der Stufe.** Mit Neustarts (1.000 Knoten je Versuch) findet die Differenzmengensuche 13 bei 2 von 5 Zufalls-Seeds im selben Budget.
- **Die Vorwahl der 1 verliert Lösungen in mindestens einem Fall:** Bei n = 4 enthält {3,6,7,12,14} keine Einheit.
- **Ordnung 6 entscheidet die eigene Suche selbst,** in zwei Varianten der Gitterform (374 bzw. 19 und 39 Knoten).

## Ehrliche Grenzen

- **Die Ordnungsgrenzen sind keine Grenzen der Stufen.** Sie sind Ergebnisse der gemessenen Einstellungen: eine Knotengrenze je Versuch und Stufe, drei bzw. fünf Zufalls-Seeds, und die Stufen verschieden weit gemessen (Stufe 1 bis Ordnung 8, Stufe 2 bis 13 und dazu 16, Stufe 3 und 4 bis 32). Die Grenzen je Versuch sind nicht je Stufe gleich gut abgestimmt.
- **„Nicht gefunden“ gilt nur für das genannte Verfahren, seine Reihenfolge, Knotengrenze, Zufalls-Seeds und sein Budget.** Als fertiger Löser ist nur CP-SAT in wenigen Läufen gemessen. Nicht gemessen sind andere Löser, Suchen mit vollständigem Isomorphieausschluss und stärkere eigene Suchkerne; bei Stufe 2 nutzt die eigene Suche Vielfache mit Einheiten nicht aus.
- **Die Trefferzahlen der Neustarts sind grob:** 3 bzw. 5 Zufalls-Seeds je Fall. Gemessen ist eine Knotengrenze je Versuch und Stufe; andere Grenzen sind in der Demo nur im Vorlauf grob durchprobiert, andere Neustartpläne gar nicht. Eine nicht gespeicherte Gegenmessung hat gezeigt: Mit anderen Knotengrenzen je Versuch oder anderen Zufalls-Seeds verschieben sich die Trefferzahlen und auch die größte gefundene Ordnung einer Stufe.
- **Ordnung 10** ist durch einen Rechnerbeweis entschieden (Lam, Thiel und Swiercz 1989, nachgerechnet; Bright u. a., AAAI 2021, arXiv:2012.04715, mit SAT-Zertifikaten für die Suchen). Die Autoren schreiben selbst, dass das kein vollständig formaler Beweis ist. **Ordnung 12** ist offen (Rosa, Tagungsskript 2014). Keines der Verfahren dieser Demo sagt über 10 und 12 mehr als „nicht zyklisch“.
- **„Die Ebene der Ordnung n“ gibt es nicht immer:** Für manche Ordnungen gibt es mehrere verschiedene Ebenen; die App zeigt jeweils die aus der Singer-Menge.
- Singer ist nach Wikipedia („Difference set“) zitiert, der Multiplikatorsatz nach Wikipedia und Miller (Vorabdruck arXiv:2511.10231, dort Satz 5 nach Menon, eine allgemeinere Fassung); die Originalarbeiten sind nicht gelesen.

## Verifikation

- **Einheiten:** je Regel ein Mini-Test von Hand (`tests/test_units.py`; Neustart-Regel und Suche in gegebener Folge in `tests/test_neustart.py`, darunter: mit wachsender Folge dieselben Knoten wie die feste Suche).
- **Orakel** (`tests/test_oracle_projektive_ebene.py`): jede Ebene gegen die Definition und „je zwei Geraden ein Punkt“; GF-Tafeln gegen alle Körperaxiome (bis q = 16); Singer gegen die Differenzenzählung; Differenzmengensuche gegen die Aufzählung bis n = 5; für n ≤ 4 hat jede Differenzmenge genau eine multiplikatorfeste Verschiebung; alle lateinischen Quadrate der Ordnung 3 und 4 aufgezählt und je Ordnung eine Menge von n − 1 paarweise orthogonalen zur affinen Ebene gemacht; Parallelen an allen 840 2-(9,3,1); Ordnung 6 mit einer zweiten, getrennt geschriebenen Suche; bei n = 4 und 5 jedes Paar orthogonaler Quadrate zur ganzen Ebene ergänzt (vollständig, erste Zeile normiert). Koordinatenebenen prüft das Orakel bis q = 16.
- **Eigenschaften:** Vielfache mit Einheiten, Komplement, Streichen jeder Geraden, Umbenennen der Symbole (`tests/test_eigenschaften_projektive_ebene.py`).
- **Gespeicherte Dateien** und Kopien aus der Kramer-Mesner-Demo (`tests/test_tabellen.py`, `tests/test_kopien.py`).

## Tests

Die Suite hat 327 Tests und lief bei der Messung in rund ein bis zwei Minuten. Kein Test hängt an einer Laufzeit oder an CP-SAT.

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

```bash
python tools/pge_make_tabellen.py --check --jobs 3    # alles neu rechnen, rund zwei bis drei Stunden
python tools/pge_make_cpsat.py --check                # gespeicherte CP-SAT-Funde gegen die Definition, ohne OR-Tools
```

Mit `--nur-neustarts` rechnet das erste Werkzeug nur die Läufe mit Neustarts. Der größte Teil der Zeit geht in sie: Auf einem ausgelasteten Rechner brauchten sie mit 3 Prozessen beim Erzeugen rund zwei Stunden, die übrigen Teile mit einem Prozess rund 27 Minuten.

Neue CP-SAT-Zeilen (`pge_make_cpsat.py` ohne `--check`) brauchen OR-Tools; die App und die Tests nicht.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App: Karten und Inzidenzmatrix, fünf Experimente, Grenzen, Formeln |
| `pge_gf.py` | GF(q) mit geprüfter Polynomtabelle |
| `pge_ebene.py` | affine und projektive Ebenen, Prüfungen, Bruck-Ryser |
| `pge_gitter.py`, `pge_matrix.py` | Stufe 1; die Matrixsuche ist eine Kopie aus der Kramer-Mesner-Demo |
| `pge_differenz.py` | Stufe 2 |
| `pge_multiplikator.py` | Stufe 3 |
| `pge_singer.py` | Stufe 4 |
| `pge_neustart.py` | Zufallsreihenfolge mit Neustarts für die Stufen 1 bis 3 |
| `pge_karten.py` | Kartenspiel, Rückgewinnung fehlender Karten |
| `pge_check.py` | Plan-Prüfer (Kopie) |
| `pge_paarsuche.py` | Tabusuche auf den Paarzahlen (Kopie), nur für die gespeicherte Messung |
| `pge_rng.py` | SplitMix64 |
| `pge_evaluation.py`, `pge_visualization.py`, `pge_constants.py`, `pge_presets.py`, `pge_layout.py`, `pge_pdf_export.py` | Auswertung und Verdikte, Abbildungen, Einstellungen, PDF |
| `modul_frisch.py` | lädt geänderte Hilfsmodule neu |
| `pge_tabellen.json`, `pge_cpsat.json` | vorgerechnet mit den eigenen Verfahren bzw. CP-SAT |
| `tools/` | Erzeuger beider Dateien, je mit `--check` |
| `tests/` | Einheiten, Orakel, Eigenschaften, gespeicherte Dateien, Kopien, Claims, Verdikte, Oberfläche |

## Bewusst nicht umgesetzt

- Ebenen, die nicht über Koordinaten entstehen (für manche Ordnungen gibt es mehrere).
- Isomorphieausschluss über die Zweitbrechung hinaus.
- Die Sätze zum Ausschließen im Allgemeinen: [Wann gibt es keinen?](https://github.com/sebastian-hanisch/blockplan-demo).
- Orthogonale lateinische Quadrate, darunter das Paar der Ordnung 10: [orthogonale-quadrate-demo](https://github.com/sebastian-hanisch/orthogonale-quadrate-demo).
- Dieselbe Körperrechnung als Sitzplan: [tischrotation-demo](https://github.com/sebastian-hanisch/tischrotation-demo).

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

Entwickelt und geprüft mit Python 3.14; die Tests in der CI laufen mit Python 3.12.

Gebaut mit Streamlit, Plotly, NumPy und fpdf2.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
