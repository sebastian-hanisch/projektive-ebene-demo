"""Orakel: die Kerne gegen andere Rechenwege, alle hier getrennt geschrieben.

1. GF-Tafeln gegen alle Körperaxiome (eigene Prüfung).
2. Jede Ebene gegen die Definition und gegen „je zwei Geraden ein Punkt“.
3. Differenzmengensuche gegen die Aufzählung aller Mengen (n ≤ 5).
4. Bahnensuche gegen die ungefilterte Suche: jede Differenzmenge hat genau eine Verschiebung mit Summe 0, und diese
   ist unter dem Multiplikator fest.
5. Singer gegen die Differenzenzählung.
6. Alle lateinischen Quadrate der Ordnung 3 und 4 aufgezählt; je Ordnung ergibt eine Menge von n−1 paarweise orthogonalen
   eine affine Ebene (geprüft wird die erste gefundene Menge).
7. Parallelen (Grundlage der Gitterform) an allen 840 benannten 2-(9,3,1).
8. Ordnung 6 mit einer zweiten, getrennt geschriebenen Suche.
9. Bei n = 4 und 5 lässt sich jedes Paar orthogonaler Quadrate zu n−1 paarweise orthogonalen ergänzen (vollständig,
   erste Zeile normiert).
"""
import itertools
from math import gcd

import pytest

import pge_check as C
import pge_differenz as D
import pge_ebene as E
import pge_gf as GF
import pge_gitter as G
import pge_multiplikator as Mu
import pge_singer as S


def ist_koerper(add, mal):
    q = len(add)
    r = range(q)
    for a, b, c in itertools.product(r, r, r):
        if add[add[a][b]][c] != add[a][add[b][c]] or mal[mal[a][b]][c] != mal[a][mal[b][c]]:
            return False
        if mal[a][add[b][c]] != add[mal[a][b]][mal[a][c]]:
            return False
    for a, b in itertools.product(r, r):
        if add[a][b] != add[b][a] or mal[a][b] != mal[b][a]:
            return False
    return (all(add[a][0] == a and mal[a][1] == a for a in r) and all(0 in add[a] for a in r)
            and all(1 in mal[a] for a in r if a))


@pytest.mark.parametrize("q", [q for q in GF.PRIMZAHLPOTENZ if q <= 16])
def test_gf_tafeln_gegen_alle_axiome(q):
    assert ist_koerper(*GF.tafeln(q))


@pytest.mark.parametrize("q", [25, 27, 32])
def test_gf_grosse_koerper_ohne_nullteiler_und_mit_inversen(q):
    add, mal = GF.tafeln(q)
    assert all(sorted(add[a]) == list(range(q)) for a in range(q))
    assert all(sorted(mal[a]) == list(range(q)) for a in range(1, q))


@pytest.mark.parametrize("q", [2, 3, 4, 5, 7, 8, 9, 11, 13, 16])
def test_koordinatenebene_gegen_definition_und_dualitaet(q):
    _, geraden = E.koordinaten_ebene(q)
    v = q * q + q + 1
    assert C.pruefe(v, q + 1, 1, geraden) and E.je_zwei_geraden_ein_punkt(geraden)


@pytest.mark.parametrize("q", sorted(GF.PRIMZAHLPOTENZ))
def test_singer_gegen_differenzenzaehlung(q):
    v = q * q + q + 1
    d = S.singer(q)
    assert len(d) == q + 1
    zaehler = [0] * v
    for a in d:
        for b in d:
            if a != b:
                zaehler[(a - b) % v] += 1
    assert zaehler[1:] == [1] * (v - 1)


@pytest.mark.parametrize("n", [2, 3, 4, 5])
def test_dm_suche_gegen_aufzaehlung(n):
    v, k = n * n + n + 1, n + 1
    brute = [c for c in itertools.combinations(range(v), k) if 0 in c and 1 in c
             and sorted((a - b) % v for a in c for b in c if a != b) == list(range(1, v))]
    e = D.dm_suche(v, k, 10 ** 6, alle=True)
    assert e["anzahl"] == len(brute) > 0


@pytest.mark.parametrize("n", [2, 3, 4])
def test_jede_differenzmenge_hat_eine_feste_verschiebung(n):
    """Ungefilterte Aufzählung aller Differenzmengen: jede hat genau eine Verschiebung mit Summe 0, und die ist unter
    jedem Multiplikator fest, also eine Vereinigung ganzer Bahnen."""
    v, k = n * n + n + 1, n + 1
    assert gcd(v, k) == 1
    alle = [c for c in itertools.combinations(range(v), k) if D.ist_differenzmenge(v, list(c))]
    bahnen = Mu.bahnen_unter(v, Mu.multiplikatoren(n))
    for d in alle:
        verschoben = [sorted((x + t) % v for x in d) for t in range(v)]
        null = [w for w in verschoben if sum(w) % v == 0]
        assert len(null) == 1
        for p in Mu.multiplikatoren(n):
            assert sorted(p * x % v for x in null[0]) == null[0]
        assert all(set(b) <= set(null[0]) or not set(b) & set(null[0]) for b in bahnen)


@pytest.mark.parametrize("n", [2, 3, 4, 5, 7, 8, 9, 11, 13, 16, 19])
def test_multiplikatorsuche_liefert_differenzmengen_und_ebenen(n):
    e = Mu.multiplikator_suche(n, 10 ** 6)
    v = n * n + n + 1
    assert e["status"] == "gefunden" and D.ist_differenzmenge(v, e["d"])
    if n <= 9:
        assert C.pruefe(v, n + 1, 1, D.verschiebungen(v, e["d"]))


def test_ordnung_6_keine_zyklische_ebene_auf_zwei_wegen():
    assert Mu.multiplikator_suche(6, 10)["status"] == "unmoeglich"
    assert D.dm_suche(43, 7, 10 ** 6)["status"] == "unmoeglich"


# ---------------------------------------------------------------- lateinische Quadrate und Parallelen


@pytest.mark.parametrize("n, anzahl", [(3, 12), (4, 576)])
def test_lateinische_quadrate_geben_die_affine_ebene(n, anzahl):
    zeilen = list(itertools.permutations(range(n)))
    quadrate = [q for q in itertools.product(zeilen, repeat=n) if all(len({z[j] for z in q}) == n for j in range(n))]
    assert len(quadrate) == anzahl

    def orthogonal(a, b):
        return len({(a[i][j], b[i][j]) for i in range(n) for j in range(n)}) == n * n

    menge = next(m for m in itertools.combinations(quadrate, n - 1) if all(orthogonal(a, b) for a, b in itertools.combinations(m, 2)))
    blocks = [[i * n + j for j in range(n)] for i in range(n)] + [[i * n + j for i in range(n)] for j in range(n)]
    blocks += [[i * n + j for i in range(n) for j in range(n) if q[i][j] == s] for q in menge for s in range(n)]
    assert C.pruefe(n * n, n, 1, blocks)


def quadrate_erste_zeile_normiert(n):
    """Alle lateinischen Quadrate der Ordnung n mit erster Zeile 0 … n−1, als flache Tupel."""
    zeilen = list(itertools.permutations(range(n)))

    def tiefe(gewaehlt):
        if len(gewaehlt) == n:
            yield tuple(x for z in gewaehlt for x in z)
            return
        for z in zeilen:
            if all(z[j] != g[j] for g in gewaehlt for j in range(n)):
                yield from tiefe(gewaehlt + [z])

    return list(tiefe([tuple(range(n))]))


@pytest.mark.parametrize("n, anzahl_quadrate, anzahl_paare", [(4, 24, 6), (5, 1344, 216)])
def test_bei_4_und_5_laesst_sich_jedes_paar_zur_ganzen_ebene_ergaenzen(n, anzahl_quadrate, anzahl_paare):
    """Satz der Grenzentabelle. Vollständig aufgezählt; die erste Zeile darf normiert werden, weil Umbenennen der Symbole je
    Quadrat lateinisch und orthogonal erhält. Jedes orthogonale Paar braucht n − 3 weitere Quadrate, die zu beiden und
    untereinander orthogonal sind."""
    quadrate = quadrate_erste_zeile_normiert(n)
    assert len(quadrate) == anzahl_quadrate
    nachbarn = [set() for _ in quadrate]
    for (i, a), (j, b) in itertools.combinations(enumerate(quadrate), 2):
        if len(set(zip(a, b))) == n * n:
            nachbarn[i].add(j)
            nachbarn[j].add(i)
    paare = [(i, j) for i in range(len(quadrate)) for j in nachbarn[i] if i < j]
    assert len(paare) == anzahl_paare
    for i, j in paare:
        gemeinsam = nachbarn[i] & nachbarn[j]
        assert any(all(d in nachbarn[c] for c, d in itertools.combinations(rest, 2))
                   for rest in itertools.combinations(sorted(gemeinsam), n - 3)), (i, j)


def alle_systeme_9():
    offen = set(itertools.combinations(range(9), 2))

    def tiefe(gewaehlt):
        if not offen:
            yield tuple(gewaehlt)
            return
        a, b = min(offen)
        for c in range(9):
            if c in (a, b):
                continue
            paare = {tuple(sorted(p)) for p in ((a, b), (a, c), (b, c))}
            if paare <= offen:
                offen.difference_update(paare)
                yield from tiefe(gewaehlt + [tuple(sorted((a, b, c)))])
                offen.update(paare)

    return list(tiefe([]))


def test_parallelen_an_allen_840_systemen_auf_9_punkten():
    """Grundlage der Gitterform, ohne die Gitterform selbst zu benutzen: zu jedem Block und Punkt außerhalb genau ein
    paralleler Block."""
    systeme = alle_systeme_9()
    assert len(systeme) == 840
    for s in systeme:
        for b in s:
            for p in set(range(9)) - set(b):
                assert sum(1 for c in s if p in c and not set(c) & set(b)) == 1


@pytest.mark.parametrize("n", [4, 5, 7])
def test_parallelen_an_ebenen_aus_der_formel(n):
    _, geraden = E.koordinaten_ebene(n)
    affin = E.affin_aus_projektiv(geraden, 3)
    for b in affin:
        for p in set(range(n * n)) - set(b):
            assert sum(1 for c in affin if p in c and not set(c) & set(b)) == 1


def gitter_zweite_suche(n):
    """Getrennt geschrieben: Mengen statt Bitmasken, Verzweigung über das Punktpaar mit den wenigsten Kandidaten."""
    def paare(s):
        return {(i, s[i], j, s[j]) for i, j in itertools.combinations(range(n), 2)}
    alle = {(i, a, j, b) for i, j in itertools.combinations(range(n), 2) for a in range(n) for b in range(n) if a != b}
    diag = paare(tuple(range(n)))
    kand = [(s, paare(s)) for s in itertools.permutations(range(n))]
    kand = [(s, m) for s, m in kand if not m & diag]

    def tiefe(offen, kand):
        if not offen:
            return True
        ziel = min(sorted(offen), key=lambda e: sum(1 for _, m in kand if e in m))
        for s, m in [c for c in kand if ziel in c[1]]:
            if tiefe(offen - m, [c for c in kand if not c[1] & m]):
                return True
        return False

    return tiefe(alle - diag, kand)


def test_ordnung_6_mit_einer_zweiten_suche():
    assert gitter_zweite_suche(5)
    assert not gitter_zweite_suche(6)
    a = G.gitter_suche(6, 10 ** 7)
    assert a["status"] == "unmoeglich" and a["knoten"] == 374


@pytest.mark.parametrize("n", [3, 4, 5, 7])
def test_zweite_symmetriebrechung_verliert_nichts(n):
    """Mindestens ein Zweig je Vertreter findet eine Ebene, wenn es eine gibt; bei n = 6 findet keiner eine."""
    zweige = [G.gitter_suche(n, 10 ** 6, vorab=(s,)) for s in G.zweite_gerade_vertreter(n)]
    assert any(z["status"] == "gefunden" for z in zweige)
    for z in zweige:
        if z["plan"]:
            assert C.pruefe(n * n, n, 1, z["plan"])


def test_zweite_symmetriebrechung_bei_6_und_konjugation():
    assert all(G.gitter_suche(6, 10 ** 6, vorab=(s,))["status"] == "unmoeglich" for s in G.zweite_gerade_vertreter(6))
    # jede Permutation mit s(0) = 0 ohne weiteren Fixpunkt ist zu genau einem Vertreter konjugiert (π(0) = 0)
    for n in (4, 5, 6):
        reps = G.zweite_gerade_vertreter(n)
        for s in itertools.permutations(range(n)):
            if s[0] != 0 or any(s[x] == x for x in range(1, n)):
                continue
            treffer = set()
            for rest in itertools.permutations(range(1, n)):
                pi = (0,) + rest
                inv = [0] * n
                for x, y in enumerate(pi):
                    inv[y] = x
                konj = tuple(pi[s[inv[x]]] for x in range(n))
                if konj in reps:
                    treffer.add(konj)
            assert len(treffer) == 1
