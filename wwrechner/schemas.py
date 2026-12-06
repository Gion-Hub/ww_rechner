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



# ---------------------------------------------------------------------
# Hilfsfunktion: Speicher mit Zonen (wie Handout Abb. 8)
# ---------------------------------------------------------------------

def _speicher_zonen(ax, x0, y0, b, h, zonen):
    """Zeichnet einen Speicher, von oben nach unten in Zonen aufgeteilt.
    zonen: Liste (Anteil 0..1, Farbe, Text links im Speicher, Text rechts daneben)."""
    y = y0 + h
    for anteil, farbe, text_innen, text_rechts in zonen:
        hoehe = h * anteil
        ax.add_patch(Rectangle((x0, y - hoehe), b, hoehe, fc=farbe, ec="none"))
        if hoehe > 0.25:
            ax.text(x0 + b / 2, y - hoehe / 2, text_innen, ha="center", va="center", fontsize=7.5)
        ax.plot([x0 + b, x0 + b + 0.35], [y - hoehe, y - hoehe], color=GRAU, lw=0.8, ls="--")
        if text_rechts:
            ax.text(x0 + b + 0.45, y - hoehe / 2, text_rechts, va="center", fontsize=7.5)
        y -= hoehe
    ax.add_patch(FancyBboxPatch((x0, y0), b, h, boxstyle="round,pad=0,rounding_size=0.25",
                                fill=False, ec=GRAU, lw=1.8))


# ---------------------------------------------------------------------
# ① Bedarf
# ---------------------------------------------------------------------

def schema_belegung(wohnungen, personen, einheit, anzahl, normbelegung):
    """①.1 Wohnungen als Kästchen mit Personen pro Wohnung, darunter das Total."""
    fig, ax = _leer((4.2, 2.8))
    ax.set_ylim(0, 6.5)
    if einheit == "Person":
        gezeigt = min(wohnungen, 6)
        b = 9.2 / gezeigt
        for i in range(gezeigt):
            x = 0.4 + i * b
            ax.add_patch(Rectangle((x, 3.0), b - 0.3, 2.0, fc="#eaf2fb", ec=BLAU, lw=1.4))
            ax.plot([x - 0.1, x + (b - 0.3) / 2, x + b - 0.2], [5.0, 5.9, 5.0], color=BLAU, lw=1.4)
            ax.text(x + (b - 0.3) / 2, 4.0, f"{personen / wohnungen:.1f} P", ha="center", va="center", fontsize=8)
        if wohnungen > gezeigt:
            ax.text(9.8, 4.0, f"+{wohnungen - gezeigt}", ha="right", va="center", fontsize=8)
        art = "Normbelegung aus Fläche" if normbelegung else "Personen direkt"
        ax.text(5, 2.3, f"{wohnungen} Wohnungen · {art}", ha="center", fontsize=7.5, color=GRAU)
        _kasten(ax, 2.6, 0.3, 4.8, 1.3, f"n_P = {personen:.1f} P", GRUEN, fett=True, fuellung="#e8f5ee")
    else:
        _kasten(ax, 1.5, 3.2, 7.0, 1.8, f"{anzahl:g} × {einheit}", BLAU, fuellung="#eaf2fb")
        _kasten(ax, 2.6, 0.3, 4.8, 1.3, f"n = {anzahl:g} {einheit}", GRUEN, fett=True, fuellung="#e8f5ee")
    fig.tight_layout(pad=0.2)
    return fig


def schema_tagesbedarf(anzahl, mittelwert, bedarf, energie, t_warm, t_kalt):
    """①.2 Säule: Mittelwert × n plus Streuungszuschlag = Tagesbedarf, daneben die Erwärmung."""
    fig, ax = _leer((4.2, 3.0))
    basis = mittelwert * anzahl
    zuschlag = max(bedarf - basis, 0)
    h_max = 5.6
    h_basis = h_max * basis / bedarf if bedarf else 0
    ax.add_patch(Rectangle((0.8, 0.6), 2.2, h_basis, fc="#eaf2fb", ec=BLAU, lw=1.4))
    ax.add_patch(Rectangle((0.8, 0.6 + h_basis), 2.2, h_max - h_basis, fc="#fbe9d4", ec=ORANGE, lw=1.4))
    ax.text(1.9, 0.6 + h_basis / 2, f"{mittelwert:g} × {anzahl:g}\n= {basis:.0f} l", ha="center", va="center",
            fontsize=7.5)
    ax.text(3.15, 0.6 + h_basis + (h_max - h_basis) / 2, f"+ Streuung\n{zuschlag:.0f} l", va="center",
            fontsize=7.5, color=ORANGE)
    ax.text(1.9, 6.45, f"V_W,d = {bedarf:.0f} l/d", ha="center", fontsize=8.5, fontweight="bold", color=GRUEN)
    _pfeil(ax, 5.0, 3.4, 6.2, 3.4, ROT)
    ax.text(5.6, 3.8, f"{t_kalt} → {t_warm} °C", ha="center", fontsize=7.5, color=ROT)
    _kasten(ax, 6.4, 2.6, 3.4, 1.6, f"Q_W =\n{energie:.1f} kWh/d", GRUEN, fett=True, fuellung="#e8f5ee")
    fig.tight_layout(pad=0.2)
    return fig


# ---------------------------------------------------------------------
# ③ Feinauslegung
# ---------------------------------------------------------------------

def schema_verluste_gebaeude(wohnungen, konzept, zirk_laenge, q_zirk, q_ausstoss, warmhaltung):
    """③.2 Gebäudeschnitt: Steigstrang warm gehalten, pro Geschoss eine Entnahmestelle mit Ausstoss."""
    fig, ax = _leer((4.2, 3.2))
    geschosse = min(wohnungen, 5)
    h = 6.0 / geschosse
    for i in range(geschosse):
        y = 0.6 + i * h
        ax.add_patch(Rectangle((1.0, y), 6.0, h, fc="white", ec=HELLGRAU, lw=1))
        ax.plot([2.0, 5.6], [y + h * 0.35] * 2, color=BLAU if not warmhaltung else ROT, lw=1.5)
        ax.plot([5.6, 5.6], [y + h * 0.35, y + h * 0.15], color=GRAU, lw=2)
        ax.text(5.8, y + h * 0.2, "•••", fontsize=7, color=ORANGE)
    farbe = ROT if warmhaltung else BLAU
    ax.plot([2.0, 2.0], [0.4, 0.6 + geschosse * h - 0.2], color=farbe, lw=4)
    ax.add_patch(FancyBboxPatch((1.5, -0.1), 1.0, 0.5, boxstyle="round,pad=0,rounding_size=0.1",
                                fc=HELLGRAU, ec=GRAU))
    ax.text(0.9, 3.6, f"L = {zirk_laenge} m", rotation=90, va="center", ha="right", fontsize=7.5, color=farbe)
    ax.text(7.3, 5.6, f"Warmhaltung\n{konzept[:1]}: {q_zirk:.2f} kWh/d", fontsize=7.5, color=ROT)
    ax.text(7.3, 2.0, f"Ausstoss\n{q_ausstoss:.2f} kWh/d", fontsize=7.5, color=ORANGE)
    if wohnungen > geschosse:
        ax.text(4.0, 7.0, f"(gezeichnet {geschosse} von {wohnungen} WE)", ha="center", fontsize=7, color=GRAU)
    fig.tight_layout(pad=0.2)
    return fig


def schema_waermebilanz(energie, q_speicher, q_zirk, q_ausstoss):
    """③.3 Speicher wie Handout Abb. 8: oben Nutzwärme Q_W, darunter die Wärmeverluste Q_W,ls."""
    fig, ax = _leer()
    gesamt = energie + q_speicher + q_zirk + q_ausstoss
    zonen = [
        (energie / gesamt, "#f4c7c3", f"Q_W\n{energie:.1f} kWh", "Nutzwärme"),
        (q_speicher / gesamt, "#fbe0bd", f"{q_speicher:.1f}", "Speicher"),
        (q_zirk / gesamt, "#fbd3a0", f"{q_zirk:.1f}", "warm geh. Leitungen"),
        (q_ausstoss / gesamt, "#f9c47f", f"{q_ausstoss:.1f}", "Ausstossleitungen"),
    ]
    _speicher_zonen(ax, 1.2, 0.5, 3.0, 6.2, zonen)
    ax.annotate("", xy=(0.7, 0.5), xytext=(0.7, 6.7), arrowprops=dict(arrowstyle="<->", color=GRUEN, lw=1.5))
    ax.text(0.5, 3.6, f"Q_W,gen,out = {gesamt:.1f} kWh/d", rotation=90, va="center", ha="right",
            fontsize=8, color=GRUEN, fontweight="bold")
    ax.text(7.2, 0.0, f"Verluste Q_W,ls = {gesamt - energie:.1f} kWh/d", ha="center", fontsize=7.5, color=ORANGE)
    fig.tight_layout(pad=0.2)
    return fig


def schema_stundenspitze(stunden_liter, q_spitze, methode):
    """③.4 Tagesprofil klein, stärkste Stunde hervorgehoben, dazu Q_W,pk."""
    fig, ax = plt.subplots(figsize=(4.2, 2.8))
    spitze = stunden_liter.index(max(stunden_liter))
    farben = [ORANGE if h == spitze else "#d9d9d9" for h in range(24)]
    ax.bar(range(24), stunden_liter, color=farben)
    ax.set_xticks(range(0, 24, 4))
    ax.set_xlabel("Uhrzeit [h]", fontsize=8)
    ax.set_ylabel("l/h", fontsize=8)
    ax.tick_params(labelsize=7)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title(f"Q_W,pk = {q_spitze:.2f} kWh  ({methode})", fontsize=8.5, color=ORANGE)
    fig.tight_layout(pad=0.3)
    return fig


def schema_speichervolumen(q_spitze, q_ladung, q_reserve, f_sto, v_erf, v_gewaehlt):
    """③.5 Gewählter Speicher (Umriss) mit den nötigen Zonen: Spitze, Ladung, Reserve, Misch-/Kaltzone."""
    fig, ax = _leer()
    massstab = max(v_erf, v_gewaehlt)
    h_gewaehlt = 6.2 * v_gewaehlt / massstab
    h_erf = 6.2 * v_erf / massstab
    bereit = q_spitze + q_ladung + q_reserve
    anteil_bereit = 1 / f_sto
    zonen = [
        (anteil_bereit * q_spitze / bereit, "#f4c7c3", f"Q_W,pk {q_spitze:.1f}", "Stundenspitze"),
        (anteil_bereit * q_ladung / bereit, "#f7d9d6", f"{q_ladung:.1f} kWh", "1 Ladung"),
    ]
    if q_reserve:
        zonen.append((anteil_bereit * q_reserve / bereit, "#fbe0bd", f"{q_reserve:.1f}", "Reserve Stufe"))
    zonen.append((1 - anteil_bereit, "#dbe8f6", f"f_sto {f_sto}", "Misch-/Kaltzone"))
    _speicher_zonen(ax, 1.5, 0.5, 2.8, h_erf, zonen)
    ok = v_gewaehlt >= v_erf
    ax.add_patch(FancyBboxPatch((1.3, 0.3), 3.2, h_gewaehlt + 0.4, boxstyle="round,pad=0,rounding_size=0.3",
                                fill=False, ec=GRUEN if ok else ROT, lw=2, ls="--"))
    ax.text(2.9, max(h_gewaehlt, h_erf) + 0.95, f"erforderlich {v_erf:.0f} l · gewählt {v_gewaehlt} l",
            ha="center", fontsize=8, color=GRUEN if ok else ROT, fontweight="bold")
    fig.tight_layout(pad=0.2)
    return fig


# ---------------------------------------------------------------------
# ④ Wärmeerzeugung
# ---------------------------------------------------------------------

def schema_ladeleistung(erzeuger_text, phi_gen, ladezyklen, ladezeit, q_gesamt, volumen):
    """④.1 Wärmeerzeuger → Ladeleistung → Speicher."""
    fig, ax = _leer((4.2, 2.6))
    ax.set_ylim(0, 6)
    _kasten(ax, 0.2, 2.0, 3.0, 2.0, erzeuger_text, GRAU, fuellung=HELLGRAU)
    _pfeil(ax, 3.4, 3.0, 6.0, 3.0, ROT, lw=2.5)
    ax.text(4.7, 3.5, f"Φ = {phi_gen:.1f} kW", ha="center", fontsize=9, color=ROT, fontweight="bold")
    ax.text(4.7, 2.2, f"{ladezyklen} × {ladezeit} h", ha="center", fontsize=7.5, color=GRAU)
    ax.add_patch(FancyBboxPatch((6.3, 0.8), 2.4, 4.4, boxstyle="round,pad=0,rounding_size=0.3",
                                fc="#f7d9d6", ec=GRAU, lw=1.6))
    ax.text(7.5, 3.0, f"{volumen} l", ha="center", va="center", fontsize=9, fontweight="bold")
    ax.text(5.0, 0.2, f"Q_W,gen,out = {q_gesamt:.1f} kWh/d", ha="center", fontsize=7.5, color=GRUEN)
    fig.tight_layout(pad=0.2)
    return fig


def schema_endenergie(erzeuger, eta, q_gesamt):
    """④.3 Energiefluss: Endenergie (+ Umweltwärme bzw. − Verluste) = Wärme."""
    fig, ax = _leer((4.2, 2.8))
    ax.set_ylim(0, 6.5)
    if eta is None:
        ax.text(5, 3, "keine Angabe in Abb. 22", ha="center", fontsize=9, color=GRAU)
        return fig
    e = q_gesamt / eta
    groesst = max(e, q_gesamt)
    def balken(y, wert, farbe, text):
        b = 6.5 * wert / groesst
        ax.add_patch(Rectangle((0.3, y), b, 1.0, fc=farbe, ec="none"))
        ax.text(0.4 + b, y + 0.5, text, va="center", fontsize=7.5)
    if erzeuger == "Wärmepumpe":
        balken(4.6, e, "#f3dc8e", f"Strom {e:.1f} kWh/d")
        balken(3.2, q_gesamt - e, "#c6dfa6", f"Umweltwärme {q_gesamt - e:.1f}")
        balken(1.2, q_gesamt, ROT, f"Wärme {q_gesamt:.1f} kWh/d")
        ax.text(5, 0.3, f"COP = {eta:.2f}", ha="center", fontsize=8.5, fontweight="bold")
    else:
        balken(4.6, e, "#d2b48c", f"Holz {e:.1f} kWh/d")
        balken(3.2, e - q_gesamt, "#d9d9d9", f"Verluste {e - q_gesamt:.1f}")
        balken(1.2, q_gesamt, ROT, f"Wärme {q_gesamt:.1f} kWh/d")
        ax.text(5, 0.3, f"η = {eta:.2f}", ha="center", fontsize=8.5, fontweight="bold")
    fig.tight_layout(pad=0.2)
    return fig
