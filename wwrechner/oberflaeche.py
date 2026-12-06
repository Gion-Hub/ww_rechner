"""Bausteine für eine einheitliche Oberfläche.

Jeder Tab ist in nummerierte Abschnitte gegliedert (1.1, 1.2 …). In jedem Abschnitt sind klar getrennt:
- übernommene Werte (blaue Leiste mit Herkunft)
- Eingaben (normale Eingabefelder)
- Ergebnisse (grün hinterlegt)
- Rechenweg (aufklappbar, Formel mit eingesetzten Zahlen)
- Schema (rechts, siehe schemas.py)
Hier stehen keine Formeln, nur Darstellung.
"""
from html import escape

import matplotlib.pyplot as plt
import streamlit as st

BLAU = "28, 131, 225"
GRUEN = "33, 195, 84"

STIL_CSS = f"""
<style>
.block-container {{padding-top: 2.5rem; padding-bottom: 3rem; max-width: 1500px;}}
h1 {{font-size: 1.6rem !important; padding: 0 !important;}}
h4 {{font-size: 1.05rem !important; padding: 0 !important; margin: 0 !important;}}
[data-testid="stMetricValue"] {{font-size: 1.3rem;}}
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] div, [data-testid="stMetricLabel"] p {{
    white-space: normal !important; overflow: visible !important; text-overflow: clip !important;}}
[data-testid="stMetricLabel"] p, [data-testid="stWidgetLabel"] p {{font-size: 0.82rem;}}
[data-testid="stAlertContainer"] {{padding: 0.5rem 0.9rem;}}
[data-testid="stAlertContainer"] p, [data-testid="stCaptionContainer"] p {{font-size: 0.82rem;}}
[data-testid="stExpander"] summary p {{font-size: 0.85rem;}}

/* Abschnitte: etwas Abstand zwischen den Kästen */
[data-testid="stVerticalBlockBorderWrapper"] {{margin-bottom: 0.4rem;}}

/* Ergebnisse: grün hinterlegt */
[class*="st-key-erg_"] {{
    background: rgba({GRUEN}, 0.08);
    border-left: 4px solid rgba({GRUEN}, 0.75);
    border-radius: 0.5rem;
    padding: 0.6rem 0.9rem;
}}

/* Übernommene Werte und Übergaben: blaue Leiste */
.ww-leiste {{
    background: rgba({BLAU}, 0.10);
    border-left: 4px solid rgba({BLAU}, 0.8);
    border-radius: 0.5rem;
    padding: 0.45rem 0.9rem;
    margin: 0.1rem 0 0.6rem 0;
    font-size: 0.85rem;
    line-height: 1.6;
}}
.ww-leiste .titel {{font-weight: 700; margin-right: 0.5rem; white-space: nowrap;}}
.ww-leiste .wert {{white-space: nowrap; margin-right: 0.9rem;}}
.ww-leiste .hinweis {{display: block; opacity: 0.7; font-size: 0.78rem;}}

.spalten-titel {{font-size: 0.72rem; font-weight: 700; letter-spacing: 0.07em; text-transform: uppercase;
                 opacity: 0.7; margin: 0.2rem 0 0.25rem 0;}}

/* Ziel und Resultat oben auf jeder Seite */
[class*="st-key-ziel_"] {{
    background: rgba(131, 88, 255, 0.08);
    border: 1px solid rgba(131, 88, 255, 0.35);
    border-radius: 0.6rem;
    padding: 0.8rem 1.1rem 0.6rem 1.1rem;
    margin-bottom: 0.6rem;
}}
.ww-ziel-text {{font-size: 1.05rem; font-weight: 700; margin: 0 0 0.35rem 0;}}
[class*="st-key-ziel_"] [data-testid="stMetricValue"] {{font-size: 1.55rem;}}
.ww-erklaerung {{font-size: 0.85rem; opacity: 0.85; line-height: 1.55; margin: -0.3rem 0 0.4rem 0;}}

/* Schemas und Diagramme: abgerundete Karte */
[data-testid="stImage"] img, [data-testid="stPyplot"] img {{border-radius: 0.5rem;}}
</style>
"""


def stil_laden():
    """Einmal am Anfang der App aufrufen."""
    st.markdown(STIL_CSS, unsafe_allow_html=True)


def abschnitt(nummer, titel, beschrieb=None):
    """Kasten mit Rahmen und nummeriertem Titel. Verwendung: with abschnitt("2.1", "Titel"): ..."""
    kasten = st.container(border=True)
    kasten.markdown(f"#### {nummer}  {titel}")
    if beschrieb:
        kasten.caption(beschrieb)
    return kasten


def _leiste(symbol, titel, werte, hinweis=None):
    """Blaue Leiste mit Titel und Werten (HTML, damit sie immer gleich aussieht)."""
    teile = "".join(f'<span class="wert">{escape(str(name))} <b>{escape(str(wert))}</b></span>'
                    for name, wert in werte.items())
    zusatz = f'<span class="hinweis">{escape(hinweis)}</span>' if hinweis else ""
    st.markdown(f'<div class="ww-leiste"><span class="titel">{symbol} {escape(titel)}</span>{teile}{zusatz}</div>',
                unsafe_allow_html=True)


def uebernommen(schluessel, quelle, werte, hinweis=None):
    """Werte, die aus einem anderen Tab oder Abschnitt stammen. werte: {Bezeichnung: Text mit Einheit}.
    schluessel wird nicht mehr gebraucht, bleibt aber, damit die Aufrufe gleich bleiben."""
    _leiste("🔗", f"Übernommen aus {quelle}:", werte, hinweis)


def uebergabe(ziel, werte):
    """Leiste am Ende eines Tabs: was an den nächsten Tab weitergeht."""
    _leiste("➜", f"Weiter an {ziel}:", werte)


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


def mit_bild(verhaeltnis=(5, 2)):
    """Abschnitt zweigeteilt: links Inhalt (Eingaben, Ergebnisse, Rechenweg), rechts Schema."""
    return st.columns(verhaeltnis, gap="large", vertical_alignment="top")


def bild_zeigen(fig):
    """Zeigt eine Matplotlib-Figure und gibt den Speicher wieder frei."""
    st.pyplot(fig, width="stretch")
    plt.close(fig)


def ziel(schluessel, text, erklaerung=None):
    """Kopf eines Tabs: Ziel der Seite, kurze Erklärung und Platz für das Resultat.
    Gibt einen leeren Container zurück, der am Ende des Tabs mit resultat_kopf() gefüllt wird."""
    with st.container(key=f"ziel_{schluessel}"):
        spalten_titel("🎯 Ziel dieser Seite")
        st.markdown(f'<div class="ww-ziel-text">{text}</div>', unsafe_allow_html=True)
        if erklaerung:
            st.markdown(f'<div class="ww-erklaerung">{erklaerung}</div>', unsafe_allow_html=True)
        resultat = st.container()
    return resultat


def resultat_kopf():
    spalten_titel("🏁 Resultat")
