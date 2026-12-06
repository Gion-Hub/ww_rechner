"""Bausteine für eine einheitliche Oberfläche.

Jeder Tab ist in nummerierte Abschnitte gegliedert. In jedem Abschnitt sind klar getrennt:
- übernommene Werte (blau, mit Ketten-Symbol und Herkunft)
- Eingaben (normale Eingabefelder)
- Ergebnisse (grün hinterlegt)
- Rechenweg (aufklappbar, Formel mit eingesetzten Zahlen)
Hier stehen keine Formeln, nur Darstellung.
"""
import matplotlib.pyplot as plt
import streamlit as st

STIL_CSS = """
<style>
.block-container {padding-top: 3.2rem; padding-bottom: 2rem;}
h1 {font-size: 1.5rem !important; padding: 0 !important;}
h4 {font-size: 1.05rem !important; padding: 0 0 0.2rem 0 !important;}
[data-testid="stMetricValue"] {font-size: 1.3rem;}
[data-testid="stMetricLabel"] p, [data-testid="stWidgetLabel"] p {font-size: 0.82rem;}
[data-testid="stAlertContainer"] {padding: 0.45rem 0.8rem;}
[data-testid="stAlertContainer"] p, [data-testid="stCaptionContainer"] p {font-size: 0.82rem;}

/* Ergebnisse: grün hinterlegt */
[class*="st-key-erg_"] {
    background: rgba(33, 195, 84, 0.08);
    border-left: 4px solid rgba(33, 195, 84, 0.7);
    border-radius: 0.4rem;
    padding: 0.5rem 0.8rem;
}
/* Übernommene Werte: blau hinterlegt */
[class*="st-key-ueb_"] {
    background: rgba(28, 131, 225, 0.08);
    border-left: 4px solid rgba(28, 131, 225, 0.7);
    border-radius: 0.4rem;
    padding: 0.35rem 0.8rem;
}
[class*="st-key-ueb_"] p {font-size: 0.85rem; margin: 0;}
.spalten-titel {font-size: 0.75rem; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase;
                opacity: 0.75; margin-bottom: 0.2rem;}
</style>
"""


def stil_laden():
    """Einmal am Anfang der App aufrufen."""
    st.markdown(STIL_CSS, unsafe_allow_html=True)


def abschnitt(nummer, titel, beschrieb=None):
    """Kasten mit Rahmen und nummeriertem Titel. Verwendung: with abschnitt("②.1", "Titel"): ..."""
    kasten = st.container(border=True)
    kasten.markdown(f"#### {nummer}  {titel}")
    if beschrieb:
        kasten.caption(beschrieb)
    return kasten


def uebernommen(schluessel, quelle, werte, hinweis=None):
    """Zeile mit Werten, die aus einem anderen Tab oder Abschnitt stammen.
    werte: Dictionary {Bezeichnung: Text mit Einheit}."""
    teile = "  ·  ".join(f"{name} **{wert}**" for name, wert in werte.items())
    with st.container(key=f"ueb_{schluessel}"):
        st.markdown(f":material/link: **Übernommen aus {quelle}:**  {teile}")
        if hinweis:
            st.caption(hinweis)


def spalten_titel(text):
    st.markdown(f'<div class="spalten-titel">{text}</div>', unsafe_allow_html=True)


def eingaben_ergebnisse(schluessel, verhaeltnis=(3, 2)):
    """Zwei Spalten: links Eingaben, rechts Ergebnisse (grün). Gibt (eingaben, ergebnisse) zurück."""
    links, rechts = st.columns(verhaeltnis, gap="large")
    with links:
        spalten_titel("✏️ Eingaben")
    with rechts:
        spalten_titel("📊 Ergebnisse")
        ergebnisse = st.container(key=f"erg_{schluessel}")
    return links, ergebnisse


def ergebnisse(schluessel):
    """Grün hinterlegter Ergebnis-Kasten über die ganze Breite."""
    spalten_titel("📊 Ergebnisse")
    return st.container(key=f"erg_{schluessel}")


def rechenweg(zeilen, titel="Rechenweg"):
    """Aufklappbarer Rechenweg. zeilen: Liste von Texten (Markdown), je eine Formel mit Zahlen."""
    with st.expander(f":material/function: {titel}"):
        for zeile in zeilen:
            st.markdown(zeile)


def mit_bild(verhaeltnis=(2, 1)):
    """Abschnitt zweigeteilt: links Inhalt (Eingaben, Ergebnisse, Rechenweg), rechts Schema."""
    return st.columns(verhaeltnis, gap="large", vertical_alignment="top")


def bild_zeigen(fig):
    """Zeigt eine Matplotlib-Figure und gibt den Speicher wieder frei."""
    st.pyplot(fig, width="stretch")
    plt.close(fig)
