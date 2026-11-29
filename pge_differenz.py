"""Stufe 2: eine Differenzmenge (v, k, 1) in Z_v mit v = n² + n + 1 und k = n + 1 suchen.

D ist eine Differenzmenge, wenn jeder Rest ≠ 0 genau einmal als Differenz a − b zweier Elemente vorkommt. Dann sind die v
Verschiebungen D + t die Geraden einer projektiven Ebene, die unter x → x + 1 unverändert bleibt. Die Suche legt 0 und 1
vorab fest (die Differenz 1 kommt vor, Verschieben ändert nichts) und wählt die weiteren Elemente wachsend. Verbotene
Elemente stehen in einer Bitmaske. Ein Knoten ist ein angenommenes Element.
"""


def ist_differenzmenge(v, d):
    """Definition: jeder Rest 1 … v−1 kommt genau einmal als Differenz vor."""
    differenzen = sorted((a - b) % v for a in d for b in d if a != b)
    return differenzen == list(range(1, v))


def verschiebungen(v, d):
    """Alle v Verschiebungen D + t, je sortiert."""
    return [sorted((x + t) % v for x in d) for t in range(v)]


def drehe(maske, a, v):
    """Bitmaske zyklisch um a Stellen verschieben (Bit x wandert nach x + a mod v)."""
    voll = (1 << v) - 1
    return ((maske << a) | (maske >> (v - a))) & voll if a else maske


def verboten_nach(d, benutzt, v):
    """Elemente y, die eine Differenz doppelt erzeugen würden: y − a oder a − y ist schon benutzt (benutzt ist symmetrisch),
    oder y liegt in der Mitte zweier Elemente (y − a = b − y)."""
    halb = (v + 1) // 2                     # v ist ungerade: 2⁻¹ = (v+1)/2
    maske = 0
    for a in d:
        maske |= drehe(benutzt, a, v)
    for a in d:
        for b in d:
            maske |= 1 << ((a + b) * halb % v)
    return maske


class _Ende(Exception):
    pass


def dm_suche(v, k, budget, alle=False, spur=None, spur_max=2000):
    """Rücksetzsuche. Rückgabe dict(status 'gefunden' | 'unmoeglich' | 'budget', knoten, d, anzahl).
    alle=True zählt alle Differenzmengen mit 0 und 1."""
    d = [0, 1]
    benutzt = (1 << 1) | (1 << (v - 1))
    knoten = 0
    loesungen = []

    def tiefe(kandidaten, benutzt):
        nonlocal knoten
        if len(d) == k:
            loesungen.append(tuple(d))
            return not alle
        fehlt = k - len(d)
        while kandidaten.bit_count() >= fehlt:
            bit = kandidaten & -kandidaten
            kandidaten ^= bit
            x = bit.bit_length() - 1
            if knoten >= budget:
                raise _Ende
            knoten += 1
            neu = benutzt
            for a in d:
                neu |= (1 << ((x - a) % v)) | (1 << ((a - x) % v))
            d.append(x)
            if spur is not None and len(spur) < spur_max:
                spur.append(tuple(d))
            if tiefe(kandidaten & ~verboten_nach(d, neu, v), neu):
                return True
            d.pop()
        return False

    voll = (1 << v) - 1
    start = voll & ~0b11 & ~verboten_nach(d, benutzt, v)
    try:
        tiefe(start, benutzt)
    except _Ende:
        return dict(status="budget", knoten=knoten, d=None, anzahl=len(loesungen))
    if loesungen:
        return dict(status="gefunden", knoten=knoten, d=list(loesungen[0]), anzahl=len(loesungen))
    return dict(status="unmoeglich", knoten=knoten, d=None, anzahl=0)
