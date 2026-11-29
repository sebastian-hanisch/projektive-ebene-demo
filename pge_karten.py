"""Ein Kartenspiel aus einer projektiven Ebene: Karten sind Geraden, Symbole sind Punkte.

Je zwei Karten teilen genau ein Symbol, je zwei Symbole liegen auf genau einer Karte, jede Karte hat n + 1 Symbole und jedes
Symbol steht auf n + 1 Karten. Lässt man bis zu zwei Karten weg, lassen sie sich aus den übrigen zurückgewinnen
(ergaenze_karten: ein Argument über Häufigkeiten, selbst hergeleitet und für jede Wahl bei den angebotenen Ordnungen geprüft).
"""
import itertools
from collections import Counter


def ohne_karten(karten, weg):
    """Die übrigen Karten in ihrer Reihenfolge."""
    return [k for j, k in enumerate(karten) if j not in set(weg)]


def gemeinsame_symbole(karten):
    """Die verschiedenen Zahlen gemeinsamer Symbole über alle Kartenpaare, als sortierte Liste."""
    return sorted({len(set(a) & set(b)) for a, b in itertools.combinations(karten, 2)})


def haeufigkeiten(karten, symbole):
    """{Häufigkeit: Zahl der Symbole mit dieser Häufigkeit} über alle `symbole`."""
    je = Counter(s for k in karten for s in k)
    return dict(sorted(Counter(je.get(s, 0) for s in range(symbole)).items()))


def fehlende_symbolpaare(karten, symbole):
    """Symbolpaare, die auf keiner Karte gemeinsam vorkommen."""
    zusammen = {p for k in karten for p in itertools.combinations(sorted(k), 2)}
    return symbole * (symbole - 1) // 2 - len(zusammen)


def ergaenze_karten(rest, n):
    """Aus n² + n + 1 − m Karten (m = 0, 1 oder 2) die fehlenden m Karten bestimmen. Rückgabe als Liste sortierter Karten.
    m = 1: Die fehlende Karte besteht aus den Symbolen, die einmal zu selten vorkommen.
    m = 2: Ein Symbol kommt zweimal zu selten vor (es liegt auf beiden); die 2n übrigen seltenen Symbole zerfallen in zwei
    Gruppen, denn zwei von ihnen liegen auf derselben fehlenden Karte genau dann, wenn sie auf keiner übrigen Karte
    gemeinsam vorkommen."""
    v, r = n * n + n + 1, n + 1
    m = v - len(rest)
    if m == 0:
        return []
    je = Counter(s for k in rest for s in k)
    fehlt = {s: r - je.get(s, 0) for s in range(v) if je.get(s, 0) < r}
    if m == 1:
        return [sorted(fehlt)]
    if m != 2:
        raise ValueError("nur bis zu zwei fehlende Karten")
    beide = [s for s, d in fehlt.items() if d == 2]
    einzeln = sorted(s for s, d in fehlt.items() if d == 1)
    zusammen = {frozenset(p) for k in rest for p in itertools.combinations(k, 2)}
    a = einzeln[0]
    gruppe = [a] + [s for s in einzeln[1:] if frozenset((a, s)) not in zusammen]
    andere = [s for s in einzeln if s not in gruppe]
    return sorted([sorted(gruppe + beide), sorted(andere + beide)])
