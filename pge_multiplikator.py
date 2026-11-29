"""Stufe 3: zusätzlich Multiplikatoren.

Multiplikatorsatz (erster Multiplikatorsatz): Ist D eine Differenzmenge in einer abelschen Gruppe der Ordnung v und p eine
Primzahl, die n = k − λ teilt, v nicht teilt und größer als λ ist, so ist p·D eine Verschiebung von D. Bei Ebenen ist λ = 1,
k = n + 1 und v = n(n + 1) + 1, also ggT(v, k) = 1: Dann hat genau eine Verschiebung von D die Elementsumme 0 (aus
Summe(D + t) = Summe(D) + k·t), und diese bleibt unter x → p·x fest (p·D' hat wieder die Summe 0 und ist eine Verschiebung
von D'). Man darf D deshalb als Vereinigung ganzer Bahnen von x → p·x suchen, ohne eine Lösung bis auf Verschiebung zu
verlieren. Ein Knoten ist eine gewählte Bahn.
"""
from math import gcd


def primteiler(n):
    out, d = [], 2
    while d * d <= n:
        if n % d == 0:
            out.append(d)
            while n % d == 0:
                n //= d
        d += 1
    return out + ([n] if n > 1 else [])


def multiplikatoren(n):
    """Die Primteiler p der Ordnung n, die v = n² + n + 1 nicht teilen und größer als λ = 1 sind (bei Ebenen alle)."""
    v = n * n + n + 1
    return [p for p in primteiler(n) if gcd(p, v) == 1 and p > 1]


def bahnen_unter(v, faktoren):
    """Bahnen von Z_v unter den Abbildungen x → t·x für alle t in faktoren, geordnet nach dem kleinsten Element."""
    gesehen, out = set(), []
    for x in range(v):
        if x not in gesehen:
            bahn, rand = {x}, [x]
            while rand:
                y = rand.pop()
                for t in faktoren:
                    z = y * t % v
                    if z not in bahn:
                        bahn.add(z)
                        rand.append(z)
            gesehen |= bahn
            out.append(sorted(bahn))
    return out


def teilsumme_moeglich(groessen, ziel):
    """Kann man aus den Bahngrößen (jede höchstens einmal) die Summe `ziel` bilden?"""
    moeglich = {0}
    for g in groessen:
        moeglich |= {s + g for s in moeglich if s + g <= ziel}
    return ziel in moeglich


def neue_differenzen(d, bahn, benutzt, v):
    """Differenzen, die beim Hinzunehmen der Bahn zu D neu entstehen, oder None, wenn eine doppelt wäre."""
    neu = set()
    for j, x in enumerate(bahn):
        for a in d + bahn[:j]:
            for df in ((x - a) % v, (a - x) % v):
                if df in benutzt or df in neu:
                    return None
                neu.add(df)
    return neu


class _Ende(Exception):
    pass


def waehle_bahnen(v, k, bahnen, budget, mit_eins=False, spur=None, spur_max=2000):
    """Vereinigung ganzer Bahnen mit k Elementen und lauter verschiedenen Differenzen, in fester Reihenfolge der Bahnen.
    mit_eins=True: die Bahn der 1 wird vorab gewählt (siehe eins_begruendung). Rückgabe dict(status, knoten, d)."""
    teile = [t for t in bahnen if len(t) <= k]
    knoten = 0
    d, benutzt = [], set()

    def tiefe(ab):
        nonlocal knoten
        if len(d) == k:
            return True
        for i in range(ab, len(teile)):
            t = teile[i]
            if len(d) + len(t) > k:
                continue
            neu = neue_differenzen(d, t, benutzt, v)
            if neu is None:
                continue
            if knoten >= budget:
                raise _Ende
            knoten += 1
            benutzt.update(neu)
            d.extend(t)
            if spur is not None and len(spur) < spur_max:
                spur.append(tuple(sorted(d)))
            if tiefe(i + 1):
                return True
            del d[-len(t):]
            benutzt.difference_update(neu)
        return False

    try:
        if mit_eins:
            eins = next((t for t in teile if 1 in t), None)
            neu = None if eins is None else neue_differenzen(d, eins, benutzt, v)
            if neu is None:
                # die Bahn der 1 passt nicht in D (zu groß oder mit sich selbst doppelt): D enthält dann keine Einheit,
                # über die übrigen Mengen sagt das nichts
                return dict(status="ohne_fund", knoten=0, d=None)
            knoten += 1
            benutzt.update(neu)
            d.extend(eins)
            teile = [t for t in teile if t != eins]
        ok = tiefe(0)
    except _Ende:
        return dict(status="budget", knoten=knoten, d=None)
    if ok:
        return dict(status="gefunden", knoten=knoten, d=sorted(d))
    # mit_eins: ein leerer Baum beweist nichts, weil D nicht jede Einheit enthalten muss
    return dict(status="ohne_fund" if mit_eins else "unmoeglich", knoten=knoten, d=None)


def multiplikator_suche(n, budget, mit_eins=False, spur=None):
    """Stufe 3 für die Ordnung n: Bahnen unter allen Multiplikatoren, dann Auswahl. Rückgabe wie waehle_bahnen plus
    bahnen (Zahl) und groessen (sortierte Bahngrößen, jede einmal)."""
    v, k = n * n + n + 1, n + 1
    bahnen = bahnen_unter(v, multiplikatoren(n))
    groessen = sorted(len(t) for t in bahnen)
    if not teilsumme_moeglich(groessen, k):
        e = dict(status="unmoeglich", knoten=0, d=None, grund="teilsumme")
    else:
        e = waehle_bahnen(v, k, bahnen, budget, mit_eins=mit_eins, spur=spur)
    e.update(bahnen=len(bahnen), groessen=sorted(set(groessen)))
    return e
