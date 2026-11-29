"""Erzeugt pge_cpsat.json: CP-SAT als Vergleich auf ausgewählten Ordnungen, bei denen die eigenen Verfahren in den gemessenen
Einstellungen nicht oder nicht verlässlich finden (nur hier; die App braucht kein OR-Tools). Zeiten und Ausgänge hängen am
Rechner und an der CP-SAT-Version; kein Test hängt an ihnen.

  stufe2   Differenzmenge mit 0 und 1, n = 11, 13, 16
  stufe3   Vereinigung von Bahnen unter den Multiplikatoren, n = 23, 29, 31, ohne und mit vorab gewählter Bahn der 1
  gitter   Gitterform n = 8 als exakte Überdeckung der Punktpaare

Je Fall 3 Zufalls-Seeds zu 60 Sekunden, 8 Threads. Jede gefundene Menge bzw. Ebene wird gegen die Definition geprüft und
gespeichert.

Aufruf:  python tools/pge_make_cpsat.py            neu erzeugen (bis rund 30 Minuten)
         python tools/pge_make_cpsat.py --check    gespeicherte Funde gegen die Definition prüfen (ohne OR-Tools)
"""
import datetime
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pge_check as C  # noqa: E402
import pge_differenz as D  # noqa: E402
import pge_gitter as G  # noqa: E402
import pge_multiplikator as Mu  # noqa: E402

ZIEL = ROOT / "pge_cpsat.json"
LIMIT, SEEDS, THREADS = 60.0, (0, 1, 2), 8
FAELLE = [("stufe2", 11, False), ("stufe2", 13, False), ("stufe2", 16, False),
          ("stufe3", 23, False), ("stufe3", 23, True), ("stufe3", 29, False), ("stufe3", 29, True),
          ("stufe3", 31, False), ("stufe3", 31, True), ("gitter", 8, False)]


def modell_bahnen(n, teile, vorab):
    """Wähle Teile (Bahnen bzw. Einzelelemente), sodass jeder Rest ≠ 0 genau einmal als Differenz vorkommt."""
    from ortools.sat.python import cp_model

    v, k = n * n + n + 1, n + 1
    m = cp_model.CpModel()
    y = [m.NewBoolVar("") for _ in teile]
    m.Add(sum(len(t) * y[i] for i, t in enumerate(teile)) == k)
    for i in vorab:
        m.Add(y[i] == 1)
    treffer = [[] for _ in range(v)]
    for i, a in enumerate(teile):
        for x1 in a:
            for x2 in a:
                if x1 != x2:
                    treffer[(x1 - x2) % v].append(y[i])
        for j in range(i + 1, len(teile)):
            z = m.NewBoolVar("")
            m.AddImplication(z, y[i])
            m.AddImplication(z, y[j])
            m.AddBoolOr([y[i].Not(), y[j].Not(), z])
            for x1 in a:
                for x2 in teile[j]:
                    treffer[(x1 - x2) % v].append(z)
                    treffer[(x2 - x1) % v].append(z)
    for d in range(1, v):
        m.Add(sum(treffer[d]) == 1)
    return m, y


def loese(art, n, mit_eins, limit, seed):
    """Rückgabe (Fund oder None, CP-SAT-Status, Sekunden)."""
    from ortools.sat.python import cp_model

    v, k = n * n + n + 1, n + 1
    if art == "gitter":
        spalten, bedarf = G.gitter_kandidaten(n)
        m = cp_model.CpModel()
        x = [m.NewBoolVar("") for _ in spalten]
        je = [[] for _ in bedarf]
        for j, (_, z) in enumerate(spalten):
            for i, _ in z:
                je[i].append(x[j])
        for i, b in enumerate(bedarf):
            if b:
                m.AddExactlyOne(je[i])
    elif art == "stufe2":
        teile = [[a] for a in range(v)]
        m, x = modell_bahnen(n, teile, (0, 1))
    else:
        teile = [t for t in Mu.bahnen_unter(v, Mu.multiplikatoren(n)) if len(t) <= k]
        vorab = [next(i for i, t in enumerate(teile) if 1 in t)] if mit_eins else []
        m, x = modell_bahnen(n, teile, vorab)
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = limit
    s.parameters.num_workers = THREADS
    s.parameters.random_seed = seed
    t0 = time.perf_counter()
    st = s.Solve(m)
    dauer = time.perf_counter() - t0
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return None, s.StatusName(st), dauer
    if art == "gitter":
        fund = [list(range(n))] + [list(spalten[j][0]) for j in range(len(spalten)) if s.Value(x[j])]
    else:
        fund = sorted(a for i, t in enumerate(teile) if s.Value(x[i]) for a in t)
    assert fund_ist_gueltig(art, n, fund)
    return fund, s.StatusName(st), dauer


def fund_ist_gueltig(art, n, fund):
    if art == "gitter":
        return C.pruefe(n * n, n, 1, G.plan_aus_permutationen(n, [tuple(s) for s in fund]))
    return D.ist_differenzmenge(n * n + n + 1, fund)


def erzeuge(melde=print):
    import ortools

    zeilen = []
    kopf = dict(datum=datetime.date.today().isoformat(), loeser=f"CP-SAT {ortools.__version__}, {THREADS} Threads",
                limit_s=LIMIT, seeds=list(SEEDS))
    for art, n, mit_eins in FAELLE:
        status, dauern, fund = [], [], None
        for seed in SEEDS:
            f, st, dauer = loese(art, n, mit_eins, LIMIT, seed)
            status.append(st)
            if f is not None:
                dauern.append(dauer)
                fund = fund or f
        zeilen.append(dict(art=art, n=n, mit_eins=mit_eins, gefunden=len(dauern), laeufe=len(SEEDS), status=status,
                           median_s=round(statistics.median(dauern), 1) if dauern else None, fund=fund))
        melde(f"{art} {n} eins={mit_eins}: {len(dauern)}/{len(SEEDS)} {status}")
        ZIEL.write_text(json.dumps(dict(kopf, zeilen=zeilen), separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")


def pruefe_datei():
    daten = json.loads(ZIEL.read_text(encoding="utf-8"))
    n = 0
    for z in daten["zeilen"]:
        if z["fund"] is not None:
            assert fund_ist_gueltig(z["art"], z["n"], z["fund"]), (z["art"], z["n"])
            n += 1
        assert (z["fund"] is not None) == (z["gefunden"] > 0)
    return n


if __name__ == "__main__":
    if "--check" in sys.argv:
        print(f"--check: {pruefe_datei()} gespeicherte Funde erfüllen die Definition")
    else:
        erzeuge(lambda t: print(t, flush=True))
        print(f"geschrieben: {ZIEL}")
