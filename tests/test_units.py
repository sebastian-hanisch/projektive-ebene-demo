"""Mini-Tests je Einheit, mit Handrechnung."""
import itertools

import pytest

import pge_check as C
import pge_differenz as D
import pge_ebene as E
import pge_gf as GF
import pge_gitter as G
import pge_karten as K
import pge_matrix as M
import pge_multiplikator as Mu
import pge_singer as S

D13 = [0, 1, 3, 9]


# ---------------------------------------------------------------- GF(q)


def test_gf4_von_hand():
    """Elemente 0, 1, a = 2, a + 1 = 3 mit a² = a + 1."""
    add, mal = GF.tafeln(4)
    assert mal[2][2] == 3 and mal[2][3] == 1 and mal[3][3] == 2
    assert add[2][3] == 1 and add[2][2] == 0
    assert GF.koerperfehler(add, mal) == ""


def test_potenzen_und_primitiv_gf8():
    pot = GF.potenzen(2, (1, 1, 0))                                   # x³ = x + 1
    assert pot[:4] == [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0)] and len(pot) == 7
    assert GF.ist_primitiv(2, (1, 1, 0))
    assert not GF.ist_primitiv(2, (1, 0, 0))                          # x³ = 1: Ordnung 3
    assert GF.ist_primitiv(3, (1, 1))                                 # x² = x + 1 über GF(3): Ordnung 8
    assert not GF.ist_primitiv(3, (2, 0))                             # x² = −1: Ordnung 4


def test_modulo_4_ist_kein_koerper():
    add, mal = GF.modulo_tafeln(4)
    assert mal[2][2] == 0 and GF.nullteiler(mal) == (2, 2)
    assert "Inverses" in GF.koerperfehler(add, mal)
    assert GF.nullteiler(GF.modulo_tafeln(5)[1]) is None


def test_addiere_ziffernweise():
    # in Basis 3: 5 = (2, 1) und 7 = (1, 2); ziffernweise modulo 3 ergibt (0, 0)
    assert GF.addiere(5, 7, 3, 2) == 0 and GF.addiere(4, 4, 3, 2) == 2 + 2 * 3


def test_suche_polynom_liefert_das_erste():
    assert GF.suche_polynom(2, 3) == (1, 0, 1) and GF.suche_polynom(3, 2) == (1, 1)


def test_polynom_der_tabelle_wird_geprueft(monkeypatch):
    monkeypatch.setitem(GF.POLYNOME, (2, 3), (1, 0, 0))
    with pytest.raises(AssertionError):
        GF.polynom(2, 3)


# ---------------------------------------------------------------- Ebenen


def test_koordinatenebene_ordnung_3():
    punkte, geraden = E.koordinaten_ebene(3)
    assert len(punkte) == len(geraden) == 13 and all(len(g) == 4 for g in geraden)
    assert C.pruefe(13, 4, 1, geraden) and E.je_zwei_geraden_ein_punkt(geraden)


def test_affin_und_zurueck_ordnung_3():
    _, geraden = E.koordinaten_ebene(3)
    affin = E.affin_aus_projektiv(geraden, 0)
    assert len(affin) == 12 and C.pruefe(9, 3, 1, affin)
    klassen = E.parallelklassen(affin)
    assert len(klassen) == 4 and all(len(k) == 3 for k in klassen)
    projektiv = E.ergaenze_projektiv(3, affin)
    assert len(projektiv) == 13 and C.pruefe(13, 4, 1, projektiv)


def test_affine_geraden_gf4_gegen_modulo_4():
    add, mal = GF.tafeln(4)
    assert C.pruefe(16, 4, 1, E.affine_geraden(add, mal))
    doppelt, nie = E.paardeckung(16, E.affine_geraden(*GF.modulo_tafeln(4)))
    assert doppelt > 0 and nie > 0


def test_paardeckung_zaehlt_doppelte_und_fehlende_paare():
    assert E.paardeckung(3, [[0, 1], [0, 1]]) == (1, 2)
    assert E.paardeckung(3, [[0, 1, 2]]) == (0, 0)


def test_bruck_ryser():
    assert [n for n in range(2, 23) if E.bruck_ryser_schliesst_aus(n)] == [6, 14, 21, 22]
    assert not E.bruck_ryser_schliesst_aus(10) and not E.bruck_ryser_schliesst_aus(12)


def test_auch_ohne_koerper_koennen_die_geraden_eine_ebene_geben():
    """Gegenbeispiel zur Umkehrung: Addition von GF(9), dazu m∘x = m·x für Quadrate m, sonst m·x³. Nicht kommutativ, also kein
    Körper, und doch bilden die 90 Geraden eine affine Ebene der Ordnung 9."""
    add, mal = GF.tafeln(9)
    quadrate = {mal[a][a] for a in range(1, 9)}
    fast = [[0 if not a or not b else mal[a][b if a in quadrate else mal[mal[b][b]][b]] for b in range(9)] for a in range(9)]
    assert GF.koerperfehler(add, fast) == "nicht kommutativ"
    geraden = E.affine_geraden(add, fast)
    assert len(geraden) == 90 and C.pruefe(81, 9, 1, geraden)


def test_kartenspiel_umgekehrt_reicht_ein_gemeinsames_symbol_nicht():
    """Gleich große Karten, je zwei mit genau einem gemeinsamen Symbol, und trotzdem keine projektive Ebene."""
    karten = [[0, 1, 2], [0, 3, 4], [0, 5, 6]]
    assert K.gemeinsame_symbole(karten) == [1] and not C.pruefe(7, 3, 1, karten)
    assert K.fehlende_symbolpaare(karten, 7) > 0


# ---------------------------------------------------------------- Differenzmengen


def test_differenzmenge_von_13_und_ihre_verschiebungen():
    assert D.ist_differenzmenge(13, D13) and not D.ist_differenzmenge(13, [0, 1, 2, 9])
    v = D.verschiebungen(13, D13)
    assert len(v) == 13 and v[1] == [1, 2, 4, 10] and C.pruefe(13, 4, 1, v)


def test_drehe():
    assert D.drehe(0b0001, 3, 5) == 0b01000 and D.drehe(0b10000, 1, 5) == 0b00001 and D.drehe(0b11, 0, 5) == 0b11


def test_verboten_nach_samt_mittelpunktfall():
    v, d = 13, [0, 4]
    benutzt = (1 << 4) | (1 << 9)
    maske = D.verboten_nach(d, benutzt, v)
    assert maske >> 2 & 1           # 2 liegt in der Mitte: 2 − 0 = 4 − 2
    assert maske >> 8 & 1           # 8 − 4 = 4 ist schon benutzt
    assert maske >> 0 & 1           # d selbst ist Mittelpunkt von (0, 0)
    for y in range(v):
        neu = [(y - a) % v for a in d] + [(a - y) % v for a in d]
        doppelt = len(set(neu)) != len(neu) or bool(set(neu) & {4, 9}) or y in d
        assert bool(maske >> y & 1) == doppelt, y


def test_dm_suche_zaehlt_vier_mengen_mit_0_und_1_bei_13():
    e = D.dm_suche(13, 4, 1000, alle=True)
    assert e["anzahl"] == 4 and e["status"] == "gefunden"
    assert D.dm_suche(13, 4, 1000)["knoten"] == 2


def test_dm_suche_budget_und_unmoeglich():
    assert D.dm_suche(57, 8, 5)["status"] == "budget"
    e = D.dm_suche(43, 7, 10 ** 6)
    assert e["status"] == "unmoeglich" and e["knoten"] == 2730


def test_dm_suche_spur():
    spur = []
    D.dm_suche(13, 4, 100, spur=spur)
    assert spur[-1] == (0, 1, 3, 9)


# ---------------------------------------------------------------- Multiplikator


def test_primteiler_und_multiplikatoren():
    assert Mu.primteiler(12) == [2, 3] and Mu.primteiler(25) == [5] and Mu.primteiler(1) == []
    assert Mu.multiplikatoren(6) == [2, 3]


def test_bahnen_bei_13_und_43():
    assert Mu.bahnen_unter(13, [3]) == [[0], [1, 3, 9], [2, 5, 6], [4, 10, 12], [7, 8, 11]]
    assert [len(b) for b in Mu.bahnen_unter(43, [2, 3])] == [1, 42]


def test_teilsumme():
    assert Mu.teilsumme_moeglich([1, 3, 3], 4) and not Mu.teilsumme_moeglich([1, 42], 7)
    assert not Mu.teilsumme_moeglich([2, 2], 3)


def test_neue_differenzen():
    assert Mu.neue_differenzen([0], [1, 3, 9], set(), 13) == {1, 12, 3, 10, 9, 4, 2, 11, 8, 5, 6, 7}
    assert Mu.neue_differenzen([0, 1], [2], {1, 12}, 13) is None


def test_waehle_bahnen_13_und_mit_eins():
    bahnen = Mu.bahnen_unter(13, [3])
    e = Mu.waehle_bahnen(13, 4, bahnen, 100)
    assert e["status"] == "gefunden" and D.ist_differenzmenge(13, e["d"]) and e["knoten"] == 2
    m = Mu.waehle_bahnen(13, 4, bahnen, 100, mit_eins=True)
    assert m["status"] == "gefunden" and 1 in m["d"]
    assert Mu.waehle_bahnen(13, 4, bahnen, 1)["status"] == "budget"


def test_ordnung_4_hat_eine_differenzmenge_ohne_einheit():
    """{3,6,7,12,14} modulo 21 ist eine Differenzmenge ohne Element, das zu 21 teilerfremd ist: Die Bahn der 1 unter x -> 2x
    hat 6 Elemente und passt nicht in D. Deshalb kann die Vorwahl der 1 hier nichts finden."""
    d = [3, 6, 7, 12, 14]
    assert D.ist_differenzmenge(21, d) and all(x % 3 == 0 or x % 7 == 0 for x in d)
    assert [len(b) for b in Mu.bahnen_unter(21, [2]) if 1 in b] == [6]
    e = Mu.multiplikator_suche(4, 100, mit_eins=True)
    assert e["status"] == "ohne_fund" and e["knoten"] == 0
    assert Mu.multiplikator_suche(4, 100)["status"] == "gefunden"


def test_mit_eins_meldet_nie_unmoeglich():
    # nur Bahn der 1 und die Bahn {0}: nichts passt, das ist kein Beweis
    e = Mu.waehle_bahnen(13, 4, [[0], [1, 3, 9]], 10, mit_eins=True)
    assert e["status"] == "gefunden"
    e = Mu.waehle_bahnen(13, 4, [[1, 3, 9]], 10, mit_eins=True)
    assert e["status"] == "ohne_fund"
    assert Mu.waehle_bahnen(13, 4, [[1, 3, 9]], 10)["status"] == "unmoeglich"


# ---------------------------------------------------------------- Singer


def test_spur_und_singer_von_hand():
    pot = GF.potenzen(2, (1, 1, 0))
    assert [i for i in range(7) if S.spur_ist_null(i, pot, 2, 2)] == [1, 2, 4]
    pot = GF.potenzen(3, (2, 1, 0))                                   # x³ = x + 2
    assert [i for i in range(13) if S.spur_ist_null(i, pot, 3, 3)] == D13


def test_singer_mit_tabellenpolynom():
    assert S.singer(2) == [3, 5, 6] and D.ist_differenzmenge(13, S.singer(3))


# ---------------------------------------------------------------- Matrixsuche und Gitterform


def test_matrix_loesen_kleinstfall():
    spalten = [(0, ((0, 1),)), (1, ((1, 1),)), (2, ((0, 1), (1, 1)))]
    status, wahl, knoten = M.matrix_loesen(spalten, [1, 1], 10)
    assert status == "gefunden" and knoten >= 1
    assert M.matrix_loesen(spalten, [0, 0], 10) == ("gefunden", [], 0)
    assert M.matrix_loesen(spalten, [1, 1], 0)[0] == "budget"


def test_herleitung_parallelen():
    assert [G.herleitung_parallelen(n) for n in (3, 4, 7)] == [(4, 1), (5, 1), (8, 1)]


def test_punktpaare_und_gitter_kandidaten_n3():
    assert len(G.punktpaare(3)) == 18
    spalten, bedarf = G.gitter_kandidaten(3)
    assert len(spalten) == 5 and len(bedarf) == 18 and sum(bedarf) == 15
    voll, b2 = G.gitter_kandidaten(3, diagonale_fest=False)
    assert len(voll) == 6 and sum(b2) == 18


def test_spalte_zu_deckt_k_ueber_2_paare():
    nummer = G.punktpaare(4)
    assert len(G.spalte_zu((1, 0, 3, 2), nummer)) == 6


def test_plan_aus_permutationen_n2():
    plan = G.plan_aus_permutationen(2, [(0, 1), (1, 0)])
    assert C.pruefe(4, 2, 1, plan)


def test_gitter_suche_n3_und_zu_grosses_n():
    e = G.gitter_suche(3, 100)
    assert e["status"] == "gefunden" and e["knoten"] == 5 and C.pruefe(9, 3, 1, e["plan"])
    with pytest.raises(ValueError):
        G.gitter_suche(10, 10)


def test_zykeltyp_und_vertreter():
    assert G.zykeltyp((0, 2, 1, 4, 5, 3), ohne=(0,)) == (3, 2)
    assert [G.zykeltyp(s, ohne=(0,)) for s in G.zweite_gerade_vertreter(3)] == [(2,)]
    assert sorted(G.zykeltyp(s, ohne=(0,)) for s in G.zweite_gerade_vertreter(8)) == [(3, 2, 2), (4, 3), (5, 2), (7,)]


@pytest.mark.parametrize("n", [3, 4, 5, 7])
def test_durch_den_ursprung_gehen_n_minus_2_weitere_permutationen(n):
    """Nicht „der“ Block durch (0,0): außer Zeile, Spalte und Diagonale sind es n − 2."""
    permutationen = G.gitter_suche(n, 10 ** 6)["permutationen"]
    weitere = [s for s in permutationen if s[0] == 0 and tuple(s) != tuple(range(n))]
    assert len(weitere) == n - 2
    assert all(all(s[x] != x for x in range(1, n)) for s in weitere)


def test_gitter_suche_mit_nicht_passender_vorab_permutation():
    assert G.gitter_suche(3, 10, vorab=((0, 1, 2),))["status"] == "unmoeglich"


# ---------------------------------------------------------------- Karten


def test_karten_von_hand_fano():
    karten = D.verschiebungen(7, [1, 2, 4])
    assert K.gemeinsame_symbole(karten) == [1]
    assert K.haeufigkeiten(karten, 7) == {3: 7} and K.fehlende_symbolpaare(karten, 7) == 0
    rest = K.ohne_karten(karten, (0,))
    assert K.ergaenze_karten(rest, 2) == [karten[0]]
    assert K.ergaenze_karten(karten, 2) == []
    with pytest.raises(ValueError):
        K.ergaenze_karten(karten[:4], 2)


def test_karten_ordnung_7_zwei_fehlen():
    karten = D.verschiebungen(57, [0, 1, 5, 7, 17, 35, 38, 49])
    rest = K.ohne_karten(karten, (55, 56))
    assert len(rest) == 55 and K.gemeinsame_symbole(rest) == [1]
    assert K.haeufigkeiten(rest, 57) == {6: 1, 7: 14, 8: 42}
    assert K.fehlende_symbolpaare(rest, 57) == 56 == 2 * 28
    assert K.ergaenze_karten(rest, 7) == sorted([karten[55], karten[56]])


@pytest.mark.parametrize("a, b", list(itertools.combinations(range(7), 2))[:6])
def test_karten_ordnung_2_zwei_fehlen(a, b):
    karten = D.verschiebungen(7, [1, 2, 4])
    assert K.ergaenze_karten(K.ohne_karten(karten, (a, b)), 2) == sorted([karten[a], karten[b]])
