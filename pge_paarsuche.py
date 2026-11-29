"""Tabusuche auf den Paarzahlen ohne Gruppe: ein Gegner in einer anderen Darstellung, hier für affine Ebenen.

Kopie aus kramer-mesner-demo: tauschliste, abweichung, tausch_aenderungen, waehle_zug, paarsuche (kms_paarsuche.py) und
start_zustand, inzidenz (kms_lokal.py), wortgleich; tests/test_kopien.py prüft das, wenn das Nachbar-Repo daneben liegt.
Zustand: b Blöcke zu je k Punkten, jeder Punkt in genau r Blöcken; ein Zug tauscht zwei Punkte zwischen zwei Blöcken, bewertet
wird Σ (λ_xy − λ)² mit Tabuliste. Sie findet nur Pläne und beweist nie, dass es keinen gibt. Das Budget zählt Züge.
"""
import numpy as np

from pge_rng import SplitMix64

SPERRE_MIN = 5      # Sperrfrist eines Zuges: SPERRE_MIN bis SPERRE_MIN + SPERRE_SPANNE − 1 Züge
SPERRE_SPANNE = 10


def start_zustand(v, k, b, rng):
    """Startblöcke: jeder Block bekommt die k bisher seltensten Punkte, Gleichstände zufällig (SplitMix64)."""
    grad = [0] * v
    bloecke = []
    for _ in range(b):
        schluessel = [(grad[x], rng.next_u64(), x) for x in range(v)]
        wahl = [x for _, _, x in sorted(schluessel)[:k]]
        for x in wahl:
            grad[x] += 1
        bloecke.append(wahl)
    return bloecke


def inzidenz(bloecke, v):
    """b×v-Matrix mit Einsen."""
    m = np.zeros((len(bloecke), v))
    for j, block in enumerate(bloecke):
        m[j, block] = 1
    return m


def tauschliste(b, k):
    """Alle Tausche (Block j, Platz m) mit (Block h, Platz n), j < h, als vier Felder in fester Reihenfolge."""
    j, h = np.triu_indices(b, 1)
    m, n = np.meshgrid(np.arange(k), np.arange(k), indexing="ij")
    J = np.repeat(j, k * k)
    H = np.repeat(h, k * k)
    M = np.tile(m.ravel(), len(j))
    N = np.tile(n.ravel(), len(j))
    return J, M, H, N


def abweichung(nm_t, lam):
    """P = λ_xy − λ aus der b×v-Inzidenzmatrix, Diagonale 0."""
    p = nm_t.T @ nm_t - lam
    np.fill_diagonal(p, 0.0)
    return p


def tausch_aenderungen(bloecke, tausche, nm_t, p, k):
    """ΔS für alle zulässigen Tausche. Rückgabe (Nummern in der Tauschliste, ΔS, a, c, j, h)."""
    J, M, H, N = tausche
    a, c = bloecke[J, M], bloecke[H, N]
    ok = (a != c) & (nm_t[J, c] == 0) & (nm_t[H, a] == 0)
    nummern = np.flatnonzero(ok)
    a, c, j, h = a[nummern], c[nummern], J[nummern], H[nummern]
    pn = p @ nm_t.T                       # (v × b): (P·n_j) in Spalte j
    ueber = nm_t @ nm_t.T                 # (b × b): gemeinsame Punkte zweier Blöcke
    delta = 2.0 * (pn[c, j] - pn[c, h] - pn[a, j] + pn[a, h] - 2.0 * p[a, c]) + 2.0 * (2 * k - 2 * ueber[j, h] - 2)
    return nummern, delta, a, c, j, h


def waehle_zug(delta, gesperrt, wert, bester, rng):
    """Wahlregel: kleinste Änderung unter den erlaubten Zügen (gesperrt nur, wenn nicht besser als der bisher beste Wert),
    Gleichstand zufällig. −1, wenn alle verboten sind."""
    werte = np.where(gesperrt & (wert + delta >= bester), np.inf, delta)
    if not len(werte) or not np.isfinite(werte.min()):
        return -1
    kandidaten = np.flatnonzero(werte == werte.min())
    return int(kandidaten[rng.below(len(kandidaten))])


def paarsuche(v, k, lam, budget, seed=0, start=None):
    """Rückgabe: status 'gefunden' | 'budget', zuege, s_min (kleinstes erreichtes S), plan."""
    r = lam * (v - 1) // (k - 1)
    b = v * r // k
    rng = SplitMix64(seed)
    bloecke = np.array(start_zustand(v, k, b, rng) if start is None else start)
    nm_t = inzidenz(bloecke, v)
    p = abweichung(nm_t, lam)
    tausche = tauschliste(b, k)
    wert = float((np.triu(p, 1) ** 2).sum())
    bester = wert
    sperre = np.zeros((v, b), dtype=np.int64)       # sperre[x, j] > Zug: x darf nicht zurück in Block j
    zug = 0
    while wert > 0:
        if zug >= budget:
            return dict(status="budget", zuege=zug, s_min=int(bester), plan=None)
        zug += 1
        nummern, delta, a, c, j, h = tausch_aenderungen(bloecke, tausche, nm_t, p, k)
        gesperrt = (sperre[c, j] > zug) | (sperre[a, h] > zug)
        wahl = waehle_zug(delta, gesperrt, wert, bester, rng)
        if wahl < 0:
            continue
        t = nummern[wahl]
        x, m, y, n = (int(tausche[i][t]) for i in range(4))
        va, vc, alt = int(a[wahl]), int(c[wahl]), float(delta[wahl])
        d = nm_t[x] - nm_t[y]
        d[va] = d[vc] = 0.0
        p[vc] += d                                  # λ_cx ändert sich um d_x, λ_ax um −d_x
        p[:, vc] += d
        p[va] -= d
        p[:, va] -= d
        bloecke[x, m], bloecke[y, n] = vc, va
        nm_t[x, va] = 0
        nm_t[x, vc] = 1
        nm_t[y, vc] = 0
        nm_t[y, va] = 1
        sperre[va, x] = zug + SPERRE_MIN + rng.below(SPERRE_SPANNE)
        sperre[vc, y] = zug + SPERRE_MIN + rng.below(SPERRE_SPANNE)
        wert += alt
        bester = min(bester, wert)
    plan = [sorted(int(z) for z in zeile) for zeile in bloecke]
    return dict(status="gefunden", zuege=zug, s_min=0, plan=plan)
