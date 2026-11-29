"""Presets: vollständig, gültig, und jedes tut, was sein Name sagt."""
import pge_constants as C
import pge_evaluation as E
import pge_presets as P


def test_jedes_preset_hat_hilfetext_und_gueltige_werte():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert preset["n"] in C.ORDNUNGEN and preset["stufe"] in C.STUFEN


def test_standard_preset_gleich_standardeinstellung():
    assert next(iter(C.PRESETS.values())) == {"n": C.STANDARD_N, "stufe": C.STANDARD_STUFE}
    assert P.SETTING_SPECS["n"].default == C.STANDARD_N and P.SETTING_SPECS["stufe"].default == C.STANDARD_STUFE
    assert C.BUDGET_STANDARD in C.BUDGETS


def _rechne(name):
    p = C.PRESETS[name]
    return E.leiter(p["n"], p["stufe"], E.budget_deckel(p["n"], p["stufe"], C.BUDGET_STANDARD))


def test_presets_halten_was_ihr_name_sagt():
    assert _rechne("Kartenspiel Ordnung 7")["status"] == "gefunden"
    k = E.karten_rechnung(7, [])
    assert k["v"] == 57 and len(k["karten"][0]) == 8 and k["gemeinsam"] == [1]
    assert _rechne("Rechnen in GF(4)")["status"] == "gefunden"
    assert not E.gf_rechnung(4, True)["koerper"] and E.gf_rechnung(4, False)["koerper"]
    e = _rechne("Ordnung 3 mit Multiplikator")
    info = E.multiplikator_info(3)
    kandidaten, treffer = E.kandidaten_aufzaehlen(info)
    assert e["status"] == "gefunden" and len(info["bahnen"]) == 5 and len(kandidaten) == 4 == len(treffer)
    assert _rechne("Ordnung 7 ohne Gruppe")["status"] == "gefunden" and _rechne("Ordnung 7 ohne Gruppe")["art"] == "affin"
    assert _rechne("Ordnung 6")["status"] == "unmoeglich"
    e = _rechne("Ordnung 12")
    assert e["status"] == "unmoeglich" and e["grund"] == "teilsumme"


def test_ein_preset_ohne_effekt_meldet_keinen_effekt():
    tab = E.lade("pge_tabellen.json")
    text = E.verdict_leiter(_rechne("Ordnung 3 mit Multiplikator"), tab)[1]
    assert "keinen sichtbaren Unterschied" in text
