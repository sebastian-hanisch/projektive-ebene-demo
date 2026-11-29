"""Stufe 4, zyklische Gestalt: Differenzmengen nach Singer.

In GF(q³) mit primitivem Element x bilden die Exponenten i < q² + q + 1, deren Spur x^i + x^(iq) + x^(iq²) null ist, eine
Differenzmenge (q² + q + 1, q + 1, 1). Gerechnet wird in GF(p^(3e)) mit dem Polynom der Tabelle in pge_gf.
"""
import pge_gf as GF


def spur_ist_null(i, pot, q, p):
    """Ist die Spur des Elements x^i von GF(q³) über GF(q) null? Summe der drei Koeffiziententupel modulo p."""
    n = len(pot)
    grad = len(pot[0])
    summe = [0] * grad
    for j in range(3):
        t = pot[i * q ** j % n]
        summe = [(a + b) % p for a, b in zip(summe, t)]
    return not any(summe)


def singer(q):
    """Die Differenzmenge als sortierte Liste in Z_(q² + q + 1)."""
    p, e = GF.PRIMZAHLPOTENZ[q]
    pot = GF.potenzen(p, GF.polynom(p, 3 * e))
    v = q * q + q + 1
    return [i for i in range(v) if spur_ist_null(i, pot, q, p)]
