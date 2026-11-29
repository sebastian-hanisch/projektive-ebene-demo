"""Affine und projektive Ebenen: Bau über Koordinaten (Stufe 4), Übergänge zwischen beiden, Prüfungen.

Affine Ebene der Ordnung n: 2-(n², n, 1) mit n² + n Blöcken in n + 1 Klassen paralleler Blöcke. Projektive Ebene der Ordnung
n: 2-(n² + n + 1, n + 1, 1) mit ebenso vielen Blöcken (hier Geraden) wie Punkten. Eine Gerade samt ihren Punkten streichen
führt von projektiv zu affin; je Parallelklasse ein neuer Punkt und eine Gerade aus diesen Punkten führt zurück.
"""
import itertools
from collections import Counter

import pge_gf as GF


def koordinaten_ebene(q):
    """Projektive Ebene über GF(q): Punkte = Dreier mit erstem Eintrag ≠ 0 gleich 1; Gerade [a,b,c] = {x : a·x0 + b·x1 +
    c·x2 = 0}. Rückgabe (Punkte, Geraden als Punktnummern)."""
    add, mal = GF.tafeln(q)
    punkte = [(1, a, b) for a in range(q) for b in range(q)] + [(0, 1, a) for a in range(q)] + [(0, 0, 1)]
    geraden = [[i for i, x in enumerate(punkte)
                if add[add[mal[g[0]][x[0]]][mal[g[1]][x[1]]]][mal[g[2]][x[2]]] == 0] for g in punkte]
    return punkte, geraden


def affine_geraden(add, mal):
    """Die q² + q Mengen y = m·x + c und x = c auf q² Punkten (Punkt (x, y) hat die Nummer x·q + y). Beschreiben die Tafeln
    einen Körper, bilden sie eine affine Ebene. Die Umkehrung gilt nicht: Auch Tafeln, die kein Körper sind, können eine Ebene
    geben (Beispiel in tests/test_units.py: Addition von GF(9) mit einer nicht kommutativen Multiplikation). Rechnen modulo q
    mit zusammengesetztem q gibt keine, weil Paare doppelt oder gar nicht gedeckt werden."""
    q = len(add)
    geraden = [[x * q + add[mal[m][x]][c] for x in range(q)] for m in range(q) for c in range(q)]
    geraden += [[c * q + y for y in range(q)] for c in range(q)]
    return geraden


def paardeckung(v, bloecke):
    """(Zahl der Paare in zwei oder mehr Blöcken, Zahl der Paare in keinem Block). Doppelte Punkte in einem Block zählen
    nicht als eigenes Paar."""
    zaehler = Counter()
    for b in bloecke:
        zaehler.update(itertools.combinations(sorted(set(b)), 2))
    doppelt = sum(1 for n in zaehler.values() if n > 1)
    return doppelt, v * (v - 1) // 2 - len(zaehler)


def je_zwei_geraden_ein_punkt(geraden):
    """Dualität einer projektiven Ebene: je zwei Geraden treffen sich in genau einem Punkt."""
    mengen = [set(g) for g in geraden]
    return all(len(a & b) == 1 for a, b in itertools.combinations(mengen, 2))


def parallelklassen(geraden):
    """Die Blöcke einer affinen Ebene in Klassen paarweise disjunkter Blöcke ordnen."""
    rest = [frozenset(g) for g in geraden]
    klassen = []
    while rest:
        klasse = [rest.pop(0)]
        for g in list(rest):
            if all(not g & h for h in klasse):
                klasse.append(g)
                rest.remove(g)
        klassen.append(klasse)
    return klassen


def affin_aus_projektiv(geraden, weg):
    """Die Gerade Nummer `weg` und ihre Punkte streichen; die übrigen Punkte neu durchnummerieren."""
    fern = set(geraden[weg])
    punkte = sorted({x for g in geraden for x in g} - fern)
    neu = {x: j for j, x in enumerate(punkte)}
    return [sorted(neu[x] for x in g if x not in fern) for j, g in enumerate(geraden) if j != weg]


def ergaenze_projektiv(n, affin):
    """Je Parallelklasse c den Punkt n² + c anhängen; die neuen Punkte bilden die ferne Gerade."""
    klassen = parallelklassen(affin)
    plan = [sorted(g) + [n * n + c] for c, klasse in enumerate(klassen) for g in klasse]
    plan.append([n * n + c for c in range(len(klassen))])
    return plan


def bruck_ryser_schliesst_aus(n):
    """Bruck-Ryser: Ist n ≡ 1 oder 2 (mod 4) und keine Summe zweier Quadrate, gibt es keine projektive Ebene der Ordnung n.
    Rückgabe True nur, wenn der Satz greift; False heißt nicht, dass es eine gibt."""
    if n % 4 not in (1, 2):
        return False
    return not any(a * a + b * b == n for a in range(int(n ** 0.5) + 1) for b in range(int(n ** 0.5) + 1))
