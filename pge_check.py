"""Unabhängiger Prüfer: Ist die Blockliste ein 2-(v,k,λ)-Blockplan?

Kopie aus kramer-mesner-demo/kms_check.py (parameter, fehler, pruefe, wortgleich; tests/test_kopien.py prüft das, wenn das
Nachbar-Repo daneben liegt). Der Prüfer zählt direkt nach der Definition und benutzt nichts aus den Suchverfahren."""
import itertools
from collections import Counter


def parameter(v, k, lam):
    """(b, r) aus den Zählgleichungen r(k−1) = λ(v−1) und bk = vr, oder None, wenn r oder b nicht ganz sind."""
    if lam * (v - 1) % (k - 1):
        return None
    r = lam * (v - 1) // (k - 1)
    if v * r % k:
        return None
    return v * r // k, r


def fehler(v, k, lam, bloecke):
    """Leerer Text, wenn alles stimmt, sonst die erste verletzte Regel in Worten."""
    p = parameter(v, k, lam)
    if p is None:
        return "Die Zählbedingungen sind nicht erfüllt."
    b, _ = p
    if len(bloecke) != b:
        return f"Der Plan hat {len(bloecke)} statt {b} Blöcke."
    for block in bloecke:
        if len(block) != k or len(set(block)) != k:
            return f"Der Block {list(block)} hat nicht {k} verschiedene Punkte."
        if not all(0 <= x < v for x in block):
            return f"Der Block {list(block)} enthält einen unbekannten Punkt."
    zaehler = Counter()
    for block in bloecke:
        zaehler.update(itertools.combinations(sorted(block), 2))
    for paar in itertools.combinations(range(v), 2):
        if zaehler[paar] != lam:
            return f"Das Paar {paar} liegt in {zaehler[paar]} statt {lam} Blöcken."
    return ""


def pruefe(v, k, lam, bloecke):
    """True genau dann, wenn die Blockliste ein 2-(v,k,λ)-Blockplan ist (Blöcke dürfen sich wiederholen)."""
    return not fehler(v, k, lam, bloecke)
