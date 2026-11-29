"""Auswertung: Rechnungen der Experimente, gespeicherte Tabellen und die Verdikte als reine Funktionen (Art, Text)."""
import json
from itertools import combinations
from pathlib import Path

import pge_check as Check
import pge_constants as C
import pge_differenz as D
import pge_ebene as Ebene
import pge_gf as GF
import pge_gitter as Gitter
import pge_karten as Karten
import pge_multiplikator as Mu
import pge_singer as Singer

ORDNER = Path(__file__).resolve().parent


def lade(name):
    return json.loads((ORDNER / name).read_text(encoding="utf-8"))


def zahl(n):
    """Ganze Zahl mit Punkt als Tausendertrennzeichen."""
    return f"{n:,}".replace(",", ".")


def v_von(n):
    return n * n + n + 1


# ------------------------------------------------------------------ Ebenen zum Anzeigen


def zyklische_ebene(q):
    """Die Ebene aus der Singer-Menge: Karte t = D + t. Dieselbe Menge in allen Ansichten."""
    d = Singer.singer(q)
    return d, D.verschiebungen(v_von(q), d)


# ------------------------------------------------------------------ Die Leiter


def stufe_angeboten(n, stufe):
    """Leerer Text, wenn die App die Stufe für n anbietet, sonst der Grund."""
    if stufe == 1 and n > C.GITTER_MAX:
        return f"Die Gitterform zählt alle {n}! Permutationen auf; die App bietet sie bis n = {C.GITTER_MAX} an."
    if stufe == 2 and n > C.ZYKLISCH_MAX:
        return f"Die Suche nur mit zyklischer Gruppe bietet die App bis n = {C.ZYKLISCH_MAX} an."
    if stufe == 4 and not GF.ist_primzahlpotenz(n):
        return (f"Für n = {n} gibt es hier **keine Formel**: {n} ist keine Primzahlpotenz. Das heißt nicht, dass es keine Ebene "
                "gibt.")
    return ""


def budget_deckel(n, stufe, budget):
    deckel = C.BUDGET_DECKEL.get((stufe, n), C.BUDGET_DECKEL.get(stufe))
    return min(budget, deckel) if deckel else budget


def schaetze_sekunden(n, stufe, budget, mit_eins, tabellen):
    """Grobe Dauer aus der gespeicherten Messung: Knoten bis zum Ende (höchstens das Budget) geteilt durch die Rate."""
    if stufe == 4:
        return 0.0
    if stufe == 1:
        zeile = next((z for z in tabellen["gitter"] if z["n"] == n and z["diagonale_fest"]), None)
    elif stufe == 2:
        zeile = next((z for z in tabellen["stufe2"] if z["n"] == n), None)
    else:
        zeile = next((z for z in tabellen["stufe3"] if z["n"] == n and z["mit_eins"] == mit_eins), None)
        if zeile is None:       # mit Vorwahl nicht gemessen, weil schon ohne sie keine Auswahl passt
            zeile = next((z for z in tabellen["stufe3"] if z["n"] == n and z["status"] == "unmoeglich"), None)
    knoten = budget
    if zeile and zeile["status"] != "budget":
        knoten = min(budget, zeile["knoten"])
    rate = C.RATE[stufe] if not (stufe == 1 and n < 8) else 200 * C.RATE[1]
    return knoten / rate


def leiter(n, stufe, budget, mit_eins=False):
    """Eine Stufe für die Ordnung n rechnen. Rückgabe dict(status, knoten, d, plan, geprueft, art).
    status: gefunden | unmoeglich | budget | ohne_fund. plan: affine (Stufe 1) oder projektive Blöcke, immer geprüft."""
    v, k = v_von(n), n + 1
    e = dict(n=n, stufe=stufe, budget=budget, mit_eins=mit_eins, d=None, plan=None, geprueft=False, art=None)
    if stufe == 1:
        r = Gitter.gitter_suche(n, budget)
        e.update(status=r["status"], knoten=r["knoten"])
        if r["plan"] is not None:
            e.update(plan=r["plan"], art="affin", geprueft=Check.pruefe(n * n, n, 1, r["plan"]))
        return e
    if stufe == 2:
        r = D.dm_suche(v, k, budget)
        e.update(status=r["status"], knoten=r["knoten"], d=r["d"])
    elif stufe == 3:
        r = Mu.multiplikator_suche(n, budget, mit_eins=mit_eins)
        e.update(status=r["status"], knoten=r["knoten"], d=r["d"], bahnen=r["bahnen"], groessen=r["groessen"],
                 grund=r.get("grund"))
    else:
        d = Singer.singer(n)
        e.update(status="gefunden", knoten=0, d=d)
    if e["d"] is not None:
        plan = D.verschiebungen(v, e["d"])
        e.update(plan=plan, art="projektiv", geprueft=D.ist_differenzmenge(v, e["d"]) and Check.pruefe(v, k, 1, plan))
    return e


def messung_je_stufe(n, tabellen):
    """Was die gespeicherte Messung in fester Reihenfolge je Stufe für n fand: {Stufe: (Status, Knoten oder None, Zusatz)}."""
    out = {}
    gitter = next((z for z in tabellen["gitter"] if z["n"] == n and z["diagonale_fest"]), None)
    if gitter:
        out[1] = (gitter["status"], gitter["knoten"], f"Budget {zahl(gitter['budget'])}")
    z2 = next((z for z in tabellen["stufe2"] if z["n"] == n), None)
    if z2:
        out[2] = (z2["status"], z2["knoten"], f"Budget {zahl(tabellen['budgets']['stufe2'])}")
    ohne = next((z for z in tabellen["stufe3"] if z["n"] == n and not z["mit_eins"]), None)
    mit = next((z for z in tabellen["stufe3"] if z["n"] == n and z["mit_eins"]), None)
    if ohne:
        out[3] = (ohne["status"], ohne["knoten"], f"Budget {zahl(tabellen['budgets']['stufe3'])}")
        if ohne["status"] == "budget" and mit and mit["status"] == "gefunden":
            out[3] = ("gefunden", mit["knoten"], "nur mit vorab gewählter Bahn der 1")
    if GF.ist_primzahlpotenz(n):
        out[4] = ("gefunden", None, "ohne Suche")
    return out


STATUSTEXT = {"gefunden": "gefunden", "unmoeglich": "unmöglich (vollständig)", "budget": "Budget aufgebraucht",
              "ohne_fund": "kein Fund (kein Beweis)"}


# ------------------------------------------------------------------ Zufallsreihenfolge mit Neustarts (gespeichert)


def neustart_zeile(stufe, n, mit_eins, tabellen):
    """Die gespeicherte Zeile mit Neustarts zu Stufe, Ordnung und Vorwahl, oder None."""
    return next((z for z in tabellen.get("neustarts", []) if (z["stufe"], z["n"], z["mit_eins"]) == (stufe, n, mit_eins)), None)


def neustart_treffer(zeile):
    """(Zufalls-Seeds mit Fund im Budget der festen Reihenfolge, mit Fund im vergrößerten Budget, Zahl der Zufalls-Seeds)."""
    funde = [lauf for lauf in zeile["laeufe"] if lauf["status"] == "gefunden"]
    return sum(lauf["versuch"] <= zeile["versuche_gleich"] for lauf in funde), len(funde), len(zeile["laeufe"])


def neustart_budgets(zeile):
    """(Knoten im Budget der festen Reihenfolge, Knoten im vergrößerten Budget) je Zufalls-Seed."""
    return zeile["grenze"] * zeile["versuche_gleich"], zeile["grenze"] * zeile["versuche_mehr"]


ZAHLWORT = {3: "drei", 5: "fünf"}
NUR_EINSTELLUNG = "Das gilt für diese Knotengrenze je Versuch und diese Zufalls-Seeds; es ist keine Grenze der Stufe."


def keiner_der_seeds(seeds):
    return f"bei keinem der {ZAHLWORT.get(seeds, seeds)} Zufalls-Seeds"


def treffer_satz(zeile):
    """„bei k von s Zufalls-Seeds in höchstens B Knoten und bei m von s in höchstens M“; ohne Treffer „bei keinem der s
    Zufalls-Seeds“, damit der Satz nicht weiter reicht als die gemessenen Zufalls-Seeds."""
    gleich, mehr, seeds = neustart_treffer(zeile)
    b_gleich, b_mehr = neustart_budgets(zeile)
    if not mehr:
        return f"{keiner_der_seeds(seeds)}, auch nicht in {zahl(b_mehr)} Knoten je Zufalls-Seed"
    anteil = f"bei {gleich} von {seeds} Zufalls-Seeds" if gleich else keiner_der_seeds(seeds)
    return f"{anteil} in höchstens {zahl(b_gleich)} Knoten und bei {mehr} von {seeds} in höchstens {zahl(b_mehr)}"


def nicht_jeder_seed(zeile):
    """True, wenn nicht jeder Zufalls-Seed im Budget der festen Reihenfolge fand."""
    gleich, _, seeds = neustart_treffer(zeile)
    return gleich < seeds


def neustart_satz(stufe, n, mit_eins, tabellen):
    """Ein Satz zu derselben Stufe mit Zufallsreihenfolge und Neustarts (leer, wenn nichts gespeichert ist)."""
    zeile = neustart_zeile(stufe, n, mit_eins, tabellen)
    if not zeile:
        return ""
    if all(lauf["status"] in ("ohne_fund", "unmoeglich") for lauf in zeile["laeufe"]):
        return "Der Baum ist damit ganz durchsucht; eine andere Reihenfolge ändert daran nichts."
    text = (f"Dieselbe Suche in Zufallsreihenfolge mit Neustarts ({zahl(zeile['grenze'])} Knoten je Versuch) findet sie in der "
            f"gespeicherten Messung {treffer_satz(zeile)}.")
    return f"{text} {NUR_EINSTELLUNG}" if nicht_jeder_seed(zeile) else text


def neustart_multiplikator_satz(n, tabellen):
    """Stufe 3 mit Neustarts, ohne und mit vorab gewählter Bahn der 1 (leer, wenn nichts gespeichert ist)."""
    ohne = neustart_zeile(3, n, False, tabellen)
    mit = neustart_zeile(3, n, True, tabellen)
    if not ohne:
        return ""
    text = (f"**Zufallsreihenfolge mit Neustarts** ({zahl(ohne['grenze'])} Knoten je Versuch), ohne Vorwahl: Fund "
            f"{treffer_satz(ohne)}.")
    gemessen = [ohne]
    if mit and any(lauf["status"] != "ohne_fund" for lauf in mit["laeufe"]):
        text += f" Mit Bahn der 1: Fund {treffer_satz(mit)}."
        gemessen.append(mit)
    elif mit:
        text += " Mit Bahn der 1 findet dort keine Reihenfolge etwas."      # Baum ganz durchsucht
    if any(nicht_jeder_seed(z) for z in gemessen):
        text += f" {NUR_EINSTELLUNG}"
    return text


def neustart_zelle(zeile, welches):
    """Zelle der Tabelle: „k von s Zufalls-Seeds“; welches = 0 (gleiches Budget) oder 1 (vergrößertes)."""
    if zeile is None:
        return "–"
    return f"{neustart_treffer(zeile)[welches]} von {len(zeile['laeufe'])} Zufalls-Seeds"


def messung_zeilen(n, tabellen):
    """Die Zeilen der Tabelle „gespeicherte Messung“: je Stufe (Stufe 3 getrennt ohne und mit Bahn der 1) die feste
    Reihenfolge und daneben die Zufallsreihenfolge mit Neustarts."""
    faktor = tabellen["budgets"]["neustart_faktor_mehr"]
    zeilen = []

    def zeile(name, fest, neu):
        status, knoten, budget = fest
        zeilen.append({"Stufe": name, "Feste Reihenfolge": status, "Knoten": knoten, "Budget": budget,
                       "Neustarts, gleiches Budget": neustart_zelle(neu, 0),
                       f"Neustarts, {faktor}-faches Budget": neustart_zelle(neu, 1)})

    gespeichert = {
        1: [(False, next((z for z in tabellen["gitter"] if z["n"] == n and z["diagonale_fest"]), None))],
        2: [(False, next((z for z in tabellen["stufe2"] if z["n"] == n), None))],
        3: [(eins, next((z for z in tabellen["stufe3"] if z["n"] == n and z["mit_eins"] == eins), None))
            for eins in (False, True)],
    }
    for stufe, eintraege in gespeichert.items():
        for eins, z in eintraege:
            name = C.STUFEN_NAMEN[stufe] + (", Bahn der 1 vorab" if eins else "")
            if z is None:
                if not eins:
                    zeile(name, ("nicht gerechnet", "–", "–"), None)
                continue
            budget = zahl(z["budget"] if stufe == 1 else tabellen["budgets"][f"stufe{stufe}"])
            zeile(name, (STATUSTEXT[z["status"]], zahl(z["knoten"]), budget), neustart_zeile(stufe, n, eins, tabellen))
    formel = GF.ist_primzahlpotenz(n)
    zeile(C.STUFEN_NAMEN[4], ("gefunden" if formel else "keine Formel", "ohne Suche" if formel else "–", "–"), None)
    return zeilen


def gegner8_text(tabellen):
    """Die weiteren gespeicherten Versuche ohne Gruppe für n = 8, mit Ausgang jedes Verfahrens."""
    zw = [z for z in tabellen["zweige"] if z["n"] == 8]
    ns = neustart_zeile(1, 8, False, tabellen)
    paare = tabellen["paare8"]
    funde = []
    if any(z["status"] == "gefunden" for z in zw):
        funde.append("die zweite Symmetriebrechung")
    if neustart_treffer(ns)[1]:
        funde.append("die Neustarts")
    if any(z["status"] == "gefunden" for z in paare):
        funde.append("die Paarzahlsuche")
    versucht = (f"zweite Symmetriebrechung in {len(zw)} Zweigen zu je {zahl(zw[0]['budget'])} Knoten, Zufallsreihenfolge mit "
                f"Neustarts bei {len(ns['laeufe'])} Zufalls-Seeds zu je höchstens {zahl(neustart_budgets(ns)[1])} Knoten "
                f"({zahl(ns['grenze'])} je Versuch) und {len(paare)} Läufe der Tabusuche auf den Paarzahlen zu je "
                f"{zahl(paare[0]['budget'])} Zügen")
    if funde:
        return f"Weitere gespeicherte Versuche für n = 8 ohne Gruppe: {versucht}. Gefunden hat: {', '.join(funde)}."
    return (f"Weitere gespeicherte Versuche für n = 8 ohne Gruppe, alle ohne Fund: {versucht}. Das gilt für diese Einstellungen; "
            "es ist keine Grenze der Stufe 1.")


def naechste_stufe_mit_fund(n, stufe, tabellen):
    """Die nächsthöhere Stufe, die in der gespeicherten Messung einen Plan fand, samt Angabe, womit: (Stufe, Zusatz) oder
    None. Zählt feste Reihenfolge und Zufallsreihenfolge mit Neustarts."""
    je = messung_je_stufe(n, tabellen)
    for s in (2, 3, 4):
        if s <= stufe:
            continue
        if s == 4 and 4 in je:
            return s, "ohne Suche"
        if s in je and je[s][0] == "gefunden":
            vorwahl = " mit vorab gewählter Bahn der 1" if je[s][2].startswith("nur mit") else ""
            return s, "in fester Reihenfolge" + vorwahl
        zeile = neustart_zeile(s, n, False, tabellen)
        if zeile and neustart_treffer(zeile)[1]:
            return s, f"mit Zufallsreihenfolge und Neustarts ({zahl(zeile['grenze'])} Knoten je Versuch) {treffer_satz(zeile)}"
    return None


def verdict_leiter(e, tabellen):
    """Verdikt zu einer Stufe (Art, Text). Aussagen zur Existenz kommen nur aus vollständiger Gitterform oder aus Sätzen."""
    n, stufe = e["n"], e["stufe"]
    if e["status"] == "gefunden":
        if not e["geprueft"]:
            return "error", "Der gefundene Plan besteht die Prüfung nicht."
        if n <= 5 and stufe < 4:
            return "info", (f"**Gefunden** nach {zahl(e['knoten'])} Knoten. Ohne die Vorwahl der 1 löst jede Stufe in fester "
                            f"Reihenfolge Ordnung {n} sofort; hier macht die Vorgabe keinen sichtbaren Unterschied.")
        if stufe == 4:
            return "success", f"**Gefunden** ohne Suche: Die Formel liefert die Ebene der Ordnung {n} über GF({n}), geprüft."
        return "success", (f"**Gefunden** in fester Reihenfolge nach {zahl(e['knoten'])} Knoten ({C.EINHEIT[stufe]}), gegen die "
                           "Definition geprüft.")
    if e["status"] == "unmoeglich":
        if stufe == 1:
            return "warning", (f"**Es gibt keine Ebene der Ordnung {n}:** vollständig durchsucht ({zahl(e['knoten'])} Knoten). Die "
                               "Gitterform verliert keine affine Ebene (siehe Formeln), und eine projektive Ebene ergäbe eine affine.")
        grund = ("Keine Auswahl ganzer Bahnen hat die richtige Größe." if e.get("grund") == "teilsumme"
                 else f"vollständig durchsucht ({zahl(e['knoten'])} Knoten).")
        return "warning", (f"**Keine zyklische Ebene der Ordnung {n}:** {grund} Das sagt nichts darüber, ob es **überhaupt** eine "
                           "Ebene dieser Ordnung gibt.")
    # Die Überschrift spricht vom Lauf, nicht von der Existenz: die kann längst entschieden sein (n = 8, n = 10)
    if e["status"] == "ohne_fund":
        kopf = ("**Dieser Lauf entscheidet nichts:** Mit vorab gewählter Bahn der 1 in fester Reihenfolge kein Fund; das ist "
                "kein Beweis, dass es keine zyklische Ebene gibt.")
    else:
        kopf = (f"**Dieser Lauf entscheidet nichts:** Das Budget von {zahl(e['budget'])} Knoten ist in fester Reihenfolge "
                "aufgebraucht.")
    teile = [kopf, neustart_satz(stufe, n, bool(e.get("mit_eins")), tabellen)]
    ziel = naechste_stufe_mit_fund(n, stufe, tabellen)
    if stufe > 1 and keine_zyklische(n, tabellen):
        teile.append("Stufe 3 zeigt für diese Ordnung, dass es keine zyklische Ebene gibt.")
        if n == 10:
            teile.append("Eine Ebene der Ordnung 10 gibt es überhaupt nicht (Experiment 5).")
    elif ziel:
        teile.append(f"In der gespeicherten Messung findet {C.STUFEN_NAMEN[ziel[0]]} diese Ordnung {ziel[1]}.")
    else:
        teile.append("Für die höheren Stufen ist für diese Ordnung auch kein Fund gespeichert; das sagt nur etwas über die "
                     "gemessenen Einstellungen.")
    return "info", " ".join(t for t in teile if t)


def keine_zyklische(n, tabellen):
    """True, wenn die gespeicherte Stufe 3 (ohne Vorwahl) für n beweist, dass es keine zyklische Ebene gibt."""
    return any(z["n"] == n and not z["mit_eins"] and z["status"] == "unmoeglich" for z in tabellen["stufe3"])


# ------------------------------------------------------------------ Karten


def karten_rechnung(n, weg):
    """Die zyklische Ebene der Ordnung n als Kartenspiel; die Karten mit Nummern in `weg` (0-basiert) fehlen."""
    _, karten = zyklische_ebene(n)
    v = v_von(n)
    rest = Karten.ohne_karten(karten, weg)
    zurueck = Karten.ergaenze_karten(rest, n)
    return dict(n=n, v=v, karten=karten, rest=rest, weg=sorted(weg), gemeinsam=Karten.gemeinsame_symbole(rest),
                haeufig=Karten.haeufigkeiten(rest, v), fehlend=Karten.fehlende_symbolpaare(rest, v),
                zurueck_ok=zurueck == sorted(karten[j] for j in weg), zurueck=zurueck)


def verdict_karten(e):
    if e["gemeinsam"] != [1]:
        return "error", "Zwei Karten teilen nicht genau ein Symbol."
    if not e["weg"]:
        return "success", (f"**Vollständig:** Je zwei der {e['v']} Karten teilen genau ein Symbol, jedes Symbol steht auf "
                           f"{e['n'] + 1} Karten, und je zwei Symbole stehen auf genau einer Karte.")
    teile = ", ".join(f"{anz} Symbole {h}-mal" if anz != 1 else f"ein Symbol {h}-mal" for h, anz in e["haeufig"].items())
    anzahl = "die fehlende Karte" if len(e["weg"]) == 1 else "beide fehlenden Karten"
    schluss = (f"Daraus lässt sich {anzahl} eindeutig zurückgewinnen." if len(e["weg"]) == 1 else
               f"Daraus lassen sich {anzahl} eindeutig zurückgewinnen.")
    if not e["zurueck_ok"]:
        return "error", "Die Rückgewinnung ist fehlgeschlagen."
    return "success", (f"**Je zwei der {len(e['rest'])} übrigen Karten teilen weiter genau ein Symbol.** Die Symbole kommen so oft "
                       f"vor: {teile}. {zahl(e['fehlend'])} Symbolpaare stehen auf keiner Karte mehr zusammen. {schluss}")


# ------------------------------------------------------------------ Rechnen in GF(q)


def gf_rechnung(q, modulo):
    add, mal = GF.modulo_tafeln(q) if modulo else GF.tafeln(q)
    geraden = Ebene.affine_geraden(add, mal)
    doppelt, nie = Ebene.paardeckung(q * q, geraden)
    fehler = GF.koerperfehler(add, mal)
    p, e = GF.PRIMZAHLPOTENZ[q]
    return dict(q=q, modulo=modulo, primzahl=e == 1, add=add, mal=mal, koerper=not fehler, nullteiler=GF.nullteiler(mal),
                doppelt=doppelt, nie=nie, geraden=geraden, plan_ok=Check.pruefe(q * q, q, 1, geraden))


def verdict_gf(r):
    q = r["q"]
    if r["modulo"] and r["primzahl"]:
        return "info", f"Für die Primzahl {q} ist Rechnen modulo {q} ein Körper; der Schalter ändert nichts."
    if r["modulo"]:
        a, b = r["nullteiler"]
        return "warning", (f"**Kein Körper:** {a}·{b} = 0 modulo {q}. Die {q * q + q} Mengen y = m·x + c und x = c decken "
                           f"{zahl(r['doppelt'])} Punktpaare doppelt oder öfter und {zahl(r['nie'])} nie; das ist keine Ebene.")
    if not (r["koerper"] and r["plan_ok"]):
        return "error", "Die Tafeln sind kein Körper."
    wie = "Rechnen modulo p" if r["primzahl"] else "Rechnen mit Polynomen modulo einem primitiven Polynom"
    return "success", (f"**GF({q}) ist ein Körper** ({wie}): Die {q * q + q} Geraden bilden eine affine Ebene, jedes Punktpaar "
                       "liegt auf genau einer (geprüft).")


# ------------------------------------------------------------------ Multiplikator


def multiplikator_info(n):
    v, k = v_von(n), n + 1
    faktoren = Mu.multiplikatoren(n)
    bahnen = Mu.bahnen_unter(v, faktoren)
    groessen = sorted(len(t) for t in bahnen)
    return dict(n=n, v=v, k=k, faktoren=faktoren, bahnen=bahnen, groessen=groessen,
                teilsumme=Mu.teilsumme_moeglich(groessen, k))


def kandidaten_aufzaehlen(info, grenze=200_000):
    """Alle Vereinigungen ganzer Bahnen mit k Elementen (None, wenn es mehr als `grenze` wären) und davon die Differenzmengen."""
    k = info["k"]
    teile = [t for t in info["bahnen"] if len(t) <= k]
    ergebnis = []

    def baue(ab, d):
        if len(d) == k:
            ergebnis.append(sorted(d))
            return len(ergebnis) <= grenze
        for i in range(ab, len(teile)):
            if len(d) + len(teile[i]) <= k and not baue(i + 1, d + teile[i]):
                return False
        return True

    if not baue(0, []):
        return None, None
    return ergebnis, [d for d in ergebnis if D.ist_differenzmenge(info["v"], d)]


def verdict_multiplikator(info, kandidaten, treffer, tabellen, cpsat):
    """Verdikt zu Experiment 4."""
    n = info["n"]
    ohne = next(z for z in tabellen["stufe3"] if z["n"] == n and not z["mit_eins"])
    mit = next((z for z in tabellen["stufe3"] if z["n"] == n and z["mit_eins"]), None)
    laenge = max(info["groessen"])
    if not info["teilsumme"]:
        return "warning", (f"**Keine zyklische Ebene der Ordnung {n}:** Aus den Bahnen (Größen "
                           f"{', '.join(map(str, info['groessen']))}) lässt sich keine Menge mit {info['k']} Elementen bilden. "
                           "Mehr sagt der Satz nicht.")
    if kandidaten is not None and len(kandidaten) <= 20:
        alle = "alle gehen" if len(treffer) == len(kandidaten) else f"{len(treffer)} davon gehen"
        return "success", (f"**{len(kandidaten)} Kandidaten** (Vereinigungen ganzer Bahnen mit {info['k']} Elementen), {alle}: "
                           "Jede ist eine Differenzmenge." if len(treffer) == len(kandidaten) else
                           f"**{len(kandidaten)} Kandidaten**, {alle} als Differenzmengen.")
    if ohne["status"] == "gefunden":
        text = (f"**Gefunden** in fester Reihenfolge nach {zahl(ohne['knoten'])} gewählten Bahnen aus {len(info['bahnen'])} "
                f"(höchstens Länge {laenge}).")
        return "success", " ".join(t for t in (text, neustart_multiplikator_satz(n, tabellen)) if t)
    teile = [f"**{len(info['bahnen'])} Bahnen, höchstens Länge {laenge}:** In fester Reihenfolge der Bahnen nichts "
             f"({zahl(tabellen['budgets']['stufe3'])} Knoten)."]
    if mit and mit["status"] == "gefunden":
        teile.append(f"Mit vorab gewählter Bahn der 1 findet die feste Reihenfolge die Ebene nach {zahl(mit['knoten'])} Knoten.")
    elif mit:
        teile.append("Auch mit vorab gewählter Bahn der 1 findet die feste Reihenfolge in diesem Budget nichts.")
    teile.append(neustart_multiplikator_satz(n, tabellen))
    if cpsat:
        teile.append(cpsat_satz(n, cpsat))
    teile.append("Die Formel liefert die Ebene ohne Suche.")
    return "info", " ".join(t for t in teile if t)


def cpsat_zeile(art, n, mit_eins, cpsat):
    return next((z for z in cpsat["zeilen"] if z["art"] == art and z["n"] == n and z["mit_eins"] == mit_eins), None)


def cpsat_satz(n, cpsat):
    """Ein Satz zu den gespeicherten CP-SAT-Läufen auf Stufe 3 für n (leer, wenn es keine gibt)."""
    ohne = cpsat_zeile("stufe3", n, False, cpsat)
    mit = cpsat_zeile("stufe3", n, True, cpsat)
    if not ohne or not mit:
        return ""
    if not ohne["gefunden"] and not mit["gefunden"]:
        return f"CP-SAT fand in den gespeicherten Läufen ({cpsat['limit_s']:.0f} s je Lauf) ebenfalls nichts."
    return (f"CP-SAT fand sie in den gespeicherten Läufen ({cpsat['limit_s']:.0f} s je Lauf): ohne Vorwahl in "
            f"{ohne['gefunden']} von {ohne['laeufe']}, mit Bahn der 1 in {mit['gefunden']} von {mit['laeufe']} Läufen.")


# ------------------------------------------------------------------ Die Falle


def falle_rechnung(n):
    info = multiplikator_info(n)
    return dict(info=info, bruck_ryser=Ebene.bruck_ryser_schliesst_aus(n),
                alle_abelschen_zyklisch=all(v_von(n) % (p * p) for p in Mu.primteiler(v_von(n))))


def sechs_vollsuche():
    """Ordnung 6 selbst entscheiden: Gitterform vollständig, dazu als Gegenprobe die zweite Symmetriebrechung (derselbe
    Suchkern; eine getrennt geschriebene Suche steht in den Orakeltests)."""
    a = Gitter.gitter_suche(6, 10 ** 7)
    zweige = [Gitter.gitter_suche(6, 10 ** 7, vorab=(s,)) for s in Gitter.zweite_gerade_vertreter(6)]
    return dict(knoten=a["knoten"], status=a["status"], zweige=[(z["status"], z["knoten"]) for z in zweige])


QUELLE_10 = ("Lam, Thiel und Swiercz (1989), nachgerechnet; Bright u. a. (AAAI 2021, arXiv:2012.04715) liefern "
             "nachprüfbare SAT-Zertifikate für die Suchen und schreiben selbst, dass das **kein vollständig formaler Beweis** "
             "ist.")
QUELLE_12 = ("**Niemand weiß es** (offen laut Rosas Tagungsskript von 2014; auch spätere Suchtreffer bis 2025 nennen sie "
             "offen).")


def verdict_falle(n, sechs=None):
    """Der Schluss „keine zyklische Ebene, also keine Ebene“ ist falsch begründet, auch wo das Ergebnis stimmt."""
    if n == 6:
        if sechs and sechs["status"] == "unmoeglich":
            return "warning", ("**Hier stimmt der Schluss im Ergebnis, aber nicht als Begründung.** Bewiesen wird es anders: die "
                               f"Gitterform durchsucht vollständig ({sechs['knoten']} Knoten) und findet nichts. Bruck-Ryser sagt "
                               "dasselbe ohne Suche (6 ≡ 2 mod 4 und keine Summe zweier Quadrate).")
        return "error", "Die Vollsuche für Ordnung 6 hat unerwartet etwas gefunden."
    if n == 10:
        return "warning", ("**Es gibt keine projektive Ebene der Ordnung 10, aber nicht aus diesem Grund.** Dafür brauchte es einen "
                           f"großen Rechnerbeweis: {QUELLE_10} Bruck-Ryser greift nicht (10 = 1² + 3²).")
    return "info", f"{QUELLE_12} Bruck-Ryser ist nicht anwendbar (12 ≡ 0 mod 4)."


def alle_kartenpaare(n):
    return list(combinations(range(v_von(n)), 2))
