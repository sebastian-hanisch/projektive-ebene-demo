"""Endliche Körper GF(q) mit q = p^e: Rechnen mit Polynomen über GF(p) modulo einem primitiven Polynom.

Ein Element ist eine Zahl 0 … q−1; ihre Ziffern zur Basis p sind die Koeffizienten (Einerziffer = konstantes Glied). Das
Polynom x^e = Σ unten[i]·x^i ist primitiv, wenn die Potenzen von x alle q−1 Elemente ≠ 0 durchlaufen; dann multipliziert man
über diese Potenzen. Die primitiven Polynome stehen als Tabelle hier (jeweils das lexikografisch erste, gefunden durch
Probieren, tools/pge_make_tabellen.py rechnet es nach) und werden vor jeder Benutzung geprüft.
"""
import itertools

# q -> (p, e) für alle Primzahlpotenzen bis 32
PRIMZAHLPOTENZ = {2: (2, 1), 3: (3, 1), 4: (2, 2), 5: (5, 1), 7: (7, 1), 8: (2, 3), 9: (3, 2), 11: (11, 1), 13: (13, 1),
                  16: (2, 4), 17: (17, 1), 19: (19, 1), 23: (23, 1), 25: (5, 2), 27: (3, 3), 29: (29, 1), 31: (31, 1),
                  32: (2, 5)}

# (p, Grad) -> unten: x^Grad = Σ unten[i]·x^i  (für GF(p^e) Grad e, für den Singer-Bau Grad 3e)
POLYNOME = {
    (2, 2): (1, 1), (2, 3): (1, 0, 1), (3, 2): (1, 1), (2, 4): (1, 0, 0, 1), (5, 2): (2, 2), (3, 3): (2, 0, 1),
    (2, 5): (1, 0, 0, 1, 0), (2, 6): (1, 0, 0, 0, 0, 1), (5, 3): (2, 0, 1), (7, 3): (3, 0, 1),
    (2, 9): (1, 0, 0, 0, 0, 1, 0, 0, 0), (3, 6): (1, 0, 0, 0, 0, 1), (11, 3): (2, 0, 1), (13, 3): (2, 0, 1),
    (2, 12): (1, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 1), (17, 3): (3, 0, 2), (19, 3): (2, 0, 4), (23, 3): (5, 0, 1),
    (5, 6): (2, 0, 0, 0, 0, 2), (3, 9): (2, 0, 0, 0, 0, 0, 1, 1, 1), (29, 3): (2, 0, 3), (31, 3): (3, 0, 2),
    (2, 15): (1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1),
}


def ist_primzahlpotenz(n):
    return n in PRIMZAHLPOTENZ


def potenzen(p, unten):
    """Die Potenzen x^0, x^1, … als Koeffiziententupel, solange sie neu sind (höchstens p^Grad − 1 Einträge)."""
    grad = len(unten)
    ordnung = p ** grad - 1
    z = (1,) + (0,) * (grad - 1)
    out, gesehen = [], set()
    for _ in range(ordnung):
        if z in gesehen:
            break
        gesehen.add(z)
        out.append(z)
        f = z[-1]
        z = tuple((a + f * c) % p for a, c in zip((0,) + z[:-1], unten))
    return out


def ist_primitiv(p, unten):
    """x durchläuft alle p^Grad − 1 Elemente ≠ 0 und kehrt dann zu 1 zurück."""
    grad = len(unten)
    pot = potenzen(p, unten)
    if len(pot) != p ** grad - 1 or any(not any(t) for t in pot):
        return False
    letzte = pot[-1]
    f = letzte[-1]
    naechste = tuple((a + f * c) % p for a, c in zip((0,) + letzte[:-1], unten))
    return naechste == pot[0]


def suche_polynom(p, grad):
    """Das lexikografisch erste primitive Polynom (nur zum Erzeugen und Prüfen der Tabelle)."""
    for unten in itertools.product(range(p), repeat=grad):
        if unten[0] and ist_primitiv(p, unten):
            return unten
    raise ValueError(f"kein primitives Polynom für p={p}, Grad {grad}")


def polynom(p, grad):
    unten = POLYNOME[(p, grad)]
    if not ist_primitiv(p, unten):
        raise AssertionError(f"Polynom der Tabelle ist nicht primitiv: p={p}, Grad {grad}")
    return unten


def zahl_aus(koeffizienten, p):
    return sum(c * p ** i for i, c in enumerate(koeffizienten))


def addiere(a, b, p, e):
    """Ziffernweise Addition modulo p."""
    return sum(((a // p ** i + b // p ** i) % p) * p ** i for i in range(e))


def tafeln(q):
    """(Additionstafel, Multiplikationstafel) von GF(q), q eine Primzahlpotenz."""
    p, e = PRIMZAHLPOTENZ[q]
    if e == 1:
        return modulo_tafeln(q)
    pot = [zahl_aus(t, p) for t in potenzen(p, polynom(p, e))]
    log = {z: i for i, z in enumerate(pot)}
    add = [[addiere(a, b, p, e) for b in range(q)] for a in range(q)]
    mal = [[0 if not a or not b else pot[(log[a] + log[b]) % (q - 1)] for b in range(q)] for a in range(q)]
    return add, mal


def modulo_tafeln(q):
    """Rechnen modulo q (nur für Primzahlen q ein Körper)."""
    return ([[(a + b) % q for b in range(q)] for a in range(q)], [[a * b % q for b in range(q)] for a in range(q)])


def koerperfehler(add, mal):
    """Leerer Text, wenn die Tafeln einen Körper beschreiben (0 neutral für +, 1 für ·), sonst die erste verletzte Regel."""
    q = len(add)
    r = range(q)
    for a in r:
        if add[0][a] != a or mal[1][a] != a or mal[0][a] != 0:
            return f"0 oder 1 ist nicht neutral bei {a}"
        if 0 not in add[a]:
            return f"{a} hat kein additives Inverses"
        if a and 1 not in mal[a]:
            return f"{a} hat kein multiplikatives Inverses"
    for a in r:
        for b in r:
            if add[a][b] != add[b][a] or mal[a][b] != mal[b][a]:
                return "nicht kommutativ"
            for c in r:
                if add[add[a][b]][c] != add[a][add[b][c]] or mal[mal[a][b]][c] != mal[a][mal[b][c]]:
                    return "nicht assoziativ"
                if mal[a][add[b][c]] != add[mal[a][b]][mal[a][c]]:
                    return "nicht distributiv"
    return ""


def nullteiler(mal):
    """Das erste Paar (a, b) mit a, b ≠ 0 und a·b = 0, oder None."""
    for a in range(1, len(mal)):
        for b in range(a, len(mal)):
            if mal[a][b] == 0:
                return a, b
    return None
