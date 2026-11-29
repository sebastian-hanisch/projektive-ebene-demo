"""Matrixsuche: wähle Spalten, deren Einträge in jeder Zeile genau den Bedarf ergeben.

Kopie aus kramer-mesner-demo/kms_core.py (zeilenmasken, waehle_zeile, passt, setze_spalte, nimm_zurueck, matrix_loesen,
wortgleich; tests/test_kopien.py prüft das, wenn das Nachbar-Repo daneben liegt). Hier löst sie die Gitterform einer
affinen Ebene. Das Budget zählt Knoten (gesetzte Spalten).
"""


def zeilenmasken(spalten, bedarf):
    """Bitmasken: zeile[i] = Spalten mit Eintrag in Zeile i; ueber[i][r] = Spalten mit Eintrag > r in Zeile i;
    zu_gross = Spalten, deren Eintrag schon den Bedarf übersteigt."""
    m = len(bedarf)
    hoch = max(bedarf)
    laenge = len(spalten) // 8 + 1
    # erst Byte-Felder, dann einmal in ganze Zahlen wandeln: linear statt quadratisch in der Spaltenzahl
    ueber_b = [[bytearray(laenge) for _ in range(hoch + 1)] for _ in range(m)]
    gross_b = bytearray(laenge)
    for j, (_, z) in enumerate(spalten):
        byte, bit = j >> 3, 1 << (j & 7)
        for i, a in z:
            if a > bedarf[i]:
                gross_b[byte] |= bit
            for r in range(min(a, hoch + 1)):
                ueber_b[i][r][byte] |= bit
    ueber = [[int.from_bytes(feld, "little") for feld in ebenen] for ebenen in ueber_b]
    zeile = [ebenen[0] for ebenen in ueber]
    return zeile, ueber, int.from_bytes(gross_b, "little")


def waehle_zeile(zeile, bedarf, frei, rng=None):
    """Verzweigungsregel: die offene Zeile mit dem kleinsten Spielraum (freie Spalten − Bedarf + 1), bei Gleichstand die
    kleinste Nummer (mit rng zufällig). Rückgabe -1: alle Zeilen erfüllt; None: eine offene Zeile hat keine freie Spalte."""
    best, anz, gleich = -1, None, 0
    for i in range(len(bedarf)):
        if bedarf[i]:
            c = (frei & zeile[i]).bit_count()
            if c == 0:
                return None
            c -= bedarf[i] - 1
            if anz is None or c < anz:
                best, anz, gleich = i, c, 1
                if c <= 1 and rng is None:
                    break
            elif c == anz and rng is not None:
                gleich += 1
                if rng.below(gleich) == 0:
                    best = i
    return best


def passt(spalte, bedarf):
    """Darf diese Spalte noch gewählt werden?"""
    return all(a <= bedarf[i] for i, a in spalte[1])


def setze_spalte(spalte, bedarf, frei, ueber):
    """Spalte wählen: Bedarf senken und alle Spalten sperren, die danach nicht mehr passen. Rückgabe: neue freie Maske."""
    for i, a in spalte[1]:
        bedarf[i] -= a
        frei &= ~ueber[i][bedarf[i]]
    return frei


def nimm_zurueck(spalte, bedarf):
    """Rücknahme: den Bedarf wiederherstellen."""
    for i, a in spalte[1]:
        bedarf[i] += a


class _Ende(Exception):
    pass


def matrix_loesen(spalten, bedarf_start, budget, rng=None, spur=None, spur_max=2000, masken=None):
    """Sucht Spalten (mit Wiederholung), deren Einträge in jeder Zeile genau bedarf_start[i] ergeben.
    Rückgabe (Status 'gefunden' | 'unmoeglich' | 'budget', gewählte Spaltennummern, Knoten).
    spur (Liste) bekommt Ereignisse ('+'|'-', Spaltennummer, Knoten) bis höchstens spur_max Einträge.
    masken: schon berechnete zeilenmasken(spalten, bedarf_start), spart bei Neustarts die Wiederholung."""
    if not any(bedarf_start):
        return "gefunden", [], 0
    zeile, ueber, zu_gross = masken if masken is not None else zeilenmasken(spalten, bedarf_start)
    bedarf = list(bedarf_start)
    wahl = []
    knoten = 0

    def merke(art, j):
        if spur is not None and len(spur) < spur_max:
            spur.append((art, j, knoten))

    def tiefe(frei):
        nonlocal knoten
        best = waehle_zeile(zeile, bedarf, frei, rng)
        if best is None:
            return False
        if best < 0:
            return True
        kand = []
        maske = frei & zeile[best]
        while maske:
            bit = maske & -maske
            kand.append(bit.bit_length() - 1)
            maske ^= bit
        if rng is not None:
            rng.shuffle(kand)
        for j in kand:
            if not frei >> j & 1:
                continue
            if passt(spalten[j], bedarf):
                if knoten >= budget:
                    raise _Ende
                knoten += 1
                neu = setze_spalte(spalten[j], bedarf, frei, ueber)
                wahl.append(j)
                merke("+", j)
                if tiefe(neu):
                    return True
                wahl.pop()
                nimm_zurueck(spalten[j], bedarf)
                merke("-", j)
            frei &= ~(1 << j)  # in allen folgenden Zweigen dieser Ebene nicht mehr wählen
        return False

    try:
        ok = tiefe(((1 << len(spalten)) - 1) & ~zu_gross)
    except _Ende:
        return "budget", None, knoten
    return ("gefunden", list(wahl), knoten) if ok else ("unmoeglich", None, knoten)
