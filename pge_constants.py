"""Konstanten: Ordnungen, Stufen, Budgets, Presets und Farben."""

ORDNUNGEN = (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 16, 17, 19, 23, 25, 27, 29, 31, 32)
OHNE_EBENE_BEKANNT = (6, 10)          # es gibt keine
OFFEN = (12,)                         # unbekannt
KARTEN_ORDNUNGEN = (2, 3, 4, 5, 7)
GF_GROESSEN = (4, 5, 7, 8, 9)
FALLEN = (6, 10, 12)

STUFEN = (1, 2, 3, 4)
STUFEN_NAMEN = {1: "Stufe 1: Gitterform (ohne Gruppe)", 2: "Stufe 2: zyklische Gruppe", 3: "Stufe 3: dazu Multiplikator",
                4: "Stufe 4: Formel (Singer, Koordinaten)"}
STUFEN_KURZ = {1: "Gitterform", 2: "zyklisch", 3: "Multiplikator", 4: "Formel"}
EINHEIT = {1: "gesetzte Geraden", 2: "angenommene Elemente von D", 3: "gewählte Bahnen", 4: "ohne Suche"}

# Bis zu welcher Ordnung die App eine Stufe anbietet
GITTER_MAX = 8
ZYKLISCH_MAX = 13
# Knotenbudgets zur Wahl; je Stufe gibt es eine Obergrenze, damit die Rechenzeit bleibt, was sie ist
BUDGETS = (1_000, 5_000, 20_000, 100_000, 1_000_000, 5_000_000)
BUDGET_STANDARD = 1_000_000
BUDGET_DECKEL = {(1, 8): 20_000, 3: 1_000_000}
# Grobe Raten auf dem Rechner der Messung (Knoten je Sekunde), nur für die Zeitangabe vor dem Start
RATE = {1: 2_500, 2: 65_000, 3: 15_000, 4: 1}
KLICK_AB_SEKUNDEN = 2.5

STANDARD_N, STANDARD_STUFE = 7, 3

PRESETS = {
    "Kartenspiel Ordnung 7": {"n": 7, "stufe": 3},
    "Rechnen in GF(4)": {"n": 4, "stufe": 4},
    "Ordnung 3 mit Multiplikator": {"n": 3, "stufe": 3},
    "Ordnung 7 ohne Gruppe": {"n": 7, "stufe": 1},
    "Ordnung 6": {"n": 6, "stufe": 1},
    "Ordnung 12": {"n": 12, "stufe": 3},
}
PRESET_HELP = {
    "Kartenspiel Ordnung 7": "57 Karten mit je 8 Symbolen, je zwei Karten genau ein gemeinsames Symbol.",
    "Rechnen in GF(4)": "Vier Elemente: Rechnen modulo 4 ist kein Körper, GF(4) ist einer.",
    "Ordnung 3 mit Multiplikator": "Fünf Bahnen unter x → 3x, vier Kandidaten.",
    "Ordnung 7 ohne Gruppe": "Die Gitterform findet eine Ebene der Ordnung 7 ohne jede Gruppe.",
    "Ordnung 6": "Die Gitterform durchsucht vollständig: Es gibt keine Ebene der Ordnung 6.",
    "Ordnung 12": "Keine zyklische Ebene; ob es überhaupt eine gibt, ist offen.",
}

FARBE_PUNKT = "#2F6B65"
FARBE_LEER = "#e9ecef"
FARBE_FEHLT = "#d98c2b"
