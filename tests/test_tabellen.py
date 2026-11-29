"""Gespeicherte Dateien: Datenform, jeder gespeicherte Plan gegen die Definition (ohne OR-Tools), Stichproben neu gerechnet.

Die CP-SAT-Zeilen werden nur auf Form und Gültigkeit ihrer Funde geprüft; kein Test hängt an Zeit oder CP-SAT-Ausgang."""
import importlib.util
import json
import sys
from pathlib import Path

import pytest

import pge_check as C
import pge_differenz as D
import pge_gf as GF
import pge_gitter as G
import pge_singer as S

ROOT = Path(__file__).resolve().parent.parent


def lade(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def modul(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


@pytest.fixture(scope="module")
def tabellen():
    return lade("pge_tabellen.json")


@pytest.fixture(scope="module")
def werkzeug():
    return modul("pge_make_tabellen")


def test_datenform(tabellen, werkzeug):
    assert tabellen["budgets"] == werkzeug.BUDGET
    assert [z["n"] for z in tabellen["stufe2"]] == list(werkzeug.ORDNUNGEN_STUFE2) == list(range(2, 14)) + [16]
    assert [z["n"] for z in tabellen["stufe4"]] == sorted(GF.PRIMZAHLPOTENZ)
    assert {z["n"] for z in tabellen["stufe3"]} == set(werkzeug.ORDNUNGEN_STUFE3)
    assert {(z["n"], z["diagonale_fest"]) for z in tabellen["gitter"]} >= {(n, d) for n in range(2, 8) for d in (True, False)}


def test_jede_gespeicherte_differenzmenge_gilt(tabellen):
    anzahl = 0
    for schluessel in ("stufe2", "stufe3", "stufe4"):
        for z in tabellen[schluessel]:
            if z.get("d"):
                v = z["n"] ** 2 + z["n"] + 1
                assert len(z["d"]) == z["n"] + 1 and D.ist_differenzmenge(v, z["d"]), (schluessel, z["n"])
                anzahl += 1
    assert anzahl >= 30


def test_singer_und_polynome_stimmen_mit_den_gespeicherten(tabellen):
    for z in tabellen["stufe4"]:
        assert S.singer(z["n"]) == z["d"]
    for z in tabellen["polynome"]:
        assert tuple(z["unten"]) == GF.POLYNOME[(z["p"], z["grad"])]


@pytest.mark.parametrize("p, grad", [(2, 6), (3, 3), (5, 3), (7, 3), (11, 3), (13, 3), (2, 9), (3, 6)])
def test_polynom_ist_das_erste_nachgerechnet(p, grad):
    assert GF.suche_polynom(p, grad) == GF.POLYNOME[(p, grad)]


@pytest.mark.parametrize("n", [2, 3, 4, 5, 6, 7])
def test_gitter_stichprobe_neu(tabellen, werkzeug, n):
    for diagonale in (True, False):
        alt = next(z for z in tabellen["gitter"] if z["n"] == n and z["diagonale_fest"] == diagonale)
        assert werkzeug.gitter_zeile(n, tabellen["budgets"]["gitter_klein"], diagonale) == alt


def test_zweige_von_6_neu(tabellen, werkzeug):
    alt = [z for z in tabellen["zweige"] if z["n"] == 6]
    assert werkzeug.zweig_zeilen(6, tabellen["budgets"]["gitter_klein"]) == alt


@pytest.mark.parametrize("n", [2, 3, 4, 5, 6, 7, 8, 9])
def test_stufe2_stichprobe_neu(tabellen, werkzeug, n):
    alt = next(z for z in tabellen["stufe2"] if z["n"] == n)
    neu = werkzeug.stufe2_zeile(n)
    assert (neu["status"], neu["knoten"], neu["d"]) == (alt["status"], alt["knoten"], alt["d"])


@pytest.mark.parametrize("n", [2, 3, 4, 5, 7, 8, 9, 11, 13, 16, 19, 25, 27, 32])
def test_stufe3_stichprobe_neu(tabellen, werkzeug, n):
    for alt in (z for z in tabellen["stufe3"] if z["n"] == n):
        neu = werkzeug.stufe3_zeile(n, alt["mit_eins"])
        assert {k: neu[k] for k in neu if k != "zeit_grob"} == {k: alt[k] for k in alt if k != "zeit_grob"}


@pytest.mark.parametrize("n", [2, 3, 4, 5])
def test_zaehlung_neu(tabellen, n):
    alt = next(z for z in tabellen["zaehlung"] if z["n"] == n)
    e = D.dm_suche(n * n + n + 1, n + 1, 10 ** 6, alle=True)
    assert (e["anzahl"], e["knoten"]) == (alt["anzahl"], alt["knoten"])


def test_gitter_plaene_der_stichprobe_sind_gueltig():
    for n in (3, 4, 5, 7):
        e = G.gitter_suche(n, 10 ** 6)
        assert C.pruefe(n * n, n, 1, e["plan"])


def test_cpsat_funde_erfuellen_die_definition_ohne_ortools():
    m = modul("pge_make_cpsat")
    assert m.pruefe_datei() >= 1
    daten = lade("pge_cpsat.json")
    assert [(z["art"], z["n"], z["mit_eins"]) for z in daten["zeilen"]] == m.FAELLE
    for z in daten["zeilen"]:
        assert 0 <= z["gefunden"] <= z["laeufe"] == len(z["status"])


def test_neustarts_datenform(tabellen, werkzeug):
    zeilen = tabellen["neustarts"]
    assert [(z["stufe"], z["n"], z["mit_eins"]) for z in zeilen] == werkzeug.neustart_faelle()
    for z in zeilen:
        gleich, mehr = werkzeug.neustart_versuche(z["stufe"])
        assert (z["versuche_gleich"], z["versuche_mehr"]) == (gleich, mehr) and mehr == 3 * gleich
        assert z["grenze"] == tabellen["budgets"][f"neustart_grenze_{z['stufe']}"]
        # das gleiche Budget ist genau das Budget der festen Reihenfolge, nicht mehr
        assert z["grenze"] * gleich == werkzeug.NEUSTART_GESAMT[z["stufe"]]
        assert [lauf["seed"] for lauf in z["laeufe"]] == list(werkzeug.SEEDS_NEUSTART[z["stufe"]])
        assert not set(werkzeug.SEEDS_NEUSTART[z["stufe"]]) & {101, 102, 103}          # Vorlauf-Seeds bleiben getrennt
        for lauf in z["laeufe"]:
            assert lauf["status"] in ("gefunden", "budget", "ohne_fund", "unmoeglich")
            assert 1 <= lauf["versuch"] <= mehr and 0 <= lauf["knoten"] <= lauf["versuch"] * z["grenze"]
            if lauf["status"] == "budget":
                assert lauf["versuch"] == mehr


def test_jeder_gespeicherte_fund_mit_neustarts_gilt(tabellen, werkzeug):
    anzahl = 0
    for z in tabellen["neustarts"]:
        assert (z["fund"] is not None) == any(lauf["status"] == "gefunden" for lauf in z["laeufe"])
        if z["fund"] is not None:
            assert werkzeug.fund_ist_gueltig(z["stufe"], z["n"], z["fund"]), (z["stufe"], z["n"], z["mit_eins"])
            anzahl += 1
    assert anzahl >= 30


# Stichprobe neu gerechnet: je Stufe Läufe, die in der gespeicherten Datei in wenigen Sekunden enden
STICHPROBE = [(1, 5, False), (1, 7, False), (2, 7, False), (2, 9, False), (3, 11, False), (3, 17, False), (3, 17, True),
              (3, 25, False), (3, 4, True)]


@pytest.mark.parametrize("fall", STICHPROBE)
def test_neustarts_stichprobe_neu(tabellen, werkzeug, fall):
    zeile = next(z for z in tabellen["neustarts"] if (z["stufe"], z["n"], z["mit_eins"]) == fall)
    schnell = [lauf for lauf in zeile["laeufe"] if lauf["knoten"] <= 40_000]
    assert schnell, fall
    for lauf in schnell:
        _, e = werkzeug.neustart_lauf((*fall, lauf["seed"]))
        assert (e["status"], e["versuch"], e["knoten"]) == (lauf["status"], lauf["versuch"], lauf["knoten"])


def test_paarsuche_zeilen(tabellen):
    for z in tabellen["paare8"]:
        assert z["status"] in ("gefunden", "budget")
        if z["status"] == "budget":
            assert z["zuege"] == z["budget"] and z["s_min"] > 0
