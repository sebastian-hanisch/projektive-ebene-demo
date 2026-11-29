"""Zufallsreihenfolge mit Neustarts: derselbe Gegner für jede Stufe, auf der eine eigene Suche läuft.

Ein Versuch ist die Suche der Stufe in gemischter Reihenfolge mit einer festen Knotengrenze. Findet er in dieser Grenze nichts,
beginnt der nächste Versuch mit neu gemischter Reihenfolge. Gezählt werden Knoten und Versuche, nie Sekunden. Der Zufall kommt
aus SplitMix64: Ein Zufalls-Seed legt den ganzen Lauf fest.

Gemischt wird je Stufe das, was die Suche in fester Reihenfolge abarbeitet:
  Stufe 1  bei Gleichstand die Wahl der Zeile und die Reihenfolge der Kandidaten (pge_matrix.matrix_loesen mit Generator)
  Stufe 2  die Reihenfolge, in der die Elemente 2 … v−1 angeboten werden (dm_in_folge)
  Stufe 3  die Reihenfolge der Bahnen (pge_multiplikator.waehle_bahnen, unverändert)
"""
import pge_differenz as D
import pge_gitter as G
import pge_matrix as M
import pge_multiplikator as Mu
from pge_rng import SplitMix64


def gemischt(liste, rng):
    """Eine neu gemischte Kopie; die Liste selbst bleibt unverändert."""
    neu = list(liste)
    rng.shuffle(neu)
    return neu


def neustarts(versuch, seed, knoten_je_versuch, versuche_max):
    """Die Neustart-Regel: `versuch(rng, grenze)` höchstens versuche_max-mal aufrufen, mit einem Generator über alle Versuche.
    Schluss beim ersten Versuch, dessen Status nicht 'budget' ist: ein Fund, oder der Baum ist ganz durchsucht, dann ändert
    eine andere Reihenfolge nichts. Rückgabe dict(status, versuch, knoten (Summe über alle Versuche), fund)."""
    rng = SplitMix64(seed)
    knoten = 0
    for nummer in range(1, versuche_max + 1):
        status, k, fund = versuch(rng, knoten_je_versuch)
        knoten += k
        if status != "budget":
            return dict(status=status, versuch=nummer, knoten=knoten, fund=fund)
    return dict(status="budget", versuch=versuche_max, knoten=knoten, fund=None)


def dm_in_folge(v, k, budget, folge):
    """Die Differenzmengensuche aus pge_differenz.dm_suche, aber die Elemente werden in der Reihenfolge `folge` (eine Anordnung
    von 2 … v−1) angeboten statt wachsend. Jede Auswahl wird weiter nur einmal besucht: Nach x kommen nur Elemente, die in
    `folge` hinter x stehen. Mit der wachsenden Folge ist es dieselbe Suche mit denselben Knoten.
    Rückgabe dict(status, knoten, d)."""
    d = [0, 1]
    benutzt = (1 << 1) | (1 << (v - 1))
    knoten = 0

    def tiefe(reihe, benutzt):
        nonlocal knoten
        if len(d) == k:
            return "gefunden"
        fehlt = k - len(d)
        for i, x in enumerate(reihe):
            if len(reihe) - i < fehlt:
                break
            if knoten >= budget:
                return "budget"
            knoten += 1
            neu = benutzt
            for a in d:
                neu |= (1 << ((x - a) % v)) | (1 << ((a - x) % v))
            d.append(x)
            gesperrt = D.verboten_nach(d, neu, v)
            ende = tiefe([y for y in reihe[i + 1:] if not gesperrt >> y & 1], neu)
            if ende != "leer":
                return ende
            d.pop()
        return "leer"

    gesperrt = D.verboten_nach(d, benutzt, v)
    ende = tiefe([y for y in folge if not gesperrt >> y & 1], benutzt)
    if ende == "gefunden":
        return dict(status="gefunden", knoten=knoten, d=sorted(d))
    return dict(status="unmoeglich" if ende == "leer" else "budget", knoten=knoten, d=None)


def versuch_gitter(n):
    """Ein Versuch auf Stufe 1: die Gitterform mit fester Diagonale, Gleichstände und Kandidaten zufällig. Der Fund ist der
    Plan der affinen Ebene."""
    spalten, bedarf = G.gitter_kandidaten(n)
    masken = M.zeilenmasken(spalten, bedarf) if any(bedarf) else None      # für alle Versuche dieselben

    def versuch(rng, grenze):
        status, wahl, knoten = M.matrix_loesen(spalten, bedarf, grenze, rng, masken=masken)
        plan = None
        if status == "gefunden":
            plan = G.plan_aus_permutationen(n, [tuple(range(n))] + [spalten[j][0] for j in wahl])
        return status, knoten, plan

    return versuch


def versuch_zyklisch(n):
    """Ein Versuch auf Stufe 2: die Elemente 2 … v−1 neu gemischt. Der Fund ist die Differenzmenge."""
    v, k = n * n + n + 1, n + 1

    def versuch(rng, grenze):
        e = dm_in_folge(v, k, grenze, gemischt(range(2, v), rng))
        return e["status"], e["knoten"], e["d"]

    return versuch


def versuch_multiplikator(n, mit_eins):
    """Ein Versuch auf Stufe 3: die Bahnen neu gemischt, die Auswahl wie in fester Reihenfolge. Der Fund ist die
    Differenzmenge. Passt keine Auswahl ganzer Bahnen in der Größe, endet der erste Versuch mit 'unmoeglich'."""
    v, k = n * n + n + 1, n + 1
    bahnen = Mu.bahnen_unter(v, Mu.multiplikatoren(n))
    passt = Mu.teilsumme_moeglich(sorted(len(t) for t in bahnen), k)

    def versuch(rng, grenze):
        if not passt:
            return "unmoeglich", 0, None
        e = Mu.waehle_bahnen(v, k, gemischt(bahnen, rng), grenze, mit_eins=mit_eins)
        return e["status"], e["knoten"], e["d"]

    return versuch
