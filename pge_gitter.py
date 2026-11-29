"""Stufe 1 für Ebenen: die Gitterform einer affinen Ebene der Ordnung n (2-(n², n, 1)).

Punkte (i, j) eines n×n-Gitters, Nummer i·n + j. Zeilen und Spalten sind zwei Klassen paralleler Blöcke. Jeder weitere Block
ist eine Permutation s mit den Punkten (i, s(i)); durch Umnummerieren der Spalten ist die Diagonale einer davon. Gesucht sind
die übrigen (n−1)·n − 1 Permutationen: Jedes Punktpaar in verschiedener Zeile und Spalte liegt auf genau einem Block.

Dass diese Form keine affine Ebene verliert, folgt aus: In jedem 2-(n², n, 1) gibt es zu einem Block und einem Punkt
außerhalb genau einen parallelen Block durch den Punkt (herleitung_parallelen). Zum Finden braucht man diesen Schritt nicht,
weil jeder gefundene Plan gegen die Definition geprüft wird; er wird gebraucht, wenn die Suche 'unmöglich' meldet.
"""
import itertools
from math import factorial

import pge_matrix as M


def herleitung_parallelen(n):
    """Zählen in einem 2-(n², n, 1): Jeder Punkt liegt in r = (n²−1)/(n−1) = n+1 Blöcken. Zu einem Block B und einem Punkt P
    außerhalb gehen durch P und die n Punkte von B genau n verschiedene Blöcke (zwei Punkte von B liegen nur gemeinsam auf
    B, das P nicht enthält). Bleibt r − n = 1 Block durch P, der B nicht trifft. Rückgabe (r, Zahl der Parallelen)."""
    r = (n * n - 1) // (n - 1)
    return r, r - n


def punktpaare(n):
    """Zeilen der Matrix: Punktpaare in verschiedener Zeile und Spalte, nummeriert; (i, a, j, b) mit i < j, a ≠ b."""
    nummer = {}
    for i, j in itertools.combinations(range(n), 2):
        for a in range(n):
            for b in range(n):
                if a != b:
                    nummer[(i, a, j, b)] = len(nummer)
    return nummer


def spalte_zu(s, nummer):
    """Die Punktpaare, die der Block der Permutation s deckt."""
    n = len(s)
    return tuple((nummer[(i, s[i], j, s[j])], 1) for i, j in itertools.combinations(range(n), 2))


def gitter_kandidaten(n, diagonale_fest=True):
    """(Spalten, Bedarf je Zeile). Mit fester Diagonale bleiben nur Permutationen, die höchstens ein Feld mit ihr teilen,
    und die von ihr gedeckten Paare haben Bedarf 0."""
    nummer = punktpaare(n)
    spalten = [(s, spalte_zu(s, nummer)) for s in itertools.permutations(range(n))]
    bedarf = [1] * len(nummer)
    if diagonale_fest:
        for i, _ in spalten[0][1]:          # die erste Permutation ist die Identität
            bedarf[i] = 0
        spalten = [c for c in spalten if all(bedarf[i] for i, _ in c[1])]
    return spalten, bedarf


def plan_aus_permutationen(n, permutationen):
    """Alle Blöcke der affinen Ebene: n Zeilen, n Spalten, dann je Permutation ein Block."""
    plan = [[i * n + j for j in range(n)] for i in range(n)]
    plan += [[i * n + j for i in range(n)] for j in range(n)]
    plan += [[i * n + s[i] for i in range(n)] for s in permutationen]
    return plan


def gitter_suche(n, budget, diagonale_fest=True, vorab=(), spur=None):
    """Matrixsuche in der Gitterform. `vorab`: weitere Permutationen, die vorab gesetzt werden (für Zweige).
    Rückgabe dict(status, knoten, plan, kandidaten, zeilen). Die Diagonale zählt nicht als Knoten."""
    if factorial(n) > 400_000:
        raise ValueError("Gitterform nur bis n = 9: darüber sind die Permutationen zu viele")
    spalten, bedarf = gitter_kandidaten(n, diagonale_fest)
    zeilen = len(bedarf)
    kandidaten = len(spalten)
    fest = [tuple(range(n))] if diagonale_fest else []
    nummer = punktpaare(n)
    for s in vorab:
        z = spalte_zu(s, nummer)
        if not all(bedarf[i] for i, _ in z):
            return dict(status="unmoeglich", knoten=0, plan=None, kandidaten=kandidaten, zeilen=zeilen)
        for i, _ in z:
            bedarf[i] = 0
        fest.append(s)
    if vorab:
        spalten = [c for c in spalten if all(bedarf[i] for i, _ in c[1])]
    if not any(bedarf):
        status, wahl, knoten = "gefunden", [], 0
    elif not spalten:
        status, wahl, knoten = "unmoeglich", None, 0
    else:
        status, wahl, knoten = M.matrix_loesen(spalten, bedarf, budget, spur=spur)
    plan = None
    if status == "gefunden":
        plan = plan_aus_permutationen(n, fest + [spalten[j][0] for j in wahl])
    return dict(status=status, knoten=knoten, plan=plan, kandidaten=kandidaten, zeilen=zeilen,
                permutationen=None if plan is None else fest + [spalten[j][0] for j in wahl])


def zykeltyp(s, ohne=()):
    """Längen der Zyklen der Permutation s auf den Punkten außerhalb von `ohne`, absteigend."""
    gesehen, laengen = set(ohne), []
    for x in range(len(s)):
        if x not in gesehen:
            n, y = 0, x
            while y not in gesehen:
                gesehen.add(y)
                y = s[y]
                n += 1
            laengen.append(n)
    return tuple(sorted(laengen, reverse=True))


def zweite_gerade_vertreter(n):
    """Zweite Symmetriebrechung ohne Lösungsverlust: Jeder Block durch (0,0), der nicht Zeile, Spalte oder Diagonale ist (davon
    gibt es für n ≥ 3 genau n − 2), hat s(0) = 0 und sonst keinen Fixpunkt. Gemeinsames Umnummerieren von Zeilen und Spalten mit
    π (π(0) = 0) lässt die Diagonale fest und macht aus s die Konjugierte π s π⁻¹. Einen dieser Blöcke kann man so auf den
    Vertreter seines Zykeltyps bringen; es genügt also je Zykeltyp ein Zweig."""
    gesehen, vertreter = set(), []
    for s in itertools.permutations(range(n)):
        if s[0] == 0 and all(s[x] != x for x in range(1, n)):
            typ = zykeltyp(s, ohne=(0,))
            if typ not in gesehen:
                gesehen.add(typ)
                vertreter.append(s)
    return vertreter
