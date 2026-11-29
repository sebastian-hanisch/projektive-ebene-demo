"""Randfälle."""
import pytest

import pge_check as C
import pge_constants as K
import pge_evaluation as E
import pge_gf as GF
import pge_multiplikator as Mu


def test_n_2_auf_allen_stufen():
    for stufe in (1, 2, 3, 4):
        e = E.leiter(2, stufe, 1000)
        assert e["status"] == "gefunden" and e["geprueft"], stufe


@pytest.mark.parametrize("n", [6, 10, 12])
def test_ohne_primzahlpotenz_gibt_es_keine_formel_aber_kein_nein(n):
    grund = E.stufe_angeboten(n, 4)
    assert "keine Formel" in grund and "heißt nicht, dass es keine Ebene gibt" in grund


def test_nicht_angebotene_stufen():
    assert E.stufe_angeboten(9, 1) and E.stufe_angeboten(8, 1) == ""
    assert E.stufe_angeboten(16, 2) and E.stufe_angeboten(13, 2) == ""
    assert E.stufe_angeboten(32, 3) == "" and E.stufe_angeboten(32, 4) == ""


def test_budget_deckel():
    assert E.budget_deckel(8, 1, 1_000_000) == 20_000 and E.budget_deckel(7, 1, 1_000_000) == 1_000_000
    assert E.budget_deckel(23, 3, 5_000_000) == 1_000_000 and E.budget_deckel(13, 2, 5_000_000) == 5_000_000
    assert E.budget_deckel(23, 3, 1000) == 1000


def test_multiplikatoren_teilen_v_nie_bei_ebenen():
    for n in K.ORDNUNGEN:
        v = n * n + n + 1
        assert Mu.multiplikatoren(n) == Mu.primteiler(n)
        assert all(v % p for p in Mu.primteiler(n))


def test_zeitschaetzung_ohne_teilsumme_ist_null_auch_mit_vorwahl():
    tab = E.lade("pge_tabellen.json")
    for n in (6, 10, 12):
        for eins in (False, True):
            assert E.schaetze_sekunden(n, 3, 1_000_000, eins, tab) == 0.0
    assert E.schaetze_sekunden(23, 3, 1_000_000, False, tab) > 30 and E.schaetze_sekunden(7, 4, 1000, False, tab) == 0.0


def test_budget_ist_nie_unmoeglich():
    for stufe, n in ((1, 6), (2, 6), (3, 17)):
        assert E.leiter(n, stufe, 1)["status"] == "budget"


def test_jede_angebotene_ordnung_hat_eine_definierte_antwort():
    for n in K.ORDNUNGEN:
        if GF.ist_primzahlpotenz(n):
            _, karten = E.zyklische_ebene(n)
            assert len(karten) == n * n + n + 1 and C.pruefe(n * n + n + 1, n + 1, 1, karten)
        else:
            assert n in K.OHNE_EBENE_BEKANNT + K.OFFEN
