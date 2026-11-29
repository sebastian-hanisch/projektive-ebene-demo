"""Kopierte Funktionen stimmen wortgleich mit der Quelle überein, wenn das Nachbar-Repo daneben liegt (sonst übersprungen)."""
import ast
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
QUELLE = ROOT.parent / "kramer-mesner-demo"

KOPIEN = [
    ("pge_check.py", "kms_check.py", ("parameter", "fehler", "pruefe")),
    ("pge_matrix.py", "kms_core.py", ("zeilenmasken", "waehle_zeile", "passt", "setze_spalte", "nimm_zurueck", "matrix_loesen")),
    ("pge_paarsuche.py", "kms_paarsuche.py", ("tauschliste", "abweichung", "tausch_aenderungen", "waehle_zug", "paarsuche")),
    ("pge_paarsuche.py", "kms_lokal.py", ("start_zustand", "inzidenz")),
]


def funktionen(pfad):
    text = pfad.read_text(encoding="utf-8")
    return {k.name: ast.get_source_segment(text, k) for k in ast.parse(text).body if isinstance(k, ast.FunctionDef)}


@pytest.mark.parametrize("kopie, quelle, namen", KOPIEN, ids=[k + "<-" + q for k, q, _ in KOPIEN])
def test_kopie_stimmt_mit_der_quelle_ueberein_falls_vorhanden(kopie, quelle, namen):
    if not (QUELLE / quelle).exists():
        pytest.skip("Nachbar-Repo kramer-mesner-demo liegt nicht daneben")
    a, b = funktionen(ROOT / kopie), funktionen(QUELLE / quelle)
    for name in namen:
        assert a[name] == b[name], f"{kopie}:{name} weicht von {quelle} ab"
