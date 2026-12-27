"""Jede Zahl der README: neu gerechnet, wo es schnell geht, sonst aus den gespeicherten Dateien gelesen. Den Inhalt von
pge_tabellen.json rechnet tools/pge_make_tabellen.py --check neu; bei pge_cpsat.json prüft --check nur die gespeicherten
Funde gegen die Definition. CP-SAT wird hier nie aufgerufen."""
import itertools
import json
from pathlib import Path

import pytest

import pge_check as C
import pge_constants as K
import pge_differenz as D
import pge_evaluation as E
import pge_gf as GF
import pge_karten as Karten
import pge_multiplikator as Mu

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")


def lade(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def tab():
    return lade("pge_tabellen.json")


@pytest.fixture(scope="module")
def cp():
    return lade("pge_cpsat.json")


def hat(*teile):
    for t in teile:
        assert t in README, f"README ohne: {t}"


def zeile(liste, **kriterien):
    return next(z for z in liste if all(z[k] == w for k, w in kriterien.items()))


def test_gitterform_tabelle(tab):
    mit = [zeile(tab["gitter"], n=n, diagonale_fest=True) for n in range(2, 9)]
    assert [z["knoten"] for z in mit[1:6]] == [5, 11, 29, 374, 41]
    assert [z["status"] for z in mit] == ["gefunden"] * 4 + ["unmoeglich", "gefunden", "budget"]
    assert [zeile(tab["gitter"], n=n, diagonale_fest=False)["knoten"] for n in (3, 4, 5, 6, 7)] == [6, 12, 30, 9000, 42]
    assert [z["kandidaten"] for z in mit[1:]] == [5, 17, 89, 529, 3709, 29665]
    assert mit[-1]["budget"] == 300_000
    hat("5, 11, 29 und 41 gesetzten Geraden", "vollständig durchsucht, 374 Knoten", "ohne feste Diagonale 9.000",
        "29.665 Geraden-Kandidaten", "300.000 Knoten")


def test_gitterform_budget_der_festen_reihenfolge(tab):
    """README: bis Ordnung 7 rechnet die feste Reihenfolge mit 10.000.000 Knoten, Ordnung 8 mit 300.000; gesetzt werden bis 7 höchstens 374 bzw. 9.000 Geraden."""
    assert tab["budgets"]["gitter_klein"] == 10_000_000 and tab["budgets"]["gitter8"] == 300_000
    for diagonale, hoechstens in ((True, 374), (False, 9000)):
        zeilen = [zeile(tab["gitter"], n=n, diagonale_fest=diagonale) for n in range(2, 8)]
        assert max(z["knoten"] for z in zeilen) == hoechstens and all(z["budget"] == 10_000_000 for z in zeilen)


def test_ordnung_8_ohne_gruppe_weitere_versuche(tab):
    zw = [z for z in tab["zweige"] if z["n"] == 8]
    assert len(zw) == 4 and all(z["status"] == "budget" and z["budget"] == 100_000 for z in zw)
    ns = zeile(tab["neustarts"], stufe=1, n=8)
    assert [(lauf["status"], lauf["knoten"]) for lauf in ns["laeufe"]] == [("budget", 900_000)] * 3
    assert all(z["status"] == "budget" and z["budget"] == 20_000 for z in tab["paare8"]) and len(tab["paare8"]) == 3
    assert [z["s_min"] for z in tab["paare8"]] == [372, 362, 368]
    hat("4 Zweige zu je 100.000 Knoten", "Zufallsreihenfolge mit Neustarts bei 3 Zufalls-Seeds zu je 900.000 Knoten",
        "3 Läufe der Tabusuche auf den Paarzahlen zu je 20.000 Zügen (kleinstes erreichtes S: 362 bis 372)")


def treffer(tab, stufe, n, mit_eins=False):
    """(Funde im Budget der festen Reihenfolge, Funde im dreifachen Budget, Zufalls-Seeds), aus den Knoten gezählt."""
    z = zeile(tab["neustarts"], stufe=stufe, n=n, mit_eins=mit_eins)
    gesamt = {1: 300_000, 2: 5_000_000, 3: 1_000_000}[stufe]
    funde = [lauf["knoten"] for lauf in z["laeufe"] if lauf["status"] == "gefunden"]
    assert all(k <= 3 * gesamt for k in funde)
    return sum(k <= gesamt for k in funde), len(funde), len(z["laeufe"])


def knoten_spanne(tab, stufe, n, mit_eins=False):
    z = zeile(tab["neustarts"], stufe=stufe, n=n, mit_eins=mit_eins)
    funde = [lauf["knoten"] for lauf in z["laeufe"] if lauf["status"] == "gefunden"]
    return min(funde), max(funde)


def test_neustarts_stufe_1(tab):
    assert all(treffer(tab, 1, n) == (3, 3, 3) for n in (2, 3, 4, 5, 7)) and treffer(tab, 1, 8) == (0, 0, 3)
    assert knoten_spanne(tab, 1, 7) == (752, 10_771) and zeile(tab["gitter"], n=7, diagonale_fest=True)["knoten"] == 41
    hat("bis 7 bei 3 von 3 Zufalls-Seeds, 8 bei keinem der drei Zufalls-Seeds", "8 bei keinem der drei Zufalls-Seeds (900.000 Knoten)",
        "41 gesetzte Geraden, die Neustarts 752 bis 10.771")


def test_neustarts_stufe_2(tab):
    assert all(treffer(tab, 2, n) == (5, 5, 5) for n in (2, 3, 4, 5, 7, 8, 9, 11))
    assert treffer(tab, 2, 13) == (2, 3, 5) and treffer(tab, 2, 16) == (0, 0, 5)
    assert knoten_spanne(tab, 2, 8) == (2_124, 21_827) and zeile(tab["stufe2"], n=8)["knoten"] == 132
    assert knoten_spanne(tab, 2, 11) == (46_869, 1_000_117)
    assert zeile(tab["stufe2"], n=16)["status"] == "budget"
    hat("alle Primzahlpotenzen bis 11 bei 5 von 5; 13 bei 2 von 5; 16 bei keinem der fünf Zufalls-Seeds",
        "13 bei 3 von 5, 16 bei keinem der fünf Zufalls-Seeds (15.000.000 Knoten)",
        "132 gegen 2.124 bis 21.827", "Ordnung 11 bei 5 von 5 Zufalls-Seeds nach 46.869 bis 1.000.117 Knoten",
        "Ordnung 13 bei 2 von 5 im Budget von 5.000.000 Knoten und bei 3 von 5 in 15.000.000. Ordnung 16 bei keinem der fünf "
        "Zufalls-Seeds.",
        "13 und 16 in diesem Budget nicht", "Bei 10, 12, 13 und 16")


def test_neustarts_stufe_3(tab):
    potenzen = sorted(GF.PRIMZAHLPOTENZ)
    assert all(treffer(tab, 3, n) == (5, 5, 5) for n in potenzen if n not in (29, 31))
    assert (treffer(tab, 3, 29), treffer(tab, 3, 31)) == ((2, 5, 5), (1, 2, 5))
    assert (treffer(tab, 3, 29, True), treffer(tab, 3, 31, True)) == ((3, 4, 5), (0, 1, 5))
    assert knoten_spanne(tab, 3, 23) == (3_216, 57_146) and knoten_spanne(tab, 3, 23, True) == (21_212, 88_301)
    assert knoten_spanne(tab, 3, 17) == (135, 2_693)
    hat("ohne Vorwahl: alle bis 27 und 32 bei 5 von 5 (also auch 23); 29 bei 2 von 5; 31 bei 1 von 5. Mit Bahn der 1: 29 bei 3 "
        "von 5, 31 bei keinem der fünf Zufalls-Seeds",
        "ohne Vorwahl: 29 bei 5 von 5, 31 bei 2 von 5. Mit Bahn der 1: 29 bei 4, 31 bei 1",
        "ohne Vorwahl nach 3.216 bis 57.146 Knoten, mit Bahn der 1 nach 21.212 bis 88.301",
        "149.208 Knoten in fester Reihenfolge gegen 135 bis 2.693", "23 bei 5 von 5 Zufalls-Seeds und 29 bei 2 von 5 im selben Budget",
        "Mit Neustarts (1.000 Knoten je Versuch) findet die Differenzmengensuche 13 bei 2 von 5")


def test_ordnet_die_leiter_noch(tab):
    """Die Sätze zur Leiter, aus allen Läufen gezählt: je Stufe die größte Primzahlpotenz mit Fund im Budget der Stufe."""
    potenzen = sorted(GF.PRIMZAHLPOTENZ)

    def gemessen(stufe, n):
        return any(z["stufe"] == stufe and z["n"] == n and not z["mit_eins"] for z in tab["neustarts"])

    def groesste(stufe, bedingung):
        return max(n for n in potenzen if gemessen(stufe, n) and bedingung(treffer(tab, stufe, n)))

    fest2 = max(z["n"] for z in tab["stufe2"] if z["status"] == "gefunden")
    fest3 = [z["n"] for z in tab["stufe3"] if not z["mit_eins"] and z["status"] == "gefunden"]
    assert [groesste(s, lambda t: t[0] >= 1) for s in (1, 2, 3)] == [7, 13, 32]
    assert [groesste(s, lambda t: t[0] == t[2]) for s in (1, 2, 3)] == [7, 11, 32] and fest2 == 11
    assert [n for n in potenzen if treffer(tab, 3, n)[0] == 5] == [n for n in potenzen if n <= 27 or n == 32]
    assert fest3 == [n for n in potenzen if n <= 19 or n in (25, 27, 32)]
    hat("ist 7 auf Stufe 1, 13 auf Stufe 2 und 32 auf Stufe 3", "auf Stufe 1 die 7 und auf Stufe 2 die 11",
        "alle Primzahlpotenzen bis 27 und die 32, in fester Reihenfolge ohne Vorwahl alle bis 19 sowie 25, 27 und 32",
        "31 fand Stufe 3 mit 2.000 Knoten je Versuch im gleichen Budget ohne Vorwahl bei 1 von 5 Zufalls-Seeds")


def test_stufen_sind_so_weit_gemessen_wie_die_readme_sagt(tab):
    """Die Ordnungsgrenzen sind Ergebnisse der gemessenen Einstellungen: Wie weit jede Stufe gemessen ist, aus den Dateien."""
    def gemessen(stufe):
        feste = tab["gitter"] if stufe == 1 else tab[f"stufe{stufe}"]
        return sorted({z["n"] for z in feste} | {z["n"] for z in tab["neustarts"] if z["stufe"] == stufe})

    assert gemessen(1) == list(range(2, 9))
    assert gemessen(2) == list(range(2, 14)) + [16]
    assert max(gemessen(3)) == 32 == max(z["n"] for z in tab["stufe4"])
    satz = "Stufe 1 bis Ordnung 8, Stufe 2 bis 13 und dazu 16, Stufe 3 und 4 bis 32"
    assert README.count(satz) == 2 and satz in (ROOT / "app.py").read_text(encoding="utf-8").replace("\"\n    \"", "")
    hat("**keine Grenzen der Stufen.**", "**Die Ordnungsgrenzen sind keine Grenzen der Stufen.**", "**Gleiche Regeln je Stufe:**",
        "Die Grenzen sind nicht je Stufe gleich gut abgestimmt.")
    assert "Fairer Vergleich" not in README


def test_neustart_einstellungen_in_der_readme(tab):
    b = tab["budgets"]
    assert [b[f"neustart_grenze_{s}"] for s in (1, 2, 3)] == [1_000, 1_000, 2_000] and b["neustart_faktor_mehr"] == 3
    assert (b["gitter8"], b["stufe2"], b["stufe3"]) == (300_000, 5_000_000, 1_000_000)
    hat("(Stufe 1: 300.000, Stufe 2: 5.000.000, Stufe 3: 1.000.000 Knoten)", "(1.000, 1.000 und 2.000)",
        "Zufalls-Seeds 101 bis 103", "3 bzw. 5 Zufalls-Seeds je Fall")


def test_ordnung_6_zweite_brechung(tab):
    z6 = [z for z in tab["zweige"] if z["n"] == 6]
    assert [(z["status"], z["knoten"]) for z in z6] == [("unmoeglich", 19), ("unmoeglich", 39)]
    hat("19 und 39 Knoten")


def test_stufe2_zahlen(tab):
    je = {z["n"]: z for z in tab["stufe2"]}
    assert [je[n]["knoten"] for n in (2, 3, 4, 5, 7, 8, 9, 11)] == [1, 2, 16, 11, 836, 132, 14_014, 1_149_657]
    assert je[6]["status"] == "unmoeglich" and je[6]["knoten"] == 2730
    assert all(je[n]["status"] == "budget" for n in (10, 12, 13)) and tab["budgets"]["stufe2"] == 5_000_000
    zaehlung = {z["n"]: z["anzahl"] for z in tab["zaehlung"]}
    assert [zaehlung[n] for n in (2, 3, 4, 5, 7, 8)] == [2, 4, 2, 10, 12, 8]
    hat("alle Primzahlpotenzen bis 11", "1.149.657 angenommene Zahlen bei n = 11", "5.000.000",
        "keine zyklische Ebene (2.730 Knoten, vollständig)", "2, 4, 2, 10, 12 und 8")


def test_stufe3_zahlen(tab):
    ohne = {z["n"]: z for z in tab["stufe3"] if not z["mit_eins"]}
    mit = {z["n"]: z for z in tab["stufe3"] if z["mit_eins"]}
    potenzen = sorted(GF.PRIMZAHLPOTENZ)
    gefunden = [n for n in potenzen if ohne[n]["status"] == "gefunden"]
    assert gefunden == [2, 3, 4, 5, 7, 8, 9, 11, 13, 16, 17, 19, 25, 27, 32]
    assert [n for n in potenzen if ohne[n]["status"] == "budget"] == [23, 29, 31]
    assert mit[23]["status"] == "gefunden" and mit[23]["knoten"] == 559_272
    assert mit[29]["status"] == mit[31]["status"] == "budget" and mit[4]["status"] == "ohne_fund"
    assert ohne[17]["knoten"] == 149_208 and ohne[19]["knoten"] == 1779 and mit[17]["knoten"] == 6927
    assert (ohne[23]["bahnen"], ohne[29]["bahnen"]) == (185, 291)
    assert all(ohne[n]["status"] == "unmoeglich" for n in (6, 10, 12))
    assert tab["budgets"]["stufe3"] == 1_000_000
    hat("alle Primzahlpotenzen bis 19, dazu 25, 27 und 32", "Ohne Fund bleiben 23, 29 und 31", "559.272 Knoten",
        "17 braucht 149.208 Knoten, 19 nur 1.779", "185 Bahnen bei 23, 291 bei 29", "1.000.000 Knoten")


def test_ordnung_4_ohne_einheit():
    d = [3, 6, 7, 12, 14]
    assert D.ist_differenzmenge(21, d) and all(x % 3 == 0 or x % 7 == 0 for x in d)
    hat("{3,6,7,12,14}")


def test_primzahlordnung_hat_bahnen_hoechstens_drei():
    for p in (23, 29, 31):
        v = p * p + p + 1
        assert pow(p, 3, v) == 1 and max(len(b) for b in Mu.bahnen_unter(v, [p])) == 3
    assert max(len(b) for b in Mu.bahnen_unter(27 * 27 + 27 + 1, [3])) == 9
    assert max(len(b) for b in Mu.bahnen_unter(16 * 16 + 16 + 1, [2])) == 12
    hat("p³ ≡ 1 (mod p² + p + 1)", "bei 16 bis zu 12, bei 27 bis zu 9")


def test_bahnen_bei_6_10_12():
    assert [E.multiplikator_info(n)["groessen"] for n in (6, 10, 12)] == [[1, 42], [1, 2, 36, 36, 36], [1, 156]]
    for n in (6, 10, 12):
        r = E.falle_rechnung(n)
        assert not r["info"]["teilsumme"] and r["alle_abelschen_zyklisch"]
    assert [E.falle_rechnung(n)["bruck_ryser"] for n in (6, 10, 12)] == [True, False, False]
    hat("{1, 42}", "{1, 2, 36, 36, 36}", "{1, 156}")


def test_ordnung_3_vier_kandidaten_und_52_mengen():
    info = E.multiplikator_info(3)
    kandidaten, treffer = E.kandidaten_aufzaehlen(info)
    assert len(kandidaten) == 4 == len(treffer)
    alle = sum(1 for c in itertools.combinations(range(13), 4) if D.ist_differenzmenge(13, list(c)))
    assert alle == 52
    hat("vier Kandidaten statt 715 Mengen", "52 der 715")


def test_formel_alle_primzahlpotenzen_bis_32(tab):
    assert [z["n"] for z in tab["stufe4"]] == sorted(GF.PRIMZAHLPOTENZ) and max(GF.PRIMZAHLPOTENZ) == 32
    for z in tab["stufe4"]:
        v = z["n"] ** 2 + z["n"] + 1
        assert D.ist_differenzmenge(v, z["d"])
    hat("jede Primzahlpotenz bis 32")


def test_kartenspiel_ordnung_7_alle_1596_wahlen():
    _, karten = E.zyklische_ebene(7)
    v = 57
    muster = set()
    for i, j in itertools.combinations(range(v), 2):
        rest = Karten.ohne_karten(karten, (i, j))
        muster.add((tuple(Karten.haeufigkeiten(rest, v).items()), Karten.fehlende_symbolpaare(rest, v)))
        assert Karten.ergaenze_karten(rest, 7) == sorted([karten[i], karten[j]])
    assert muster == {(((6, 1), (7, 14), (8, 42)), 56)}
    assert len(list(itertools.combinations(range(v), 2))) == 1596
    assert 55 * 8 == 6 + 14 * 7 + 42 * 8 and 55 * 28 == 1540 == 1596 - 56
    hat("alle 1.596 Wahlen", "42 Symbole 8-mal, 14 Symbole 7-mal, eines 6-mal", "56 von 1.596 Symbolpaaren")


def paare_von_hand_modulo_4():
    """Die 20 Mengen y = m·x + c und x = c modulo 4, direkt nach der Definition gezählt (anderer Weg als pge_ebene)."""
    mengen = [{(x, (m * x + c) % 4) for x in range(4)} for m in range(4) for c in range(4)] + [{(c, y) for y in range(4)} for c in range(4)]
    punkte = [(x, y) for x in range(4) for y in range(4)]
    anzahl = [sum(1 for s in mengen if a in s and b in s) for a, b in itertools.combinations(punkte, 2)]
    return sum(n > 1 for n in anzahl), sum(n == 0 for n in anzahl)


def test_gf4_modulo():
    r = E.gf_rechnung(4, True)
    assert r["nullteiler"] == (2, 2) and (r["doppelt"], r["nie"]) == paare_von_hand_modulo_4()
    hat(f"{r['doppelt']} Punktpaare doppelt oder öfter und {r['nie']} nie")


def test_cpsat_kopf(cp):
    assert cp["limit_s"] == 60.0 and cp["seeds"] == [0, 1, 2] and cp["loeser"] == "CP-SAT 9.15.6755, 8 Threads"
    assert cp["datum"] == "2026-11-28"
    hat("vom 2026-11-28, CP-SAT 9.15, 8 Threads, je 3 Zufalls-Seeds zu 60 s")


def test_cpsat_fliesstext_wie_gespeichert(cp):
    je = {(z["art"], z["n"], z["mit_eins"]): z["gefunden"] for z in cp["zeilen"]}
    assert je[("stufe2", 13, False)] == 2 and je[("stufe2", 16, False)] == 0 and je[("gitter", 8, False)] == 0
    assert all(0 < je[("stufe3", n, m)] for n in (23, 29, 31) for m in (False, True))
    assert [je[("stufe3", n, m)] < 3 for n, m in ((29, False), (29, True), (31, False), (31, True))] == [True, True, False, True]
    eigene = zeile(cp["zeilen"], art="stufe3", n=31, mit_eins=False)
    assert eigene["gefunden"] == 3
    hat("die Ordnung 13 in 2 von 3 Läufen und 16 in keinem der drei",
        "findet 13 bei 2 von 5 Zufalls-Seeds im Budget der Stufe und 16 bei keinem der fünf Zufalls-Seeds",
        "findet CP-SAT 29 und 31 mit und ohne Vorwahl, nicht durchweg in jedem Lauf",
        "im Budget der Stufe nicht bei jedem Zufalls-Seed (31 mit Bahn der 1 bei den fünf gemessenen Zufalls-Seeds erst im dreifachen Budget)",
        "Die Gitterform der Ordnung 8 löste CP-SAT in den drei gespeicherten Läufen zu 60 s nicht")


def test_cpsat_tabelle_in_der_readme(cp):
    namen = {"stufe2": "Stufe 2", "stufe3": "Stufe 3", "gitter": "Gitterform"}
    for z in cp["zeilen"]:
        name = f"| {namen[z['art']]}, n = {z['n']}{', Bahn der 1 vorab' if z['mit_eins'] else ''} | {z['gefunden']} von {z['laeufe']} |"
        assert name in README, name


def test_leiter_wortlaut_und_ordnungen():
    hat("**Die Leiter ordnet nach Vorgabe, nicht nach Erfolg.**", "Stufe 0 keine Vorgabe · 1 Symmetriebrechung (ohne Lösungsverlust)")
    assert max(K.ORDNUNGEN) == 32 and C.pruefe(7, 3, 1, E.zyklische_ebene(2)[1])
