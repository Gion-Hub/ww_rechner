"""Schematische Abbildungen zu den Rechenschritten, mit den aktuellen Zahlen.

Jede Funktion bekommt fertige Werte (keine Berechnungen hier) und gibt eine Figure zurück.
Farben: warm rot, kalt blau, Verlust orange, Ergebnis grün.
"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

ROT = "#c4372b"
BLAU = "#2f6db5"
ORANGE = "#e08a1e"
GRUEN = "#2e8b57"
GRAU = "#555555"
HELLGRAU = "#e6e6e6"
FIGUR = (4.2, 3.2)


def _leer(groesse=FIGUR):
    """Figure ohne Achsen, Koordinaten 0..10 × 0..7.5."""
    fig, ax = plt.subplots(figsize=groesse)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.5)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def _kasten(ax, x, y, b, h, text, farbe=GRAU, fett=False, fuellung="white"):
    ax.add_patch(FancyBboxPatch((x, y), b, h, boxstyle="round,pad=0.05,rounding_size=0.2",
                                fc=fuellung, ec=farbe, lw=1.6))
    ax.text(x + b / 2, y + h / 2, text, ha="center", va="center", fontsize=8.5,
            color="black", fontweight="bold" if fett else "normal")


def _pfeil(ax, x1, y1, x2, y2, farbe=GRAU, text=None, lw=1.6):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=12, color=farbe, lw=lw))
    if text:
        ax.text((x1 + x2) / 2 + 0.15, (y1 + y2) / 2, text, fontsize=7.5, color=farbe, va="center")


# ---------------------------------------------------------------------
# ② Grobauslegung
# ---------------------------------------------------------------------

def schema_waermebedarf_grob(anzahl, einheit, q_pro_einheit, q_grob, zuschlag, v_tag):
    """②.1 Flussbild: Einheiten × Kennwert → Q'W → +Verluste → Tagesvolumen."""
    fig, ax = _leer()
    _kasten(ax, 0.2, 5.4, 4.2, 1.5, f"{anzahl:g} {einheit}\n(aus ①)", BLAU, fuellung="#eaf2fb")
    _kasten(ax, 5.6, 5.4, 4.2, 1.5, f"q'W = {q_pro_einheit:g}\nkWh/d pro {einheit}", BLAU, fuellung="#eaf2fb")
    ax.text(5.0, 6.15, "×", ha="center", va="center", fontsize=14)
    _pfeil(ax, 5.0, 5.3, 5.0, 4.5)
    _kasten(ax, 2.6, 3.0, 4.8, 1.4, f"Q'W = {q_grob:.1f} kWh/d", GRUEN, fett=True, fuellung="#e8f5ee")
    _pfeil(ax, 5.0, 2.9, 5.0, 2.1, ORANGE, f"× {zuschlag} (+50 % Verluste)")
    _kasten(ax, 2.6, 0.4, 4.8, 1.6, f"V_W,d = {v_tag:.0f} l/d\n(÷ 0.058 kWh/l)", GRUEN, fett=True, fuellung="#e8f5ee")
    fig.tight_layout(pad=0.2)
    return fig


def schema_speicher_grob(volumen_l, stutzen, daemmung, q_speicher):
    """②.2 Speicher mit Dämmung, wasserführenden Stutzen und Verlustpfeilen."""
    fig, ax = _leer()
    dicke = 0.55 if daemmung == "Zielwert" else 0.3
    x0, y0, b, h = 3.0, 0.6, 2.6, 5.6
    # Dämmung (gelb) und Speicher
    ax.add_patch(FancyBboxPatch((x0 - dicke, y0 - dicke), b + 2 * dicke, h + 2 * dicke,
                                boxstyle="round,pad=0,rounding_size=0.6", fc="#f6e7a8", ec="#b89b2c", lw=1))
    ax.add_patch(FancyBboxPatch((x0, y0), b, h, boxstyle="round,pad=0,rounding_size=0.5",
                                fc="white", ec=GRAU, lw=1.6))
    # Temperaturverlauf: oben warm, unten kalt
    for i in range(20):
        anteil = i / 19
        farbe = (0.77 * anteil + 0.18 * (1 - anteil), 0.22 * anteil + 0.43 * (1 - anteil),
                 0.17 * anteil + 0.71 * (1 - anteil), 0.25)
        ax.add_patch(Rectangle((x0 + 0.1, y0 + 0.2 + i * (h - 0.4) / 20), b - 0.2, (h - 0.4) / 20,
                               fc=farbe, ec="none"))
    ax.text(x0 + b / 2, y0 + h / 2, f"{volumen_l:.0f} l", ha="center", va="center", fontsize=11, fontweight="bold")
    # Stutzen links verteilt, Zirkulation (5.) rechts oben
    links = min(stutzen, 4)
    for i in range(links):
        y = y0 + 0.6 + i * (h - 1.2) / max(links - 1, 1)
        ax.plot([x0 - dicke - 0.7, x0], [y, y], color=GRAU, lw=3, solid_capstyle="butt")
    for i in range(stutzen - links):
        y = y0 + h - 0.7 - i * 0.6
        ax.plot([x0 + b, x0 + b + dicke + 0.7], [y, y], color=GRAU, lw=3, solid_capstyle="butt")
    ax.text(x0 - dicke - 0.8, y0 + h + 0.55, f"n_cp = {stutzen} Stutzen", fontsize=8, color=GRAU)
    # Verlustpfeile
    for y in (y0 + 0.9, y0 + 2.4, y0 + 3.9):
        _pfeil(ax, x0 + b + dicke + 0.1, y, x0 + b + dicke + 1.4, y, ORANGE)
    ax.text(x0 + b + dicke + 1.5, y0 + 2.4, f"Q'W,sto,ls\n{q_speicher:.2f}\nkWh/d",
            fontsize=8.5, color=ORANGE, va="center", fontweight="bold")
    ax.text(x0 - dicke - 0.8, 0.0, f"Dämmung: {daemmung}", fontsize=8, color="#8a7420")
    fig.tight_layout(pad=0.2)
    return fig


def _strang(ax, x, art, aktiv, xi, titel):
    """Ein Mini-Steigstrang für ein Warmhaltekonzept."""
    alpha = 1.0 if aktiv else 0.35
    unten, oben = 1.3, 6.0
    if art == "A":       # Vorlauf + Rücklauf getrennt, Pumpe im Rücklauf
        ax.plot([x - 0.35, x - 0.35], [unten, oben], color=ROT, lw=3, alpha=alpha)
        ax.plot([x + 0.35, x + 0.35], [unten, oben], color=BLAU, lw=2, alpha=alpha)
        ax.plot([x - 0.35, x + 0.35], [oben, oben], color=GRAU, lw=2, alpha=alpha)
        ax.add_patch(plt.Circle((x + 0.35, 2.2), 0.28, fc="white", ec=GRAU, lw=1.5, alpha=alpha))
        ax.text(x + 0.35, 2.2, "P", ha="center", va="center", fontsize=6.5, alpha=alpha)
    elif art == "B":     # Rohr-an-Rohr: Rücklauf dünn innen/anliegend
        ax.plot([x, x], [unten, oben], color=ROT, lw=6, alpha=alpha)
        ax.plot([x + 0.18, x + 0.18], [unten, oben], color=BLAU, lw=1.5, alpha=alpha)
        ax.add_patch(plt.Circle((x + 0.55, 2.2), 0.28, fc="white", ec=GRAU, lw=1.5, alpha=alpha))
        ax.text(x + 0.55, 2.2, "P", ha="center", va="center", fontsize=6.5, alpha=alpha)
    else:                # Warmhalteband: Zickzack entlang dem Vorlauf
        ax.plot([x, x], [unten, oben], color=ROT, lw=3, alpha=alpha)
        ys = [unten + i * (oben - unten) / 16 for i in range(17)]
        xs = [x + (0.25 if i % 2 else -0.25) for i in range(17)]
        ax.plot(xs, ys, color=ORANGE, lw=1.2, alpha=alpha)
    # Speicher unten
    ax.add_patch(FancyBboxPatch((x - 0.6, 0.3), 1.2, 0.9, boxstyle="round,pad=0,rounding_size=0.2",
                                fc=HELLGRAU, ec=GRAU, alpha=alpha))
    ax.text(x, 6.75, titel, ha="center", fontsize=8, fontweight="bold" if aktiv else "normal", alpha=max(alpha, 0.6))
    farbe = GRUEN if xi <= 0.5 else ROT
    ax.text(x, -0.25, f"ξ = {xi * 100:.0f} %", ha="center", fontsize=8.5, color=farbe,
            fontweight="bold" if aktiv else "normal", alpha=max(alpha, 0.6))
    if aktiv:
        ax.add_patch(FancyBboxPatch((x - 1.3, -0.7), 2.6, 7.9, boxstyle="round,pad=0,rounding_size=0.3",
                                    fill=False, ec=GRUEN, lw=2))


def schema_warmhaltekonzepte(xi_werte, gewaehlt):
    """②.3 Drei Mini-Stränge A/B/C, das gewählte Konzept grün umrandet. xi_werte: {Konzept: ξ}."""
    fig, ax = _leer()
    ax.set_ylim(-0.8, 7.4)
    titel = {"A": "A konventionell", "B": "B Rohr-an-Rohr", "C": "C Warmhalteband"}
    for x, (konzept, xi) in zip((1.7, 5.0, 8.3), xi_werte.items()):
        art = konzept[0]
        _strang(ax, x, art, konzept == gewaehlt, xi, titel[art])
    fig.tight_layout(pad=0.2)
    return fig


def schema_ausstoss(abschnitte, warm_gehalten, armatur, inhalt_l, t_em, t_max):
    """②.4 Leitung vom warm gehaltenen Teil bis zur Armatur. abschnitte: Liste (Name, d_mm, L_m)."""
    fig, ax = _leer((4.2, 2.6))
    ax.set_ylim(0, 6)
    gesamt = sum(l for _, _, l in abschnitte) or 1
    x = 0.3
    # warm gehaltener Teil (nur angedeutet)
    if warm_gehalten:
        ax.plot([x, x + 1.4], [3.2, 3.2], color=ROT, lw=6, solid_capstyle="butt")
        ax.text(x + 0.7, 4.0, "warm\ngehalten", ha="center", fontsize=7, color=ROT)
        x += 1.4
    breite = 9.0 - x
    for name, d_mm, l_m in abschnitte:
        b = breite * l_m / gesamt
        dicke = 2 + d_mm / 3
        ax.plot([x, x + b], [3.2, 3.2], color=BLAU, lw=dicke, solid_capstyle="butt")
        ax.plot([x, x], [2.7, 3.7], color="white", lw=1.5)
        ax.text(x + b / 2, 3.95, name, ha="center", fontsize=7)
        ax.text(x + b / 2, 2.25, f"Ø{d_mm:g} · {l_m:g} m", ha="center", fontsize=7, color=BLAU)
        x += b
    # Armatur
    ax.plot([x, x + 0.3, x + 0.3], [3.2, 3.2, 2.5], color=GRAU, lw=3)
    ax.text(x + 0.3, 1.7, armatur, ha="center", fontsize=7.5)
    farbe = GRUEN if t_em <= t_max else ROT
    ax.text(5.0, 0.6, f"V = {inhalt_l:.2f} l  →  t_em = {t_em:.1f} s  (max. {t_max} s)",
            ha="center", fontsize=8.5, color=farbe, fontweight="bold")
    ax.text(5.0, 5.3, "auszustossendes Wasser (kalt)", ha="center", fontsize=7.5, color=BLAU)
    fig.tight_layout(pad=0.2)
    return fig

