"""Zufallsreihenfolge mit Neustarts: je Einheit ein Mini-Test (Neustart-Regel, Suche in gegebener Folge, ein Versuch je Stufe)."""
import pytest

import pge_check as C
import pge_differenz as D
import pge_gitter as G
import pge_matrix as M
import pge_neustart as NS
from pge_rng import SplitMix64


def test_gemischt_laesst_das_original_stehen_und_ist_je_seed_gleich():
    liste = list(range(20))
    a, b = NS.gemischt(liste, SplitMix64(1)), NS.gemischt(liste, SplitMix64(1))
    assert liste == list(range(20)) and a == b and sorted(a) == liste and a != liste
    assert NS.gemischt(liste, SplitMix64(2)) != a


def _skript(ausgaenge):
    """Ein Versuch, der vorgegebene Ausgänge abspielt und die Aufrufe mitschreibt."""
    aufrufe = []

    def versuch(rng, grenze):
        aufrufe.append((rng, grenze, rng.below(1000)))
        status, knoten = ausgaenge[len(aufrufe) - 1]
        return status, knoten, "Fund" if status == "gefunden" else None

    return versuch, aufrufe


def test_neustarts_zaehlen_alle_knoten_und_enden_beim_fund():
    versuch, aufrufe = _skript([("budget", 7), ("budget", 7), ("gefunden", 3), ("budget", 7)])
    r = NS.neustarts(versuch, 5, 7, 10)
    assert r == dict(status="gefunden", versuch=3, knoten=17, fund="Fund") and len(aufrufe) == 3
    assert all(a[1] == 7 for a in aufrufe)
    # ein Generator über alle Versuche: dieselben Zahlen wie aus einem frischen mit demselben Seed
    frisch = SplitMix64(5)
    assert [a[2] for a in aufrufe] == [frisch.below(1000) for _ in aufrufe] and len({id(a[0]) for a in aufrufe}) == 1


@pytest.mark.parametrize("ende", ["unmoeglich", "ohne_fund"])
def test_neustarts_enden_wenn_der_baum_ganz_durchsucht_ist(ende):
    versuch, aufrufe = _skript([("budget", 4), (ende, 2), ("gefunden", 1)])
    r = NS.neustarts(versuch, 1, 4, 10)
    assert (r["status"], r["versuch"], r["knoten"], r["fund"]) == (ende, 2, 6, None) and len(aufrufe) == 2


def test_neustarts_hoechstzahl_der_versuche():
    versuch, aufrufe = _skript([("budget", 4)] * 3)
    r = NS.neustarts(versuch, 1, 4, 3)
    assert r == dict(status="budget", versuch=3, knoten=12, fund=None) and len(aufrufe) == 3


def test_dm_in_folge_von_hand_modulo_7():
    # nach 0 und 1 bleiben für das dritte Element nur 3 und 5; welches kommt, bestimmt die Folge
    assert NS.dm_in_folge(7, 3, 10, [2, 3, 4, 5, 6]) == dict(status="gefunden", knoten=1, d=[0, 1, 3])
    assert NS.dm_in_folge(7, 3, 10, [6, 5, 4, 3, 2]) == dict(status="gefunden", knoten=1, d=[0, 1, 5])
    assert NS.dm_in_folge(7, 3, 0, [2, 3, 4, 5, 6]) == dict(status="budget", knoten=0, d=None)


@pytest.mark.parametrize("n, budget", [(2, 100), (3, 100), (4, 100), (5, 100), (6, 10_000), (6, 500), (7, 10_000), (7, 835), (8, 10_000),
                                       (9, 20_000), (9, 100)])
def test_dm_in_folge_wachsend_ist_dieselbe_suche_wie_dm_suche(n, budget):
    v, k = n * n + n + 1, n + 1
    alt = D.dm_suche(v, k, budget)
    neu = NS.dm_in_folge(v, k, budget, range(2, v))
    assert (neu["status"], neu["knoten"], neu["d"]) == (alt["status"], alt["knoten"], alt["d"])


@pytest.mark.parametrize("seed", [1, 2, 3, 4, 5])
def test_dm_in_gemischter_folge_beweist_ordnung_6_und_findet_gueltige_mengen(seed):
    rng = SplitMix64(seed)
    assert NS.dm_in_folge(43, 7, 10 ** 6, NS.gemischt(range(2, 43), rng))["status"] == "unmoeglich"
    r = NS.dm_in_folge(57, 8, 10 ** 6, NS.gemischt(range(2, 57), rng))
    assert r["status"] == "gefunden" and D.ist_differenzmenge(57, r["d"]) and r["d"][:2] == [0, 1]


@pytest.mark.parametrize("n", [2, 3, 4, 5, 7])
def test_versuch_je_stufe_liefert_gueltige_funde(n):
    v, k = n * n + n + 1, n + 1
    status, knoten, plan = NS.versuch_gitter(n)(SplitMix64(1), 100_000)
    assert status == "gefunden" and knoten >= 1 and C.pruefe(n * n, n, 1, plan)
    for fabrik in (NS.versuch_zyklisch(n), NS.versuch_multiplikator(n, False)):
        status, knoten, d = fabrik(SplitMix64(1), 100_000)
        assert status == "gefunden" and len(d) == k and D.ist_differenzmenge(v, d)


def test_vorberechnete_masken_aendern_den_versuch_nicht():
    """Der Versuch auf Stufe 1 rechnet die Zeilenmasken einmal; Ergebnis und Knoten gleichen dem Aufruf ohne sie."""
    spalten, bedarf = G.gitter_kandidaten(7)
    versuch = NS.versuch_gitter(7)
    for seed in (1, 2, 3):
        status, wahl, knoten = M.matrix_loesen(spalten, bedarf, 1_000, SplitMix64(seed))
        s2, k2, plan = versuch(SplitMix64(seed), 1_000)
        assert (s2, k2) == (status, knoten) and (plan is None) == (wahl is None)
        if wahl is not None:
            assert plan == G.plan_aus_permutationen(7, [tuple(range(7))] + [spalten[j][0] for j in wahl])


def test_versuch_ohne_loesung():
    assert NS.versuch_gitter(6)(SplitMix64(1), 100_000)[0] == "unmoeglich"
    assert NS.versuch_multiplikator(6, False)(SplitMix64(1), 100) == ("unmoeglich", 0, None)
    assert NS.versuch_multiplikator(4, True)(SplitMix64(1), 100) == ("ohne_fund", 0, None)


def test_die_grenze_je_versuch_wirkt():
    for versuch in (NS.versuch_gitter(7), NS.versuch_zyklisch(7), NS.versuch_multiplikator(11, False)):
        status, knoten, fund = versuch(SplitMix64(1), 2)
        assert (status, knoten, fund) == ("budget", 2, None)


@pytest.mark.parametrize("versuch", [NS.versuch_gitter(7), NS.versuch_zyklisch(7), NS.versuch_multiplikator(11, False)],
                         ids=["gitter", "zyklisch", "multiplikator"])
def test_gemischte_reihenfolge_wirkt_und_haengt_nur_am_seed(versuch):
    a = [NS.neustarts(versuch, seed, 1_000, 200) for seed in (1, 2, 3, 4)]
    assert a == [NS.neustarts(versuch, seed, 1_000, 200) for seed in (1, 2, 3, 4)]
    assert len({r["knoten"] for r in a}) > 1
