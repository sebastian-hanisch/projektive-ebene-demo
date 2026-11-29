"""Projektive Ebenen: wann Rechnen das Suchen ersetzt - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Ein Kartenspiel aus einer endlichen Ebene, Rechnen in GF(q) und die Leiter der Vorgaben an einer Familie: Gitterform ohne
Gruppe, zyklische Gruppe, Multiplikator und Formel.

Lauffähig mit: streamlit run app.py
"""
import streamlit as st

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import pge_constants as C
import pge_evaluation as E
import pge_gf as GF
import pge_pdf_export as PDF
import pge_visualization as V
from pge_layout import dunkles_design, kopf_css
from pge_presets import init_session_state_defaults, load_permalink_settings, sidebar_presets, sync_query_params

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Projektive Ebenen – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False, max_entries=60)
def _leiter(n, stufe, budget, mit_eins):
    return E.leiter(n, stufe, budget, mit_eins)


@st.cache_data(show_spinner=False)
def _datei(name):
    return E.lade(name)


@st.cache_data(show_spinner=False, max_entries=40)
def _karten(n, weg):
    return E.karten_rechnung(n, list(weg))


@st.cache_data(show_spinner=False)
def _gf(q, modulo):
    return E.gf_rechnung(q, modulo)


@st.cache_data(show_spinner=False)
def _kandidaten(n):
    info = E.multiplikator_info(n)
    if not info["teilsumme"] or n > 9:
        return None, None
    return E.kandidaten_aufzaehlen(info, grenze=50_000)


@st.cache_data(show_spinner=False)
def _sechs():
    return E.sechs_vollsuche()


def zeige(verdikt):
    art, text = verdikt
    getattr(st, art)(text)


def blockliste(bloecke, hoechstens=12):
    return "; ".join("{" + ",".join(map(str, b)) + "}" for b in bloecke[:hoechstens]) + (" …" if len(bloecke) > hoechstens else "")


tabellen = _datei("pge_tabellen.json")
cpsat = _datei("pge_cpsat.json")

# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in pge_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🃏 Projektive Ebenen: wann Rechnen das Suchen ersetzt")
st.markdown(
    """
Aus einer **projektiven Ebene** lässt sich ein Kartenspiel bauen: Jede Karte hat gleich viele Symbole, und **je zwei Karten
teilen genau ein Symbol**. Die Frage der Reihe: **Wann gibt es den ausgewogenen Plan, und was hilft beim Finden: eine Vorgabe,
eine andere Darstellung oder ein anderes Suchverfahren?** An dieser einen Familie stehen vier Stufen der Vorgabe nebeneinander, von der Suche ohne
Gruppe bis zur Formel über **endliche Körper**. Wie weit eine Suche hier kommt, ist ein Ergebnis der gemessenen
Einstellungen, **keine Grenze ihrer Stufe**. Am Ende der Seite stehen **🚧 Wo die Annahmen enden** und der Expander
**📐 Mathematische Formulierung**.
"""
)

with st.expander("Was ist eine endliche Ebene?", expanded=True):
    st.markdown(
        """
Eine **projektive Ebene der Ordnung n** hat n² + n + 1 Punkte und ebenso viele Geraden. Jede Gerade hat n + 1 Punkte, durch
jeden Punkt gehen n + 1 Geraden, je zwei Punkte liegen auf genau einer Geraden, und **je zwei Geraden treffen sich in genau
einem Punkt**. Streicht man eine Gerade samt ihren Punkten, bleibt eine **affine Ebene** (n² Punkte, Geraden zu n Punkten in
n + 1 Klassen paralleler Geraden); der Rückweg ergänzt je Klasse einen Punkt und dazu eine Gerade durch die neuen Punkte.
Als Kartenspiel: Karten sind Geraden, Symbole sind Punkte.

**Die Leiter der Vorgaben:** Stufe 0 keine Vorgabe · 1 Symmetriebrechung (ohne Lösungsverlust) · 2 vorgegebene
Automorphismengruppe (Kramer-Mesner-Methode; Differenzfamilien als Spezialfall; kann Lösungen verlieren) · 3 zusätzlich
Multiplikator · 4 Formel oder Konstruktion (nur eine Familie). **Die Leiter ordnet nach Vorgabe, nicht nach Erfolg.**

**Drei Antworten zur Existenz:** *gibt es nicht* (mit dem Beweis, der es zeigt), *gibt es* (mit Plan), *offen*. Ein
aufgebrauchtes Budget ist keine davon, und „keine zyklische Ebene“ ist nicht „gibt es nicht“.
        """
    )
    st.markdown(
        """
| Verfahren | Was es tut | Zähleinheit |
|---|---|---|
| **Gitterform** (Stufe 1) | affine Ebene auf einem n×n-Gitter: Zeilen und Spalten fest, jede weitere Gerade ist eine Permutation; gelöst als Matrixsuche | gesetzte Geraden |
| **Differenzmengensuche** (Stufe 2) | sucht n + 1 Zahlen modulo n² + n + 1, deren Differenzen jeden Rest ≠ 0 genau einmal ergeben | angenommene Zahlen |
| **Multiplikatorsuche** (Stufe 3) | setzt die Menge aus ganzen Bahnen von x → p·x zusammen (p Primteiler von n); auf Wunsch mit vorab gewählter Bahn der 1 | gewählte Bahnen |
| **Singer und Koordinaten** (Stufe 4) | Formeln über GF(q³) bzw. GF(q), ohne Suche; nur für Primzahlpotenzen | ohne Suche |
| **Zufallsreihenfolge mit Neustarts** (nur gespeichert, Stufen 1 bis 3) | dieselbe Suche, Reihenfolge je Versuch neu gemischt, feste Knotengrenze je Versuch, feste Zufalls-Seeds (Stufe 1: drei, Stufen 2 und 3: fünf) | Knoten wie in der jeweiligen Stufe |
| **Tabusuche auf den Paarzahlen** (nur gespeichert, n = 8) | gleicht die Paarzahlen durch Tauschen von Punkten zwischen Blöcken aus; findet nur, beweist nichts | Züge |
| **CP-SAT** (nur gespeichert) | fertiger Löser, gemessen als Vergleich; die App ruft ihn nicht auf | Läufe mit Zeitlimit |

Die Knoten der Stufen sind **nicht** miteinander verrechenbar. Stufe 0 für Ebenen zeigt die
[Kramer-Mesner-Demo](https://github.com/sebastian-hanisch/kramer-mesner-demo).
        """
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Die Ebene")
    n = st.selectbox("Ordnung n", C.ORDNUNGEN, key="n", help="Die Ebene hat n² + n + 1 Punkte.")
    stufe = st.radio("Stufe der Leiter", C.STUFEN, key="stufe", format_func=C.STUFEN_NAMEN.get)
    budget = st.select_slider("Knotenbudget", C.BUDGETS, key="budget", format_func=E.zahl,
                              help="Budget der Suche in der gewählten Stufe, in ihrer Zähleinheit; Stufe 4 braucht keines. "
                                   f"Stufe 3 bis {E.zahl(C.BUDGET_DECKEL[3])}, Gitterform bei n = 8 bis "
                                   f"{E.zahl(C.BUDGET_DECKEL[(1, 8)])}.")
    st.caption(f"{E.v_von(n)} Punkte, {E.v_von(n)} Geraden zu je {n + 1} Punkten.")

sync_query_params({"n": int(n), "stufe": int(stufe), "budget": int(budget)})

# --- Primäransicht: Karten und Inzidenzmatrix derselben Ebene ------------------------------------------------------------------

st.markdown(f"## 🃏 Die Ebene der Ordnung {n}: Karten und Inzidenzmatrix")
if GF.ist_primzahlpotenz(n):
    dmenge, karten = E.zyklische_ebene(n)
    st.caption(f"Gezeigt wird die Ebene aus der Singer-Menge D = {{{', '.join(map(str, dmenge))}}} modulo {E.v_von(n)}: Karte t "
               "enthält die Symbole d + t. Für manche Ordnungen gibt es auch andere Ebenen; hier ist immer diese gemeint.")
    links, rechts = st.columns([2, 3])
    with links:
        zeigen = min(len(karten), 13)
        st.dataframe([{"Karte": t, "Symbole": " ".join(map(str, karten[t]))} for t in range(zeigen)], hide_index=True,
                     width="stretch", height=490)
        if len(karten) > zeigen:
            st.caption(f"Die ersten {zeigen} von {len(karten)} Karten.")
    with rechts:
        if n <= 11:
            st.plotly_chart(V.build_inzidenz(E.v_von(n), karten, "Karte"), width="stretch", key=f"inzidenz_haupt_{n}")
            st.caption("Zeile = Symbol, Spalte = Karte. Die Muster sind zyklisch: Jede Spalte ist die vorige um eins verschoben.")
        else:
            st.caption(f"Die Inzidenzmatrix mit {E.v_von(n)} × {E.v_von(n)} Feldern wird ab n = 12 nicht gezeichnet.")
elif n in C.OHNE_EBENE_BEKANNT:
    st.info(f"Für n = {n} gibt es hier nichts zu zeigen: Eine Ebene der Ordnung {n} gibt es nicht (womit bewiesen, steht in "
            "Experiment 5).")
else:
    st.info(f"Für n = {n} gibt es hier nichts zu zeigen: Ob es eine Ebene der Ordnung {n} gibt, ist offen (Experiment 5).")

st.markdown("---")

# --- Experiment 1: Kartenspiel --------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 1: Ein Kartenspiel aus einer Ebene")
st.markdown("Welche Eigenschaften bleiben, wenn bis zu zwei Karten fehlen? Und lassen sie sich zurückgewinnen?")
k_n = st.selectbox("Ordnung des Kartenspiels", C.KARTEN_ORDNUNGEN, index=len(C.KARTEN_ORDNUNGEN) - 1, key="karten_n")
wie_viele = st.slider("Wie viele Karten fehlen?", 0, 2, 0, key="karten_zahl")
weg = []
if wie_viele:
    spalten = st.columns(wie_viele)
    for i in range(wie_viele):
        frei = [t for t in range(E.v_von(k_n)) if t not in weg]
        with spalten[i]:
            weg.append(st.selectbox(f"Fehlende Karte {i + 1}", frei, index=len(frei) - 1, key=f"karte_weg_{k_n}_{i}"))
kr = _karten(k_n, tuple(sorted(weg)))
c1, c2, c3 = st.columns(3)
c1.metric("Karten", f"{len(kr['rest'])} von {kr['v']}")
c2.metric("Symbole je Karte", k_n + 1)
c3.metric("Symbolpaare ohne gemeinsame Karte", E.zahl(kr["fehlend"]))
st.dataframe([{"Symbol kommt vor": f"{h}-mal", "Symbole": anz} for h, anz in kr["haeufig"].items()], hide_index=True,
             width="stretch")
zeige(E.verdict_karten(kr))
if kr["weg"]:
    st.dataframe([{"Zurückgewonnen aus den übrigen Karten": " ".join(map(str, karte)),
                   "gleich der weggelassenen": "ja" if karte in [kr["karten"][j] for j in kr["weg"]] else "nein"}
                  for karte in kr["zurueck"]], hide_index=True, width="stretch")

st.markdown("---")

# --- Experiment 2: GF(q) ---------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 2: Rechnen in GF(q)")
st.markdown("Über dem **Körper** GF(q) bilden die Geraden y = m·x + c und x = c eine affine Ebene. Rechnet man bei zusammengesetztem q "
            "stattdessen modulo q, entsteht keine.")
q = st.radio("Zahl der Elemente q", C.GF_GROESSEN, horizontal=True, key="gf_q")
modulo = st.toggle("modulo q rechnen (statt in GF(q))", key="gf_modulo")
gr = _gf(q, modulo)
t1, t2 = st.columns(2)
with t1:
    st.plotly_chart(V.build_tafel(gr["add"], "+"), width="stretch", key=f"tafel_plus_{q}_{modulo}")
with t2:
    st.plotly_chart(V.build_tafel(gr["mal"], "·"), width="stretch", key=f"tafel_mal_{q}_{modulo}")
st.caption("Elemente 0 bis q−1; bei GF(p^e) sind die Ziffern zur Basis p die Koeffizienten eines Polynoms. Rot: Produkt zweier "
           "Zahlen ≠ 0, das 0 ergibt.")
st.markdown(f"**Geraden** (Punkt (x, y) hat die Nummer x·{q} + y): {blockliste(gr['geraden'], 8)}")
zeige(E.verdict_gf(gr))
st.caption("Dieselbe Körperrechnung als Sitzplan für Teams zeigt die "
           "[Tischrotations-Demo](https://github.com/sebastian-hanisch/tischrotation-demo).")

st.markdown("---")

# --- Experiment 3: Die Leiter -----------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 3: Die Leiter an Ebenen")
st.markdown("Ordnung, Stufe und Budget stehen in der Seitenleiste. Gerechnet wird die gewählte Stufe in fester Reihenfolge. Wie "
            "weit eine Suche kommt, hängt aber auch an **Reihenfolge, Knotengrenze je Versuch, Zufalls-Seeds und Budget**: "
            "Darunter steht deshalb je Stufe, was die gespeicherte Messung in fester Reihenfolge und in Zufallsreihenfolge mit "
            "Neustarts fand.")
mit_eins = False
if stufe == 3:
    mit_eins = st.toggle("Bahn der 1 vorab wählen (Symmetriebrechung)", key="mit_eins",
                         help="Mit D ist auch u·D (u teilerfremd zu n² + n + 1) eine Menge aus ganzen Bahnen. Enthält D eine "
                              "solche Einheit, kann man D so wählen, dass die 1 darin liegt. Ein Fund wird geprüft; ein leeres "
                              "Ergebnis beweist dann nichts.")
grund = E.stufe_angeboten(n, stufe)
ergebnis = None
if grund:
    st.info(grund)
else:
    grenze = E.budget_deckel(n, stufe, int(budget))
    if grenze < budget:
        st.caption(f"Für diese Stufe rechnet die App höchstens {E.zahl(grenze)} Knoten.")
    sekunden = E.schaetze_sekunden(n, stufe, grenze, mit_eins, tabellen)
    schluessel = (n, stufe, grenze, mit_eins)
    starten = True
    if sekunden > C.KLICK_AB_SEKUNDEN:
        if st.button(f"Suche starten (rund {max(3, round(sekunden))} s auf dem Rechner der Messung)", key="leiter_knopf"):
            st.session_state["leiter_klick"] = schluessel
        starten = st.session_state.get("leiter_klick") == schluessel
    if starten:
        with st.spinner(f"Suche läuft (rund {max(1, round(sekunden))} s auf dem Rechner der Messung) …"):
            ergebnis = _leiter(*schluessel)
if ergebnis:
    m1, m2, m3 = st.columns(3)
    m1.metric("Ergebnis", E.STATUSTEXT[ergebnis["status"]])
    m2.metric("Knoten", "ohne Suche" if stufe == 4 else E.zahl(ergebnis["knoten"]), help=C.EINHEIT[stufe])
    m3.metric("Plan geprüft", "ja" if ergebnis["geprueft"] else "–")
    zeige(E.verdict_leiter(ergebnis, tabellen))
    if ergebnis["plan"] is not None:
        wort = "Gerade"
        if ergebnis["art"] == "affin":
            st.markdown(f"**Affine Ebene** (2-({n * n},{n},1), Punkt (i, j) = i·{n} + j): {blockliste(ergebnis['plan'], 10)}")
            if n <= 8:
                st.plotly_chart(V.build_inzidenz(n * n, ergebnis["plan"], wort), width="stretch", key=f"affin_{n}")
        else:
            st.markdown(f"**Differenzmenge** D = {{{', '.join(map(str, ergebnis['d']))}}} modulo {E.v_von(n)}; die Geraden sind "
                        "D + t.")
        pdf_schluessel = (n, stufe, ergebnis["budget"], mit_eins)
        if st.button("📄 PDF erstellen", key="pdf_knopf"):
            kopf = [] if ergebnis["d"] is None else [f"D = {ergebnis['d']} modulo {E.v_von(n)}"]
            st.session_state["pdf"] = (pdf_schluessel, PDF.erstelle_pdf(
                f"Ebene der Ordnung {n}, {C.STUFEN_NAMEN[stufe]}", E.verdict_leiter(ergebnis, tabellen)[1], kopf,
                ergebnis["plan"]))
        if st.session_state.get("pdf", (None,))[0] == pdf_schluessel:
            st.download_button("PDF herunterladen", st.session_state["pdf"][1], file_name=f"ebene_{n}.pdf", mime="application/pdf")
st.markdown(f"**Gespeicherte Messung für n = {n}**")
st.dataframe(E.messung_zeilen(n, tabellen), hide_index=True, width="stretch")
budgets = tabellen["budgets"]
st.caption(
    "**Feste Reihenfolge:** ein Lauf der Suche; Knoten und Budget gelten für ihn. **Neustarts:** dieselbe Suche mit gemischter "
    f"Reihenfolge, je Versuch höchstens {E.zahl(budgets['neustart_grenze_1'])} (Stufe 1), "
    f"{E.zahl(budgets['neustart_grenze_2'])} (Stufe 2) bzw. {E.zahl(budgets['neustart_grenze_3'])} (Stufe 3) Knoten; die Zahl "
    f"der Versuche ist so begrenzt, dass je Zufalls-Seed höchstens das Budget der festen Reihenfolge verbraucht wird "
    f"({E.zahl(budgets['gitter8'])}, {E.zahl(budgets['stufe2'])} und {E.zahl(budgets['stufe3'])} Knoten) bzw. das "
    f"{budgets['neustart_faktor_mehr']}-fache. Bei der Gitterform ist bis n = 7 das Budget der festen Reihenfolge größer "
    f"({E.zahl(budgets['gitter_klein'])}); die Neustarts rechnen mit dem von n = 8. „–“: nicht gerechnet, auch dort, wo es "
    "nichts zu finden gibt."
)
st.caption(
    "**Gleiche Regeln je Stufe,** aber die Knotengrenzen sind nicht je Stufe gleich gut abgestimmt. Was hier gefunden oder nicht "
    "gefunden wurde, ist ein Ergebnis der gemessenen Einstellungen (eine Knotengrenze je Versuch und Stufe, wenige "
    "Zufalls-Seeds), **keine Grenze der Stufe.** Gemessen sind Stufe 1 bis Ordnung 8, Stufe 2 bis 13 und dazu 16, Stufe 3 und 4 "
    "bis 32. Eine nicht gespeicherte Gegenmessung hat gezeigt: Mit anderen Knotengrenzen je Versuch oder anderen "
    "Zufalls-Seeds verschieben sich die Trefferzahlen und auch die größte gefundene Ordnung einer Stufe."
)
cp_zeilen = [z for z in cpsat["zeilen"] if z["n"] == n]
if cp_zeilen:
    st.markdown(f"**CP-SAT zum Vergleich** (gemessen am {cpsat['datum']}, {cpsat['loeser']}, je Lauf {cpsat['limit_s']:.0f} s, "
                f"{len(cpsat['seeds'])} Zufalls-Seeds; nur gespeichert, Zeiten hängen am Rechner)")
    namen = {"stufe2": "Stufe 2 (zyklisch)", "stufe3": "Stufe 3 (Multiplikator)", "gitter": "Stufe 1 (Gitterform)"}
    st.dataframe([{"Modell": namen[z["art"]] + (", Bahn der 1 vorab" if z["mit_eins"] else ""),
                   "gefunden": f"{z['gefunden']} von {z['laeufe']}",
                   "Median der Funde (s)": "–" if z["median_s"] is None else str(z["median_s"]).replace(".", ",")}
                  for z in cp_zeilen], hide_index=True, width="stretch")
if n == 8:
    st.caption(E.gegner8_text(tabellen))

st.markdown("---")

# --- Experiment 4: Multiplikator ------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 4: Der Multiplikator")
st.markdown("Ein Primteiler p von n ist ein **Multiplikator**: Man darf die Differenzmenge als Vereinigung ganzer Bahnen von "
            "x → p·x suchen, ohne eine Lösung bis auf Verschiebung zu verlieren.")
m_n = st.selectbox("Ordnung", C.ORDNUNGEN, index=C.ORDNUNGEN.index(3), key="mult_n")
info = E.multiplikator_info(m_n)
st.markdown(f"v = {info['v']}, gesucht k = {info['k']} Elemente; Multiplikatoren: {', '.join(map(str, info['faktoren']))}; "
            f"**{len(info['bahnen'])} Bahnen**.")
st.plotly_chart(V.build_bahnen(info["groessen"]), width="stretch", key=f"bahnen_{m_n}")
if len(info["bahnen"]) <= 40:
    st.caption("Bahnen: " + ", ".join("{" + ",".join(map(str, t)) + "}" for t in info["bahnen"]))
kandidaten, treffer = _kandidaten(m_n)
zeige(E.verdict_multiplikator(info, kandidaten, treffer, tabellen, cpsat))

st.markdown("---")

# --- Experiment 5: Die Falle ------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 5: Die Falle „keine zyklische Ebene, also keine Ebene“")
st.markdown("Für die Ordnungen 6, 10 und 12 schließt ein Zweizeiler mit dem Multiplikatorsatz jede zyklische Ebene aus. Was "
            "heißt das?")
f_n = st.radio("Ordnung", C.FALLEN, horizontal=True, key="falle_n")
fr = E.falle_rechnung(f_n)
finfo = fr["info"]
st.markdown(
    f"1. Die Multiplikatoren {', '.join(map(str, finfo['faktoren']))} teilen n = {f_n}, nicht v = {finfo['v']}; alle Bahnen "
    f"unter ihnen haben die Größen {', '.join(map(str, finfo['groessen']))}.\n"
    f"2. Keine Auswahl ergibt {finfo['k']} Elemente. Also gibt es keine zyklische Ebene der Ordnung {f_n}"
    + (" (jede abelsche Gruppe der Ordnung " + str(finfo["v"]) + " ist zyklisch)." if fr["alle_abelschen_zyklisch"] else ".")
)
sechs = None
if f_n == 6:
    with st.spinner("Vollsuche für Ordnung 6 …"):
        sechs = _sechs()
    st.caption(f"Vollsuche in der Gitterform, live: {E.zahl(sechs['knoten'])} gesetzte Geraden, {E.STATUSTEXT[sechs['status']]}. "
               "Gegenprobe mit zweiter Symmetriebrechung: " + ", ".join(
                   f"{E.STATUSTEXT[s]} ({E.zahl(k)} Knoten)" for s, k in sechs["zweige"]) + ".")
zeige(E.verdict_falle(f_n, sechs))
st.caption("Unsere Verfahren sagen über die Ordnungen 10 und 12 nichts außer „nicht zyklisch“.")

st.markdown("---")

# --- Grenzen ----------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
| Annahme | Was passiert, wenn sie verletzt ist | Wer setzt an |
|---|---|---|
| **Es geht um Ebenen (λ = 1)** | Gitterform und die hier gerechnete Singer-Formel sind nur für Ebenen gebaut; der Multiplikatorsatz (erste Form) braucht eine Primzahl p > λ. | [Kramer-Mesner-Demo](https://github.com/sebastian-hanisch/kramer-mesner-demo): Gruppen für beliebige 2-(v,k,λ) |
| **n ist eine Primzahlpotenz** | Ist n keine, liefert die Formel nichts; ob es eine Ebene gibt, bleibt eine eigene Frage. | [Wann gibt es keinen?](https://github.com/sebastian-hanisch/blockplan-demo): Sätze, die ausschließen |
| **Die Ebene soll zyklisch sein** | Eine leere zyklische Suche sagt nichts über nicht zyklische Ebenen. | – |
| **Es muss die ganze Ebene sein** | Eine affine Ebene der Ordnung n entspricht n − 1 paarweise orthogonalen lateinischen Quadraten. Wer nur ein Paar braucht, braucht nicht immer eine Ebene: Für n = 10 gibt es Paare (die Demo zu orthogonalen Quadraten baut eines), aber keine Ebene (Rechnerbeweis, Experiment 5). Bei n = 4 und 5 lässt sich dagegen jedes Paar zur ganzen Ebene ergänzen. | [Orthogonale Quadrate](https://github.com/sebastian-hanisch/orthogonale-quadrate-demo) |
| **Die Suchverfahren sind ausgereizt** | Gemessen sind feste Reihenfolge, Zufallsreihenfolge mit Neustarts, CP-SAT in wenigen Läufen und für n = 8 die zweite Symmetriebrechung und die Tabusuche; stärkere Suchkerne und Suchen mit vollständigem Isomorphieausschluss fehlen. „Nicht gefunden“ gilt nur für das genannte Verfahren, seine Reihenfolge, Knotengrenze, Zufalls-Seeds und sein Budget. | – |
| **Eine Ordnungsgrenze gilt für die ganze Stufe** | Das tut sie nicht: Die größten gefundenen Ordnungen hängen an den gemessenen Einstellungen (eine Knotengrenze je Versuch und Stufe, wenige Zufalls-Seeds), und die Stufen sind verschieden weit gemessen (Stufe 1 bis Ordnung 8, Stufe 2 bis 13 und dazu 16, Stufe 3 und 4 bis 32). Eine nicht gespeicherte Gegenmessung hat gezeigt, dass andere Knotengrenzen oder Zufalls-Seeds Trefferzahlen und größte gefundene Ordnung verschieben. | – |
"""
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Projektive Ebene der Ordnung $n$:** ein 2-$(n^2+n+1,\,n+1,\,1)$-Blockplan. **Affine Ebene:** ein 2-$(n^2,\,n,\,1)$-Plan.
Gleichwertig sind (Rosa, Satz 2): affine Ebene, projektive Ebene und $n-1$ paarweise orthogonale lateinische Quadrate der
Ordnung $n$.

**Warum die Gitterform nichts verliert** (hier hergeleitet): In einem 2-$(n^2, n, 1)$ liegt jeder Punkt in

$$r = \frac{n^2-1}{n-1} = n+1$$

Blöcken. Sei $B$ ein Block und $P$ ein Punkt außerhalb. Durch $P$ und die $n$ Punkte von $B$ gehen $n$ verschiedene
Blöcke, denn zwei Punkte von $B$ liegen nur auf $B$ gemeinsam. Es bleibt genau $r - n = 1$ Block durch $P$, der $B$ nicht
trifft. Parallelität ist deshalb eine Äquivalenzrelation. Zwei Klassen paralleler Blöcke werden zu Zeilen und Spalten, jeder
weitere Block trifft jede Zeile und jede Spalte genau einmal, ist also eine Permutation, und durch Umnummerieren der Spalten
ist die Diagonale eine davon.

**Zweite Symmetriebrechung:** Jeder Block durch $(0,0)$ außer Zeile, Spalte und Diagonale (für $n \ge 3$ gibt es $n-2$)
ist eine Permutation $s$ mit $s(0)=0$ ohne weiteren Fixpunkt. Gemeinsames Umnummerieren von Zeilen und Spalten mit
$\pi(0)=0$ lässt die Diagonale fest und ersetzt $s$ durch $\pi s \pi^{-1}$. So kann man einen dieser Blöcke auf einen
festen Vertreter seines Zykeltyps bringen; also genügt je Zykeltyp ein Zweig.

**Differenzmenge:** $D \subset \mathbb{Z}_v$ mit $|D| = n+1$ und $v = n^2+n+1$, in der jeder Rest $\ne 0$ genau einmal als
Differenz vorkommt. Die Mengen $D + t$ sind die Geraden einer zyklischen projektiven Ebene.

**Multiplikatorsatz** (erste Form): Ist $p$ eine Primzahl, die $n$ teilt, $v$ nicht teilt und $p > \lambda = 1$ erfüllt, so
ist $p \cdot D$ eine Verschiebung von $D$. Wegen

$$\sum (D+t) = \sum D + (n+1)\,t \pmod v$$

und $\gcd(v, n+1) = 1$ hat genau eine Verschiebung die Elementsumme 0; sie bleibt unter $x \mapsto p x$ fest (hier
hergeleitet). Also darf man $D$ als Vereinigung ganzer Bahnen suchen.

**Bahn der 1:** Mit $D$ ist auch $uD$ ($\gcd(u,v) = 1$) eine solche Menge, weil $u$ mit $p$ vertauscht. Enthält $D$ eine
Einheit $s$, so enthält $s^{-1}D$ die 1 und damit ihre ganze Bahn.

**Singer:** In $GF(q^3)$ mit primitivem Element $x$ bilden die $i < q^2+q+1$ mit $x^i + x^{iq} + x^{iq^2} = 0$ eine
Differenzmenge.

**Bruck-Ryser:** Ist $n \equiv 1$ oder $2 \pmod 4$ und keine Summe zweier Quadrate, gibt es keine projektive Ebene der
Ordnung $n$.

**Literatur.** Rosa, Tagungsskript zu Combinatorial Designs (2014): Gleichwertigkeit, Bruck-Ryser, offene Ordnung 12.
Singer nach Wikipedia („Difference set“); Multiplikatorsatz nach Wikipedia und Miller, Vorabdruck arXiv:2511.10231
(dort Satz 5 nach Menon, eine allgemeinere Fassung); die Originalarbeiten sind nicht gelesen. Bright, Cheung, Stevens,
Kotsireas, Ganesh: *A SAT-based Resolution of Lam's Problem*, AAAI 2021, arXiv:2012.04715.
        """
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
