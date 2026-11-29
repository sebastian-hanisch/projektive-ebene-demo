"""Erzeugt pge_tabellen.json mit den eigenen Verfahren (nur Standardbibliothek, keine Zeitgrenzen).

  gitter      Stufe 1: Gitterform n = 2..7 mit und ohne feste Diagonale; n = 8 mit 300 000 Knoten
  zweige      zweite Symmetriebrechung (Block durch (0,0)): n = 6 und n = 8 (je Zweig 100 000 Knoten)
  stufe2      zyklische Differenzmenge n = 2..13 und 16, Budget 5 000 000 Knoten; Zählung aller Mengen mit 0 und 1
  stufe3      Multiplikator, Budget 1 000 000 Knoten, ohne und mit vorab gewählter Bahn der 1
  stufe4      Singer-Menge je Primzahlpotenz bis 32
  paare8      Tabusuche auf den Paarzahlen für 2-(64,8,1) ohne Gruppe: 3 Zufalls-Seeds zu je 20 000 Zügen
  neustarts   dieselben Suchen der Stufen 1 bis 3 in gemischter Reihenfolge mit Neustarts (pge_neustart): feste
              Knotengrenze je Versuch, feste Höchstzahl der Versuche, je Fall feste Zufalls-Seeds. Gezählt wird, wie viele
              Seeds im Gesamtbudget der festen Reihenfolge finden und wie viele im vergrößerten Budget. Die Knotengrenzen je
              Versuch sind in einem Vorlauf mit den Zufalls-Seeds 101 bis 103 gewählt, die in der Messung nicht vorkommen.

Aufruf:  python tools/pge_make_tabellen.py                    neu erzeugen
         python tools/pge_make_tabellen.py --check            neu rechnen und vergleichen (Zeiten ausgenommen)
         --jobs N          die Läufe mit Neustarts auf N Prozesse verteilen (gleiches Ergebnis)
         --nur-neustarts   nur den Teil neustarts rechnen (mit --check: nur ihn vergleichen)
"""
import json
import multiprocessing
import sys
import time
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pge_check as C  # noqa: E402
import pge_differenz as D  # noqa: E402
import pge_gf as GF  # noqa: E402
import pge_gitter as G  # noqa: E402
import pge_multiplikator as Mu  # noqa: E402
import pge_neustart as NS  # noqa: E402
import pge_paarsuche as Paare  # noqa: E402
import pge_singer as S  # noqa: E402

ZIEL = ROOT / "pge_tabellen.json"
ORDNUNGEN_STUFE2 = (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 16)
ORDNUNGEN_STUFE3 = (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 16, 17, 19, 23, 25, 27, 29, 31, 32)
BUDGET = dict(gitter_klein=10_000_000, gitter8=300_000, zweige=100_000, stufe2=5_000_000, stufe3=1_000_000, paare8=20_000,
              neustart_grenze_1=1_000, neustart_grenze_2=1_000, neustart_grenze_3=2_000, neustart_faktor_mehr=3)
SEEDS_PAARE = (0, 1, 2)
ZAEHLEN = (2, 3, 4, 5, 7, 8)
# Läufe mit Neustarts: je Stufe Zufalls-Seeds, das Gesamtbudget der festen Reihenfolge und die Ordnungen. Ausgelassen sind die
# Ordnungen, für die auf dieser Stufe nichts zu finden ist (Stufe 1: 6; Stufen 2 und 3: 6, 10, 12). Stufe 1 hat weniger
# Zufalls-Seeds, weil ein Knoten dort in Zufallsreihenfolge teuer ist (bei jedem Knoten werden alle offenen Zeilen geprüft).
SEEDS_NEUSTART = {1: (1, 2, 3), 2: (1, 2, 3, 4, 5), 3: (1, 2, 3, 4, 5)}
NEUSTART_GESAMT = {1: BUDGET["gitter8"], 2: BUDGET["stufe2"], 3: BUDGET["stufe3"]}
NEUSTART_ORDNUNGEN = {1: (2, 3, 4, 5, 7, 8), 2: (2, 3, 4, 5, 7, 8, 9, 11, 13, 16),
                      3: (2, 3, 4, 5, 7, 8, 9, 11, 13, 16, 17, 19, 23, 25, 27, 29, 31, 32)}


def gitter_zeile(n, budget, diagonale=True):
    e = G.gitter_suche(n, budget, diagonale_fest=diagonale)
    if e["plan"]:
        assert C.pruefe(n * n, n, 1, e["plan"])
    return dict(n=n, diagonale_fest=diagonale, status=e["status"], knoten=e["knoten"], kandidaten=e["kandidaten"],
                zeilen=e["zeilen"], budget=budget)


def zweig_zeilen(n, budget):
    out = []
    for s in G.zweite_gerade_vertreter(n):
        e = G.gitter_suche(n, budget, vorab=(s,))
        if e["plan"]:
            assert C.pruefe(n * n, n, 1, e["plan"])
        out.append(dict(n=n, s=list(s), typ=list(G.zykeltyp(s, ohne=(0,))), status=e["status"], knoten=e["knoten"], budget=budget))
    return out


def neustart_faelle():
    """Alle Fälle (Stufe, Ordnung, Bahn der 1 vorab) der Läufe mit Neustarts, in der Reihenfolge der Datei."""
    return [(stufe, n, eins) for stufe, ordnungen in NEUSTART_ORDNUNGEN.items() for n in ordnungen
            for eins in ((False, True) if stufe == 3 else (False,))]


def neustart_versuche(stufe):
    """(Höchstzahl der Versuche im Budget der festen Reihenfolge, Höchstzahl im vergrößerten Budget)."""
    gleich = NEUSTART_GESAMT[stufe] // BUDGET[f"neustart_grenze_{stufe}"]
    return gleich, gleich * BUDGET["neustart_faktor_mehr"]


def fund_ist_gueltig(stufe, n, fund):
    """Der Fund gegen die Definition: Stufe 1 ein affiner Plan, sonst eine Differenzmenge und ihre projektive Ebene."""
    if stufe == 1:
        return C.pruefe(n * n, n, 1, fund)
    v = n * n + n + 1
    return len(fund) == n + 1 and D.ist_differenzmenge(v, fund) and C.pruefe(v, n + 1, 1, D.verschiebungen(v, fund))


@lru_cache(maxsize=1)
def _versuch(stufe, n, mit_eins):
    if stufe == 1:
        return NS.versuch_gitter(n)
    if stufe == 2:
        return NS.versuch_zyklisch(n)
    return NS.versuch_multiplikator(n, mit_eins)


def neustart_lauf(auftrag):
    """Ein Lauf (Stufe, Ordnung, Vorwahl, Zufalls-Seed) bis zum Fund oder bis zur Höchstzahl der Versuche; jeder Fund wird
    gegen die Definition geprüft."""
    stufe, n, mit_eins, seed = auftrag
    e = NS.neustarts(_versuch(stufe, n, mit_eins), seed, BUDGET[f"neustart_grenze_{stufe}"], neustart_versuche(stufe)[1])
    if e["status"] == "gefunden":
        assert fund_ist_gueltig(stufe, n, e["fund"]), auftrag
    return auftrag, e


def neustart_zeile(stufe, n, mit_eins, ergebnisse):
    """Eine Zeile der Datei aus den Läufen aller Zufalls-Seeds; gespeichert wird der Fund des ersten Seeds, der findet."""
    gleich, mehr = neustart_versuche(stufe)
    laeufe = [dict(seed=seed, status=e["status"], versuch=e["versuch"], knoten=e["knoten"]) for seed, e in ergebnisse]
    fund = next((e["fund"] for _, e in ergebnisse if e["status"] == "gefunden"), None)
    return dict(stufe=stufe, n=n, mit_eins=mit_eins, grenze=BUDGET[f"neustart_grenze_{stufe}"], versuche_gleich=gleich,
                versuche_mehr=mehr, laeufe=laeufe, fund=fund)


def neustart_zeilen(jobs=1, melde=print):
    auftraege = [(*fall, seed) for fall in neustart_faelle() for seed in SEEDS_NEUSTART[fall[0]]]
    fertig = {}

    def sammle(ergebnisse):
        for auftrag, e in ergebnisse:
            fertig[auftrag] = e
            melde(f"neustarts {len(fertig)}/{len(auftraege)} Stufe {auftrag[0]} n {auftrag[1]} eins {auftrag[2]} seed "
                  f"{auftrag[3]}: {e['status']} Versuch {e['versuch']} Knoten {e['knoten']}")

    if jobs > 1:
        with multiprocessing.Pool(jobs) as pool:
            sammle(pool.imap_unordered(neustart_lauf, auftraege, chunksize=1))
    else:
        sammle(map(neustart_lauf, auftraege))
    return [neustart_zeile(*fall, [(seed, fertig[(*fall, seed)]) for seed in SEEDS_NEUSTART[fall[0]]])
            for fall in neustart_faelle()]


def paare8_zeile(seed):
    e = Paare.paarsuche(64, 8, 1, BUDGET["paare8"], seed)
    if e["plan"]:
        assert C.pruefe(64, 8, 1, e["plan"])
    return dict(seed=seed, status=e["status"], zuege=e["zuege"], s_min=e["s_min"], budget=BUDGET["paare8"])


def stufe2_zeile(n):
    v, k = n * n + n + 1, n + 1
    t0 = time.perf_counter()
    e = D.dm_suche(v, k, BUDGET["stufe2"])
    if e["d"]:
        assert D.ist_differenzmenge(v, e["d"])
    return dict(n=n, status=e["status"], knoten=e["knoten"], d=e["d"], zeit_grob=round(time.perf_counter() - t0, 1))


def stufe3_zeile(n, mit_eins):
    t0 = time.perf_counter()
    e = Mu.multiplikator_suche(n, BUDGET["stufe3"], mit_eins=mit_eins)
    if e["d"]:
        assert D.ist_differenzmenge(n * n + n + 1, e["d"])
    return dict(n=n, mit_eins=mit_eins, status=e["status"], knoten=e["knoten"], d=e["d"], bahnen=e["bahnen"],
                groessen=e["groessen"], zeit_grob=round(time.perf_counter() - t0, 1))


def erzeuge(melde=print, jobs=1):
    daten = dict(budgets=BUDGET)
    daten["gitter"] = [gitter_zeile(n, BUDGET["gitter_klein"], d) for n in range(2, 8) for d in (True, False)]
    melde("gitter 2..7")
    t0 = time.perf_counter()
    daten["gitter"].append(gitter_zeile(8, BUDGET["gitter8"]))
    melde(f"gitter 8: {daten['gitter'][-1]['status']} ({time.perf_counter() - t0:.0f} s)")
    daten["zweige"] = zweig_zeilen(6, BUDGET["gitter_klein"]) + zweig_zeilen(8, BUDGET["zweige"])
    melde("zweige")
    daten["paare8"] = []
    for seed in SEEDS_PAARE:
        daten["paare8"].append(paare8_zeile(seed))
        melde(f"paare8 seed {seed}: {daten['paare8'][-1]['status']} S_min {daten['paare8'][-1]['s_min']}")
    daten["stufe2"] = []
    for n in ORDNUNGEN_STUFE2:
        daten["stufe2"].append(stufe2_zeile(n))
        melde(f"stufe2 {n}: {daten['stufe2'][-1]['status']} {daten['stufe2'][-1]['knoten']}")
    daten["zaehlung"] = []
    for n in ZAEHLEN:
        e = D.dm_suche(n * n + n + 1, n + 1, BUDGET["stufe2"], alle=True)
        daten["zaehlung"].append(dict(n=n, anzahl=e["anzahl"], knoten=e["knoten"]))
    melde("zaehlung")
    daten["stufe3"] = []
    for n in ORDNUNGEN_STUFE3:
        daten["stufe3"].append(stufe3_zeile(n, False))
        melde(f"stufe3 {n}: {daten['stufe3'][-1]['status']} {daten['stufe3'][-1]['knoten']}")
        if daten["stufe3"][-1]["status"] != "unmoeglich":
            daten["stufe3"].append(stufe3_zeile(n, True))
            melde(f"stufe3 {n} mit Bahn der 1: {daten['stufe3'][-1]['status']} {daten['stufe3'][-1]['knoten']}")
    daten["stufe4"] = [dict(n=q, d=S.singer(q), p=GF.PRIMZAHLPOTENZ[q][0], e=GF.PRIMZAHLPOTENZ[q][1]) for q in GF.PRIMZAHLPOTENZ]
    daten["polynome"] = [dict(p=p, grad=g, unten=list(GF.suche_polynom(p, g))) for p, g in sorted(GF.POLYNOME)]
    melde("stufe4 und Polynome")
    daten["neustarts"] = neustart_zeilen(jobs, melde)
    return daten


def ohne_zeit(x):
    if isinstance(x, dict):
        return {k: ohne_zeit(v) for k, v in x.items() if k != "zeit_grob"}
    if isinstance(x, list):
        return [ohne_zeit(v) for v in x]
    return x


def main(argumente):
    jobs = int(argumente[argumente.index("--jobs") + 1]) if "--jobs" in argumente else 1
    nur = "--nur-neustarts" in argumente

    def melde(t):
        print(t, flush=True)

    if nur:
        daten = dict(budgets=BUDGET, neustarts=neustart_zeilen(jobs, melde))
    else:
        daten = erzeuge(melde, jobs)
    daten = json.loads(json.dumps(daten))
    if "--check" in argumente:
        alt = json.loads(ZIEL.read_text(encoding="utf-8"))
        if nur:
            alt = {k: alt[k] for k in daten}
        gleich = ohne_zeit(alt) == ohne_zeit(daten)
        was = "der Teil neustarts der gespeicherten Datei" if nur else "die gespeicherte Datei"
        print(f"--check: {was} stimmt überein" if gleich else "--check: ABWEICHUNG")
        return 0 if gleich else 1
    if nur:
        daten = dict(json.loads(ZIEL.read_text(encoding="utf-8")), **daten)
    ZIEL.write_text(json.dumps(daten, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    print(f"geschrieben: {ZIEL}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
