"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange); dieselbe Ebene wird immer in derselben Reihenfolge gezeichnet."""
import plotly.graph_objects as go

import pge_constants as C


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), plot_bgcolor="rgba(0,0,0,0)", showlegend=False)
    return lock_axes(fig)


def build_inzidenz(punkte, bloecke, blockwort="Gerade", fehlend=()):
    """Inzidenzmatrix: Zeile = Punkt, Spalte = Block; Blöcke mit Nummer in `fehlend` orange."""
    n_b = len(bloecke)
    z = [[0] * n_b for _ in range(punkte)]
    for j, b in enumerate(bloecke):
        for p in b:
            z[p][j] = 2 if j in fehlend else 1
    skala = [[0, C.FARBE_LEER], [1 / 3, C.FARBE_LEER], [1 / 3, C.FARBE_PUNKT], [2 / 3, C.FARBE_PUNKT],
             [2 / 3, C.FARBE_FEHLT], [1, C.FARBE_FEHLT]]
    info = [[f"Punkt {p}, {blockwort} {j}" for j in range(n_b)] for p in range(punkte)]
    gap = 1 if max(punkte, n_b) <= 80 else 0
    fig = go.Figure(go.Heatmap(z=z, x=list(range(n_b)), y=list(range(punkte)), zmin=-0.5, zmax=2.5, colorscale=skala,
                               showscale=False, xgap=gap, ygap=gap, customdata=info, hovertemplate="%{customdata}<extra></extra>"))
    fig.update_xaxes(title_text=f"{blockwort}n", showgrid=False, side="top")
    fig.update_yaxes(title_text="Punkte", autorange="reversed", showgrid=False)
    seite = max(260, min(560, 12 * max(punkte, 20)))
    return _base(fig, seite)


def build_tafel(tafel, zeichen):
    """Verknüpfungstafel von q Elementen mit den Einträgen als Zahlen."""
    q = len(tafel)
    fig = go.Figure(go.Heatmap(z=tafel, x=list(range(q)), y=list(range(q)), zmin=0, zmax=q - 1,
                               colorscale=[[0, "#ffffff"], [1, "#7fa8d9"]], showscale=False, xgap=2, ygap=2,
                               customdata=[[f"{a} {zeichen} {b}" for b in range(q)] for a in range(q)],
                               hovertemplate="%{customdata} = %{z}<extra></extra>"))
    for a in range(q):
        for b in range(q):
            null = tafel[a][b] == 0 and a and b and zeichen == "·"
            fig.add_annotation(x=b, y=a, text=str(tafel[a][b]), showarrow=False,
                               font=dict(color="#b03030" if null else "#17202a", size=13))
    fig.update_xaxes(tickmode="array", tickvals=list(range(q)), side="top", title_text=zeichen, showgrid=False)
    fig.update_yaxes(tickmode="array", tickvals=list(range(q)), autorange="reversed", showgrid=False)
    return _base(fig, 60 + 36 * q)


def build_bahnen(groessen):
    """Wie viele Bahnen welcher Größe gibt es?"""
    werte = sorted(set(groessen))
    anzahl = [sum(1 for g in groessen if g == w) for w in werte]
    fig = go.Figure(go.Bar(x=[f"Größe {w}" for w in werte], y=anzahl, marker_color=C.FARBE_PUNKT,
                           text=[str(a) for a in anzahl], textposition="outside",
                           hovertemplate="%{x}: %{y} Bahnen<extra></extra>"))
    fig.update_yaxes(title_text="Bahnen", range=[0, max(anzahl) * 1.2 + 1])
    return _base(fig, 240)
