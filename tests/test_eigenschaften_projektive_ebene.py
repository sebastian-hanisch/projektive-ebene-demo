"""Eigenschaftstests: Beziehungen, die gelten müssen, ohne das Ergebnis zu kennen."""
from math import gcd

import pytest

import pge_check as C
import pge_differenz as D
import pge_ebene as E
import pge_karten as K
import pge_singer as S
from pge_rng import SplitMix64


@pytest.mark.parametrize("q", [2, 3, 4, 5, 7, 8, 9])
def test_vielfaches_mit_einer_einheit_bleibt_differenzmenge(q):
    v = q * q + q + 1
    d = S.singer(q)
    einheiten = [u for u in range(1, v) if gcd(u, v) == 1]
    rng = SplitMix64(11 + q)
    for _ in range(10):
        u, t = einheiten[rng.below(len(einheiten))], rng.below(v)
        assert D.ist_differenzmenge(v, sorted((u * x + t) % v for x in d))


@pytest.mark.parametrize("q", [2, 3, 4, 5])
def test_komplement_hat_die_erwarteten_parameter(q):
    v, k = q * q + q + 1, q + 1
    geraden = D.verschiebungen(v, S.singer(q))
    komplement = [sorted(set(range(v)) - set(g)) for g in geraden]
    assert C.pruefe(v, v - k, v - 2 * k + 1, komplement)


@pytest.mark.parametrize("q", [2, 3, 4, 5, 7])
def test_streichen_jeder_geraden_gibt_eine_affine_ebene(q):
    _, geraden = E.koordinaten_ebene(q)
    for weg in range(len(geraden)):
        assert C.pruefe(q * q, q, 1, E.affin_aus_projektiv(geraden, weg))


@pytest.mark.parametrize("q", [3, 4, 5])
def test_umbenennen_der_symbole_aendert_die_karteneigenschaften_nicht(q):
    v = q * q + q + 1
    karten = D.verschiebungen(v, S.singer(q))
    rng = SplitMix64(q)
    sigma = list(range(v))
    rng.shuffle(sigma)
    neu = [sorted(sigma[s] for s in k) for k in karten]
    weg = (rng.below(v), 0 if q else 1)
    weg = tuple(sorted(set(weg))) if len(set(weg)) == 2 else (0, 1)
    rest_a, rest_b = K.ohne_karten(karten, weg), K.ohne_karten(neu, weg)
    assert K.haeufigkeiten(rest_a, v) == K.haeufigkeiten(rest_b, v)
    assert K.fehlende_symbolpaare(rest_a, v) == K.fehlende_symbolpaare(rest_b, v)
    assert K.ergaenze_karten(rest_b, q) == sorted(neu[j] for j in weg)
