"""Verdikte als reine Funktionen: jeder Zweig an handgesetzten Werten."""
import pge_evaluation as ev


def _nz(stufe, n, laeufe, mit_eins=False, grenze=1_000, gleich=10, mehr=30):
    """Eine Zeile mit Neustarts; laeufe = [(Status, Versuch), …] je Zufalls-Seed."""
    return dict(stufe=stufe, n=n, mit_eins=mit_eins, grenze=grenze, versuche_gleich=gleich, versuche_mehr=mehr,
                laeufe=[dict(seed=i + 1, status=s, versuch=v, knoten=v * grenze) for i, (s, v) in enumerate(laeufe)])


NEU = [_nz(3, 23, [("gefunden", 4), ("gefunden", 20), ("budget", 30)]), _nz(3, 23, [("gefunden", 1)] * 3, mit_eins=True),
       _nz(3, 29, [("budget", 30)] * 3), _nz(3, 29, [("budget", 30)] * 3, mit_eins=True), _nz(2, 13, [("gefunden", 11)] * 3),
       _nz(3, 17, [("gefunden", 2)] * 3), _nz(3, 4, [("ohne_fund", 1)] * 3, mit_eins=True)]

TAB = dict(
    budgets=dict(stufe3=1_000_000, stufe2=5_000_000, neustart_faktor_mehr=3),
    neustarts=NEU,
    gitter=[dict(n=7, diagonale_fest=True, status="gefunden", knoten=41, budget=10), dict(n=8, diagonale_fest=True, status="budget", knoten=3, budget=3)],
    stufe2=[dict(n=8, status="gefunden", knoten=132), dict(n=13, status="budget", knoten=5_000_000)],
    stufe3=[dict(n=23, mit_eins=False, status="budget", knoten=1_000_000), dict(n=23, mit_eins=True, status="gefunden", knoten=559_272),
            dict(n=29, mit_eins=False, status="budget", knoten=1_000_000), dict(n=29, mit_eins=True, status="budget", knoten=1_000_000),
            dict(n=17, mit_eins=False, status="gefunden", knoten=149_208), dict(n=3, mit_eins=False, status="gefunden", knoten=2)],
)
CPSAT = dict(limit_s=60.0, zeilen=[
    dict(art="stufe3", n=23, mit_eins=False, gefunden=3, laeufe=3), dict(art="stufe3", n=23, mit_eins=True, gefunden=3, laeufe=3),
    dict(art="stufe3", n=29, mit_eins=False, gefunden=0, laeufe=3), dict(art="stufe3", n=29, mit_eins=True, gefunden=0, laeufe=3)])


def _e(n, stufe, status, knoten=10, **mehr):
    return dict(n=n, stufe=stufe, status=status, knoten=knoten, budget=1000, geprueft=status == "gefunden", **mehr)


def test_leiter_gefunden_ohne_effekt_bei_kleinen_ordnungen():
    art, text = ev.verdict_leiter(_e(5, 2, "gefunden", 11), TAB)
    assert art == "info" and "keinen sichtbaren Unterschied" in text and "11" in text
    assert "Ohne die Vorwahl der 1" in text and "in fester Reihenfolge" in text


def test_leiter_gefunden_mit_effekt_und_formel():
    art, text = ev.verdict_leiter(_e(7, 1, "gefunden", 41), TAB)
    assert art == "success" and "in fester Reihenfolge nach 41 Knoten (gesetzte Geraden)" in text
    art, text = ev.verdict_leiter(_e(8, 4, "gefunden", 0), TAB)
    assert art == "success" and "ohne Suche" in text and "GF(8)" in text


def test_leiter_ungeprueft_ist_ein_fehler():
    e = _e(7, 1, "gefunden")
    e["geprueft"] = False
    assert ev.verdict_leiter(e, TAB)[0] == "error"


def test_leiter_unmoeglich_gitter_beweist_nichtexistenz_zyklisch_nicht():
    art, text = ev.verdict_leiter(_e(6, 1, "unmoeglich", 374), TAB)
    assert art == "warning" and "Es gibt keine Ebene der Ordnung 6" in text and "374" in text
    art, text = ev.verdict_leiter(_e(6, 2, "unmoeglich", 2730), TAB)
    assert art == "warning" and "Keine zyklische Ebene" in text and "sagt nichts darüber" in text and "2.730" in text
    art, text = ev.verdict_leiter(_e(10, 3, "unmoeglich", 0, grund="teilsumme"), TAB)
    assert "Keine Auswahl ganzer Bahnen" in text and "Es gibt keine Ebene" not in text


def test_leiter_budget_nennt_die_naechste_stufe_nur_wenn_sie_findet():
    art, text = ev.verdict_leiter(_e(8, 1, "budget"), TAB)
    assert art == "info" and "**Dieser Lauf entscheidet nichts:**" in text and "in fester Reihenfolge aufgebraucht" in text
    assert "findet Stufe 2: zyklische Gruppe diese Ordnung in fester Reihenfolge." in text
    art, text = ev.verdict_leiter(_e(29, 3, "budget"), dict(TAB, stufe2=[]))
    assert "Stufe 4: Formel (Singer, Koordinaten) diese Ordnung ohne Suche." in text


def test_leiter_budget_nennt_reihenfolge_und_budget_der_neustarts():
    text = ev.verdict_leiter(_e(23, 3, "budget"), TAB)[1]
    assert "Zufallsreihenfolge mit Neustarts (1.000 Knoten je Versuch)" in text
    assert "bei 1 von 3 Zufalls-Seeds in höchstens 10.000 Knoten und bei 2 von 3 in höchstens 30.000" in text
    assert ev.NUR_EINSTELLUNG in text
    text = ev.verdict_leiter(_e(29, 3, "budget"), TAB)[1]
    assert "bei keinem der drei Zufalls-Seeds, auch nicht in 30.000 Knoten je Zufalls-Seed" in text
    assert ev.NUR_EINSTELLUNG in text


def test_leiter_ueberschrift_nennt_den_lauf_nicht_die_existenz():
    """n = 8: es gibt eine Ebene; n = 10: es gibt keine. In beiden Fällen darf das Verdikt nicht „Offen“ heißen."""
    stufe3 = [dict(n=10, mit_eins=False, status="unmoeglich", knoten=0)]
    for e, tab in ((_e(8, 1, "budget"), TAB), (_e(10, 2, "budget"), dict(TAB, stufe2=[], stufe3=stufe3)),
                   (_e(29, 3, "ohne_fund", mit_eins=True), TAB)):
        art, text = ev.verdict_leiter(e, tab)
        assert art == "info" and text.startswith("**Dieser Lauf entscheidet nichts:**") and "Offen" not in text


def test_leiter_mit_den_gespeicherten_tabellen_fuer_8_und_10():
    tab = ev.lade("pge_tabellen.json")
    for n, stufe in ((8, 1), (10, 2)):
        e = ev.leiter(n, stufe, 1_000)
        assert e["status"] == "budget"
        text = ev.verdict_leiter(e, tab)[1]
        assert text.startswith("**Dieser Lauf entscheidet nichts:**") and "Offen" not in text
    assert "überhaupt nicht" in ev.verdict_leiter(ev.leiter(10, 2, 1_000), tab)[1]


def test_einstellungssatz_nur_wenn_nicht_jeder_seed_findet():
    assert ev.NUR_EINSTELLUNG in ev.neustart_multiplikator_satz(29, TAB)
    alle = _nz(3, 17, [("gefunden", 2)] * 3)
    assert not ev.nicht_jeder_seed(alle)
    assert ev.NUR_EINSTELLUNG not in ev.neustart_satz(3, 17, False, TAB)
    erst_im_groesseren = _nz(3, 31, [("gefunden", 20)] + [("budget", 30)] * 2, mit_eins=True)
    assert ev.treffer_satz(erst_im_groesseren) == ("bei keinem der drei Zufalls-Seeds in höchstens 10.000 Knoten und bei 1 von "
                                                  "3 in höchstens 30.000")


def test_leiter_nennt_neustarts_der_hoeheren_stufe_wenn_nur_sie_findet():
    tab = dict(TAB, gitter=[], stufe2=[], stufe3=[], neustarts=[_nz(2, 13, [("gefunden", 11)] * 3)])
    ziel = ev.naechste_stufe_mit_fund(13, 1, tab)
    assert ziel[0] == 2 and ziel[1].startswith("mit Zufallsreihenfolge und Neustarts (1.000 Knoten je Versuch) bei keinem der "
                                              "drei Zufalls-Seeds in höchstens 10.000")


def test_leiter_budget_ohne_zyklische_ebene_sagt_es_statt_offen_zu_lassen():
    stufe3 = [dict(n=n, mit_eins=False, status="unmoeglich", knoten=0) for n in (10, 12)]
    tab = dict(TAB, stufe2=[], stufe3=stufe3)
    for n in (10, 12):
        text = ev.verdict_leiter(_e(n, 2, "budget"), tab)[1]
        assert "Stufe 3 zeigt für diese Ordnung, dass es keine zyklische Ebene gibt." in text
        assert "höheren Stufen" not in text
        assert ("überhaupt nicht" in text) == (n == 10)


def test_leiter_budget_ohne_hoehere_stufe():
    tab = dict(budgets=TAB["budgets"], gitter=[], stufe2=[dict(n=14, status="budget", knoten=5)], stufe3=[])
    text = ev.verdict_leiter(_e(14, 2, "budget"), tab)[1]
    assert "Für die höheren Stufen ist für diese Ordnung auch kein Fund gespeichert" in text
    assert "nur etwas über die gemessenen Einstellungen" in text


def test_leiter_ohne_fund_ist_kein_beweis():
    art, text = ev.verdict_leiter(_e(29, 3, "ohne_fund", mit_eins=True), TAB)
    assert art == "info" and "kein Beweis" in text
    text = ev.verdict_leiter(_e(4, 3, "ohne_fund", mit_eins=True), TAB)[1]
    assert "Der Baum ist damit ganz durchsucht" in text


def test_neustart_treffer_trennt_gleiches_und_vergroessertes_budget():
    zeile = _nz(3, 23, [("gefunden", 10), ("gefunden", 11), ("budget", 30)])
    assert ev.neustart_treffer(zeile) == (1, 2, 3) and ev.neustart_budgets(zeile) == (10_000, 30_000)
    assert ev.neustart_zelle(zeile, 0) == "1 von 3 Zufalls-Seeds" and ev.neustart_zelle(zeile, 1) == "2 von 3 Zufalls-Seeds"
    assert ev.neustart_zelle(None, 0) == "–"


def test_messung_zeilen_trennt_die_bahn_der_eins():
    zeilen = ev.messung_zeilen(23, TAB)
    namen = [z["Stufe"] for z in zeilen]
    assert namen == ["Stufe 1: Gitterform (ohne Gruppe)", "Stufe 2: zyklische Gruppe", "Stufe 3: dazu Multiplikator",
                     "Stufe 3: dazu Multiplikator, Bahn der 1 vorab", "Stufe 4: Formel (Singer, Koordinaten)"]
    assert zeilen[0]["Feste Reihenfolge"] == "nicht gerechnet" and zeilen[2]["Feste Reihenfolge"] == "Budget aufgebraucht"
    assert zeilen[2]["Neustarts, gleiches Budget"] == "1 von 3 Zufalls-Seeds"
    assert zeilen[2]["Neustarts, 3-faches Budget"] == "2 von 3 Zufalls-Seeds"
    assert zeilen[3]["Knoten"] == "559.272" and zeilen[3]["Neustarts, gleiches Budget"] == "3 von 3 Zufalls-Seeds"
    assert zeilen[4]["Feste Reihenfolge"] == "gefunden"
    assert ev.messung_zeilen(6, dict(TAB, gitter=[], stufe2=[], stufe3=[]))[-1]["Feste Reihenfolge"] == "keine Formel"


def test_messung_je_stufe_zaehlt_bahn_der_eins():
    je = ev.messung_je_stufe(23, TAB)
    assert je[3] == ("gefunden", 559_272, "nur mit vorab gewählter Bahn der 1") and je[4][0] == "gefunden"
    assert ev.messung_je_stufe(29, TAB)[3][0] == "budget"


def test_karten_vollstaendig_und_mit_fehlenden():
    art, text = ev.verdict_karten(dict(n=7, v=57, rest=list(range(57)), weg=[], gemeinsam=[1], haeufig={8: 57}, fehlend=0, zurueck_ok=True))
    assert art == "success" and "**Vollständig:**" in text and "8 Karten" in text
    e = dict(n=7, v=57, rest=list(range(55)), weg=[55, 56], gemeinsam=[1], haeufig={6: 1, 7: 14, 8: 42}, fehlend=56, zurueck_ok=True)
    art, text = ev.verdict_karten(e)
    assert art == "success" and "55 übrigen" in text and "ein Symbol 6-mal" in text and "14 Symbole 7-mal" in text
    assert "56 Symbolpaare" in text and "beide fehlenden Karten" in text
    e1 = dict(e, weg=[56], rest=list(range(56)), haeufig={7: 8, 8: 49}, fehlend=28)
    assert "die fehlende Karte eindeutig" in ev.verdict_karten(e1)[1]
    assert ev.verdict_karten(dict(e, zurueck_ok=False))[0] == "error"
    assert ev.verdict_karten(dict(e, gemeinsam=[0, 1]))[0] == "error"


def test_gf_verdikte():
    r = dict(q=4, modulo=True, primzahl=False, nullteiler=(2, 2), doppelt=6, nie=12, koerper=False, plan_ok=False)
    art, text = ev.verdict_gf(r)
    assert art == "warning" and "2·2 = 0" in text and "6 Punktpaare doppelt" in text and "12 nie" in text and "20 Mengen" in text
    art, text = ev.verdict_gf(dict(r, q=7, primzahl=True))
    assert art == "info" and "ändert nichts" in text
    art, text = ev.verdict_gf(dict(r, modulo=False, koerper=True, plan_ok=True))
    assert art == "success" and "primitiven Polynom" in text
    assert ev.verdict_gf(dict(r, modulo=False, q=5, primzahl=True, koerper=True, plan_ok=True))[1].count("modulo p") == 1
    assert ev.verdict_gf(dict(r, modulo=False))[0] == "error"


def _info(n, groessen, teilsumme, bahnen=None):
    return dict(n=n, v=n * n + n + 1, k=n + 1, faktoren=[2], bahnen=bahnen or [[0]] * len(groessen), groessen=groessen,
                teilsumme=teilsumme)


def test_multiplikator_verdikte():
    art, text = ev.verdict_multiplikator(_info(6, [1, 42], False), None, None,
                                         dict(TAB, stufe3=[dict(n=6, mit_eins=False, status="unmoeglich", knoten=0)]), CPSAT)
    assert art == "warning" and "Keine zyklische Ebene der Ordnung 6" in text
    art, text = ev.verdict_multiplikator(_info(3, [1, 3, 3, 3, 3], True), [[0]] * 4, [[0]] * 4, TAB, CPSAT)
    assert art == "success" and "**4 Kandidaten**" in text and "alle gehen" in text
    art, text = ev.verdict_multiplikator(_info(17, [1, 3], True), None, None, TAB, CPSAT)
    assert art == "success" and "in fester Reihenfolge nach 149.208" in text and "Zufallsreihenfolge mit Neustarts" in text
    art, text = ev.verdict_multiplikator(_info(23, [1, 3], True), None, None, TAB, CPSAT)
    assert art == "info" and "In fester Reihenfolge der Bahnen nichts" in text and "559.272" in text
    assert "ohne Vorwahl: Fund bei 1 von 3 Zufalls-Seeds" in text and "Mit Bahn der 1: Fund bei 3 von 3" in text
    assert "ohne Vorwahl in 3 von 3" in text and "Formel" in text
    art, text = ev.verdict_multiplikator(_info(29, [1, 3], True), None, None, TAB, CPSAT)
    assert "Auch mit vorab gewählter Bahn der 1 findet die feste Reihenfolge in diesem Budget nichts" in text
    assert "ebenfalls nichts" in text
    assert "ohne Vorwahl: Fund bei keinem der drei Zufalls-Seeds" in text and ev.NUR_EINSTELLUNG in text


def test_gegner8_text_nennt_funde_nur_wenn_es_welche_gibt():
    tab = dict(zweige=[dict(n=8, status="budget", budget=100_000)] * 4, neustarts=[_nz(1, 8, [("budget", 30)] * 5)],
               paare8=[dict(status="budget", budget=20_000)] * 3)
    text = ev.gegner8_text(tab)
    assert "alle ohne Fund" in text and "4 Zweigen" in text and "3 Läufe der Tabusuche" in text and "Gefunden hat" not in text
    assert "keine Grenze der Stufe 1" in text
    assert "5 Zufalls-Seeds zu je höchstens 30.000 Knoten (1.000 je Versuch)" in text
    tab["paare8"] = [dict(status="gefunden", budget=20_000)]
    text = ev.gegner8_text(tab)
    assert "Gefunden hat: die Paarzahlsuche." in text and "ohne Fund" not in text
    tab["neustarts"] = [_nz(1, 8, [("gefunden", 3)] + [("budget", 30)] * 4)]
    assert "Gefunden hat: die Neustarts, die Paarzahlsuche." in ev.gegner8_text(tab)


def test_falle_verdikte():
    art, text = ev.verdict_falle(6, dict(status="unmoeglich", knoten=374))
    assert art == "warning" and "nicht als Begründung" in text and "374" in text
    assert ev.verdict_falle(6, dict(status="gefunden", knoten=1))[0] == "error"
    art, text = ev.verdict_falle(10)
    assert art == "warning" and "Rechnerbeweis" in text and "kein vollständig formaler Beweis" in text
    art, text = ev.verdict_falle(12)
    assert art == "info" and "Niemand weiß es" in text and "2014" in text
