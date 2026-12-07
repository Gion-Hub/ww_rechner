"""Streamlit-Oberfläche. Nur Eingaben und Anzeige, keine Formeln."""

import pandas as pd
import streamlit as st

from wwrechner.berechnung import (
    aufrunden,
    ausstossverlust_kwh,
    ausstosszeit_s,
    bedarf_mit_streuung,
    bereitschaftsvolumen_kwh,
    endenergie_kwh,
    endenergie_jahr_kwh,
    ladeleistung_kw,
    leitungsinhalt_l,
    normbelegung,
    profil_normieren,
    reserve_ladezeit_kwh,
    speicher_austrittstemperatur,
    speicher_genuegt,
    speicherverlust_kwh,
    speichervolumen_erforderlich_l,
    spitzenstunde,
    stundenspitze_formel_kwh,
    stundenspitze_zapfung_kwh,
    tagesvolumen_grob_l,
    verbrauch_pro_stunde,
    waermebedarf_gesamt_kwh,
    waermebedarf_grob_kwh,
    waermebedarf_kwh,
    warmhaltekonzept_auswerten,
    wirkungsgrad_holz,
)
from wwrechner.datenbank import (
    gruppen_laden,
    nutzungen_laden,
    nutzungstage_laden,
    profil_laden,
    profilnamen_laden,
)
from wwrechner.diagramme import (
    ladeverlauf_diagramm,
    speicher_einzeln,
    speicher_schema,
    summenlinien_diagramm,
    tagesprofil_diagramm,)

from wwrechner.schemas import (
    schema_ausstoss,
    schema_belegung,
    schema_endenergie,
    schema_ladeleistung,
    schema_speicher_grob,
    schema_speichervolumen,
    schema_stundenspitze,
    schema_tagesbedarf,
    schema_verluste_gebaeude,
    schema_waermebedarf_grob,
    schema_waermebilanz,
    schema_warmhaltekonzepte,
)
from wwrechner.summenlinie import (
    ladeanteile,
    ladung_pro_stunde_kwh,
    speicherbedarf_kwh,
    speicherinhalt_kwh,
    summenlinie,
    zapfung_pro_stunde_kwh,)

from wwrechner.bericht import als_csv, stundentabelle

from wwrechner.ladung import ladung_auswerten, ladung_simulieren
from wwrechner.oberflaeche import (
    abschnitt,
    bild_zeigen,
    eingaben_ergebnisse,
    ergebnisse,
    mit_bild,
    rechenweg,
    spalten_titel,
    resultat_kopf,
    stil_laden,
    uebergabe,
    uebernommen,
    ziel,
)
from wwrechner.tabellen import (
    AUSSTOSS_10S,
    AUSSTOSS_15S,
    AUSSTOSSZEIT_MIT_WARMHALTUNG,
    AUSSTOSSZEIT_OHNE_WARMHALTUNG,
    BEZUGSFLAECHE,
    C_WASSER,
    DAEMMUNG_SPEICHER,
    DURCHFLUSS_ARMATUR,
    ETA_HOLZ_WW,
    F_STO,
    GEWICHTUNG_HILFSENERGIE,
    JAHRESFAKTOR,
    KWH_PRO_LITER,
    PUMPE,
    SPEICHER_VERLUST_FAKTOR,
    STANDARD_SPITZE_L,
    STUTZEN_ZUSCHLAG,
    T_KALTWASSER,
    T_WARMWASSER,
    TAGE_PRO_JAHR,
    VERLUSTZAHL_GRENZWERT,
    VERLUSTZAHL_ZIELWERT,
    WARMHALTEKONZEPTE,
    ZUSCHLAG_VERLUSTE_GROB,
)

st.set_page_config(page_title="Warmwasser-Rechner SIA 385/2", layout="wide")

stil_laden()

st.title("Warmwasser-Rechner SIA 385/2")
st.caption("Trinkwarmwasser-Speicherauslegung · Philipp & Gion")

tab_bedarf, tab_grob, tab_fein, tab_erzeuger = st.tabs(
    ["① WW-Tagesbedarf", "② Speicher (Grobauslegung)", "③ Speicher (Feinauslegung)", "④ Wärmeerzeugung und Ladeprinzip"]
)


# =====================================================================
# ① WW-Tagesbedarf
# =====================================================================
with tab_bedarf:
    resultat = ziel(
        "b", "Wie viel Warmwasser braucht das Gebäude pro Tag, und wann wird es gezapft?",
        "Hier werden <b>Nutzung und Belegung</b> eingegeben – als einzige Stelle im Programm. "
        "Mit den Kennwerten nach SIA 385/2 (Mittelwert plus Streuungszuschlag) ergeben sich Tagesbedarf, "
        "Wärmebedarf und Tagesprofil. Grobauslegung ② und Feinauslegung ③ bauen darauf auf.",
    )

    # --- 1.1 Nutzung und Belegung ---
    with abschnitt("1.1", "Nutzung und Belegung",
                   "Kennwerte aus der Datenbank (SIA 385/2, Anhang A.3). Bei Wohnen Personen direkt "
                   "oder über die Normbelegung aus der Wohnungsfläche."):
        inhalt, bild = mit_bild()
        with inhalt:
            ein, erg = eingaben_ergebnisse("b1")
            with ein:
                e1, e2 = st.columns(2)
                with e1:
                    gruppe = st.selectbox("Gruppe", gruppen_laden())
                with e2:
                    nutzungen = nutzungen_laden(gruppe)
                    bezeichnungen = (nutzungen["nutzung"] + " – " + nutzungen["standard"]).tolist()
                    wahl = st.selectbox("Nutzung", bezeichnungen)
                    nutzung = nutzungen.iloc[bezeichnungen.index(wahl)]

                e1, e2, e3 = st.columns(3)
                with e1:
                    wohnungen = st.number_input("Anzahl Wohnungen N_WE", min_value=1, max_value=200, value=2)
                normbelegung_aktiv = False
                if nutzung["einheit"] == "Person":
                    with e2:
                        if gruppe == "Wohnen":
                            belegung = st.radio("Personen bestimmen", ["Normbelegung aus Fläche", "Direkt eingeben"])
                            normbelegung_aktiv = belegung == "Normbelegung aus Fläche"
                    with e3:
                        if normbelegung_aktiv:
                            flaeche_we = st.number_input("Fläche pro Wohnung A_NF [m²]", min_value=20, max_value=1000,
                                                         value=200, step=10)
                            personen_pro_we = round(normbelegung(flaeche_we), 1)
                            personen = personen_pro_we * wohnungen
                        else:
                            personen = st.number_input("Anzahl Personen n_P", min_value=1.0, max_value=5000.0,
                                                       value=8.0, step=1.0)
                    anzahl_be = personen
                else:
                    with e2:
                        anzahl_be = st.number_input(f"Anzahl {nutzung['einheit']}", min_value=1, max_value=5000,
                                                    value=20)
                    with e3:
                        personen = st.number_input("Anzahl Personen n_P", min_value=1.0, max_value=5000.0,
                                                   value=8.0, step=1.0,
                                                   help="Für Stundenspitze und Ausstossverluste in ③")

            with erg:
                r1, r2 = st.columns(2)
                r1.metric("Personen n_P", f"{personen:.1f} P")
                r2.metric(f"Bezugseinheiten ({nutzung['einheit']})", f"{anzahl_be:g}")
                r1.metric("Warmwasser V_W pro Einheit", f"{nutzung['vw_l']:g} l/d", f"σ = {nutzung['sigma_v']:g} l/d",
                          delta_color="off", delta_arrow="off")
                r2.metric("Wärme Q_W pro Einheit", f"{nutzung['qw_kwh']:g} kWh/d", f"σ = {nutzung['sigma_q']:g} kWh/d",
                          delta_color="off", delta_arrow="off")

            if normbelegung_aktiv:
                rechenweg([
                    f"**Normbelegung:** n_P,WE = 3.3 − 2 / (1 + (A_NF / {BEZUGSFLAECHE})³) "
                    f"= 3.3 − 2 / (1 + ({flaeche_we} / {BEZUGSFLAECHE})³) = {normbelegung(flaeche_we):.2f} "
                    f"→ gerundet **{personen_pro_we} P/WE**",
                    f"**Personen:** n_P = n_P,WE × N_WE = {personen_pro_we} × {wohnungen} = **{personen:.1f} P**",
                ])
        with bild:
            bild_zeigen(schema_belegung(wohnungen, personen, nutzung["einheit"], anzahl_be, normbelegung_aktiv))

    # --- 1.2 Tagesbedarf ---
    with abschnitt("1.2", "Tagesbedarf und Wärmebedarf",
                   "Mittelwert plus Sicherheitszuschlag für die Streuung. Ab 10 Einheiten gleicht sich die "
                   "Streuung teilweise aus (Zuschlag geteilt durch √n)."):
        inhalt, bild = mit_bild()
        with inhalt:
            uebernommen("b2", "1.1", {
                "Bezugseinheiten n": f"{anzahl_be:g}",
                "V_W": f"{nutzung['vw_l']:g} l/d",
                "σ_V": f"{nutzung['sigma_v']:g} l/d",
            })
            ein, erg = eingaben_ergebnisse("b2")
            with ein:
                e1, e2 = st.columns(2)
                with e1:
                    t_warm = st.number_input("Warmwassertemperatur θ_W [°C]", min_value=40, max_value=80,
                                             value=T_WARMWASSER)
                with e2:
                    t_kalt = st.number_input("Kaltwassertemperatur θ_c [°C]", min_value=0, max_value=30,
                                             value=T_KALTWASSER)

            bedarf = bedarf_mit_streuung(nutzung["vw_l"], nutzung["sigma_v"], anzahl_be)
            energie = waermebedarf_kwh(bedarf, t_warm, t_kalt)

            with erg:
                r1, r2 = st.columns(2)
                r1.metric("Tagesbedarf V_W,d", f"{bedarf:.0f} l/d")
                r2.metric("Wärmebedarf (Nutzwärme) Q_W", f"{energie:.2f} kWh/d")

            if anzahl_be >= 10:
                streuung_text = (f"n = {anzahl_be:g} ≥ 10 → V_W,d = (V_W + 2·σ/√n) · n = "
                                 f"({nutzung['vw_l']:g} + 2·{nutzung['sigma_v']:g}/√{anzahl_be:g}) · {anzahl_be:g}")
            else:
                streuung_text = (f"n = {anzahl_be:g} < 10 → V_W,d = (V_W + 2·σ) · n = "
                                 f"({nutzung['vw_l']:g} + 2·{nutzung['sigma_v']:g}) · {anzahl_be:g}")
            rechenweg([
                f"**Tagesbedarf:** {streuung_text} = **{bedarf:.0f} l/d**",
                f"**Wärmebedarf:** Q_W = V_W,d · c_W · (θ_W − θ_c) = {bedarf:.0f} l · {C_WASSER} Wh/(l·K) · "
                f"({t_warm} − {t_kalt}) K / 1000 = **{energie:.2f} kWh/d**",
            ])
        with bild:
            bild_zeigen(schema_tagesbedarf(anzahl_be, nutzung["vw_l"], bedarf, energie, t_warm, t_kalt))

    # --- 1.3 Tagesprofil ---
    with abschnitt("1.3", "Tagesprofil", "Verteilung des Tagesbedarfs auf die 24 Stunden."):
        uebernommen("b3", "1.2", {"Tagesbedarf V_W,d": f"{bedarf:.0f} l/d"})
        ein, erg = eingaben_ergebnisse("b3")
        with ein:
            profilnamen = profilnamen_laden()
            profil_name = st.selectbox("Tagesprofil", profilnamen, index=profilnamen.index(nutzung["profil"]))
            ruhetage, nutzungstage = nutzungstage_laden(profil_name)
            st.caption(f"{ruhetage} Ruhetage pro Woche · {nutzungstage} Nutzungstage pro Jahr")
            with st.expander("Profil anpassen"):
                st.caption("Werte aus der Datenbank, hier änderbar. Die Rechnung normiert sie auf 100 %.")
                profil_tabelle = st.data_editor(
                    pd.DataFrame({"Stunde": [f"{h:02d}–{h + 1:02d}" for h in range(24)],
                                  "Wert": profil_laden(profil_name)}),
                    hide_index=True, disabled=["Stunde"], key=f"profil_{profil_name}",
                    column_config={"Wert": st.column_config.NumberColumn(min_value=0.0, step=0.1)},
                )

        profil = profil_normieren(profil_tabelle["Wert"].fillna(0).tolist())
        stunden_liter = verbrauch_pro_stunde(bedarf, profil)
        stunde, liter = spitzenstunde(stunden_liter)

        with erg:
            st.metric("Spitzenstunde", f"{stunde:02d}–{stunde + 1:02d} Uhr", f"{liter:.1f} l/h",
                      delta_color="off", delta_arrow="off")

        bild, _ = st.columns([5, 2], gap="large")
        with bild:
            st.pyplot(tagesprofil_diagramm(stunden_liter))
        tabelle = pd.DataFrame([stunden_liter], index=["Verbrauch [l/h]"], columns=[f"{h:02d}" for h in range(24)])
        st.dataframe(tabelle.round(0), width="stretch")

        st.download_button(
            "Tagesprofil als CSV herunterladen",
            data=als_csv(stundentabelle(profil, stunden_liter)),
            file_name=f"tagesprofil_{profil_name}.csv",
            mime="text/csv",
        )
        rechenweg([
            "**Stundenwert:** V_h = V_W,d · Anteil_h / 100 (Anteile in % aus dem Tagesprofil)",
            f"**Spitzenstunde:** {stunde:02d}–{stunde + 1:02d} Uhr, {bedarf:.0f} l/d · "
            f"{liter / bedarf * 100:.2f} % = **{liter:.1f} l/h**",
        ])

    with st.expander(f"Kennwerte {gruppe} aus der Datenbank (SIA 385/2, Anhang A.3)"):
        st.dataframe(nutzungen, hide_index=True, width="stretch")

    with resultat:
        resultat_kopf()
        r1, r2, r3, r4 = st.columns(4)
        r1.metric("Personen n_P", f"{personen:.1f} P")
        r2.metric("Tagesbedarf V_W,d", f"{bedarf:.0f} l/d")
        r3.metric("Wärmebedarf Q_W", f"{energie:.2f} kWh/d")
        r4.metric("Spitzenstunde", f"{stunde:02d}–{stunde + 1:02d} Uhr", f"{liter:.1f} l/h",
                  delta_color="off", delta_arrow="off")


# =====================================================================
# ② Speicher (Grobauslegung, Vorprojekt)
# =====================================================================
with tab_grob:
    resultat = ziel(
        "g", "Warmhaltekonzept über die Warmwasser-Verlustzahl ξ wählen.",
        "Die <b>Verlustzahl ξ</b> sagt, wie viel Energie die Warmwasserversorgung zusätzlich zur Nutzwärme braucht: "
        "ξ = (Speicherverlust + f_hl · Warmhalteverlust + 2.5 · Hilfsenergie) / Wärmebedarf. "
        "Strom für Pumpe oder Warmhalteband zählt 2.5-fach. SIA 385/1 verlangt <b>ξ ≤ 50 %</b> (Grenzwert), "
        "anzustreben sind <b>≤ 40 %</b> (Zielwert). Mit einfachen Kennwerten werden die Konzepte A/B/C verglichen "
        "und die Ausstosszeit geprüft. Das gewählte Konzept geht in die Feinauslegung ③.",
    )

    # --- 2.1 Wärmebedarf grob ---
    with abschnitt("2.1", "Wärmebedarf grob",
                   "Grobauslegung mit dem Mittelwert pro Einheit (ohne Streuungszuschlag) und pauschal "
                   "+50 % für Speicher- und Verteilverluste."):
        inhalt, bild = mit_bild()
        with inhalt:
            q_pro_einheit = nutzung["qw_kwh"]
            uebernommen("g1", "①", {
                "Nutzung": f"{nutzung['nutzung']} – {nutzung['standard']}",
                f"Bezugseinheiten ({nutzung['einheit']})": f"{anzahl_be:g}",
                "Mittelwert q'W": f"{q_pro_einheit:g} kWh/d",
            })
            q_grob = waermebedarf_grob_kwh(anzahl_be, q_pro_einheit)
            v_tag = tagesvolumen_grob_l(q_grob)

            with ergebnisse("g1"):
                r1, r2, r3 = st.columns(3)
                r1.metric("Wärmebedarf Q'W", f"{q_grob:.1f} kWh/d")
                r2.metric("Tagesvolumen V_W,d", f"{v_tag:.0f} l/d")
                r3.metric("zum Vergleich: Q_W aus ① (mit Streuung)", f"{energie:.1f} kWh/d")

            rechenweg([
                f"**Wärmebedarf:** Q'W = n × q'W = {anzahl_be:g} × {q_pro_einheit:g} kWh/d = **{q_grob:.1f} kWh/d**",
                f"**Tagesvolumen:** V_W,d = Q'W × {ZUSCHLAG_VERLUSTE_GROB} / {KWH_PRO_LITER} kWh/l "
                f"= {q_grob:.1f} × {ZUSCHLAG_VERLUSTE_GROB} / {KWH_PRO_LITER} = **{v_tag:.0f} l/d**  "
                f"(Zuschlag +50 % für Speicher- und Verteilverluste)",
            ])
        with bild:
            bild_zeigen(schema_waermebedarf_grob(anzahl_be, nutzung["einheit"], q_pro_einheit, q_grob, ZUSCHLAG_VERLUSTE_GROB, v_tag))


    # --- 2.2 Speicher und Speicherverlust ---
    with abschnitt("2.2", "Speicher und Speicherverlust",
                   "Angenommener Speicher für die Grobauslegung. Der Speicherverlust geht in die Verlustzahl ξ ein."):
        inhalt, bild = mit_bild()
        with inhalt:
            uebernommen("g2", "2.1", {"Tagesvolumen V_W,d": f"{v_tag:.0f} l/d"},
                        hinweis="Startwert Speichervolumen: V_W,d auf 100 l aufgerundet.")
            ein, erg = eingaben_ergebnisse("g2")
            with ein:
                e1, e2, e3 = st.columns(3)
                with e1:
                    v_grob = st.number_input("Angenommenes Speichervolumen [l]", min_value=50, max_value=20000,
                                             value=aufrunden(v_tag), step=50)
                with e2:
                    stutzen_grob = st.number_input("Wasserführende Stutzen n_cp", min_value=2, max_value=10, value=5,
                                                   help="Handout S. 19: 4 Stutzen + Zirkulationsanschluss = 5")
                with e3:
                    daemmung = st.radio("Speicherdämmung", list(DAEMMUNG_SPEICHER.keys()), horizontal=True)

            daemmfaktor = DAEMMUNG_SPEICHER[daemmung]
            q_sto_grob = speicherverlust_kwh(v_grob, stutzen_grob, daemmfaktor)

            with erg:
                st.metric("Speicherverlust Q'W,sto,ls", f"{q_sto_grob:.2f} kWh/d")

            rechenweg([
                f"**Speicherverlust:** Q'W,sto,ls = ({SPEICHER_VERLUST_FAKTOR} · √V + {STUTZEN_ZUSCHLAG} · (n_cp − 2)) · f_Dämmung",
                f"= ({SPEICHER_VERLUST_FAKTOR} · √{v_grob} + {STUTZEN_ZUSCHLAG} · ({stutzen_grob} − 2)) · {daemmfaktor} "
                f"= **{q_sto_grob:.2f} kWh/d**",
            ])
        with bild:
            bild_zeigen(schema_speicher_grob(v_grob, stutzen_grob, daemmung, q_sto_grob))


    # --- 2.3 Warmhaltekonzepte und Verlustzahl ---
    with abschnitt("2.3", "Warmhaltekonzepte und Verlustzahl ξ",
                   "Vergleich A/B/C. Die Verlustzahl ξ = Verluste / Nutzwärme muss ≤ 50 % (Grenzwert) sein, "
                   "Ziel ≤ 40 %."):
        inhalt, bild = mit_bild()
        with inhalt:
            uebernommen("g3", "① / 2.1 / 2.2", {
                "Wohnungen N_WE": f"{wohnungen}",
                "Wärmebedarf Q'W": f"{q_grob:.1f} kWh/d",
                "Speicherverlust Q'W,sto,ls": f"{q_sto_grob:.2f} kWh/d",
            })
            spalten_titel("✏️ Eingaben")
            e1, e2, e3 = st.columns(3)
            with e1:
                vorlauf_we = st.number_input("Vorlauf pro WE l_WWV [m]", min_value=0.0, max_value=500.0,
                                             value=10.0, step=1.0)
            with e2:
                ruecklauf_we = st.number_input("Rücklauf pro WE l_WWR [m]", min_value=0.0, max_value=500.0,
                                               value=10.0, step=1.0, help="Zählt nur bei konventioneller Zirkulation")
            with e3:
                pumpenansatz = st.radio("Pumpenleistung", list(PUMPE.keys()), horizontal=True)

            auswertung_konzepte = {}
            zeilen = []
            for konzept in WARMHALTEKONZEPTE:
                r = warmhaltekonzept_auswerten(konzept, wohnungen, vorlauf_we, ruecklauf_we,
                                               q_sto_grob, q_grob, pumpenansatz)
                auswertung_konzepte[konzept] = r
                zeilen.append({
                    "Konzept": konzept,
                    "Länge [m]": r["laenge_m"],
                    "Q'W,hl,ls [kWh/d]": r["q_warmhaltung"],
                    "Pumpe [W]": r["pumpe_w"],
                    "E'W,aux [kWh/d]": r["e_hilf"],
                    "ξ [%]": r["xi"] * 100,
                    "Grenzwert 50 %": "✓" if r["xi"] <= VERLUSTZAHL_GRENZWERT else "✗",
                    "Zielwert 40 %": "✓" if r["xi"] <= VERLUSTZAHL_ZIELWERT else "✗",
                })
            vergleich = pd.DataFrame(zeilen)

            with ergebnisse("g3"):
                st.dataframe(vergleich.round(2), hide_index=True, width="stretch")
            spalten_titel("✅ Entscheid")
            konzept_gewaehlt = st.selectbox(
                "Gewähltes Warmhaltekonzept (geht in die Feinauslegung ③)", list(WARMHALTEKONZEPTE.keys()),
                index=int(vergleich["ξ [%]"].idxmin()),
                help="Vorgewählt ist das Konzept mit der kleinsten Verlustzahl",
            )

            k = WARMHALTEKONZEPTE[konzept_gewaehlt]
            r = auswertung_konzepte[konzept_gewaehlt]
            p = PUMPE[pumpenansatz]
            laenge_text = (f"N_WE × (l_WWV + l_WWR) = {wohnungen} × ({vorlauf_we:g} + {ruecklauf_we:g})"
                           if k["mit_ruecklauf"] else f"N_WE × l_WWV = {wohnungen} × {vorlauf_we:g}")
            if k["pumpe"]:
                laenge_pumpe = wohnungen * (vorlauf_we + ruecklauf_we)
                hilf_text = (f"P = {p['grund_w']} W + {p['pro_m_w']} W/m × {laenge_pumpe:g} m (Vor- und Rücklauf) "
                             f"= {r['pumpe_w']:.1f} W → E'W,aux = {r['pumpe_w']:.1f} W × 24 h / 1000 "
                             f"= **{r['e_hilf']:.2f} kWh/d**")
            else:
                hilf_text = (f"Warmhalteband: E'W,aux = 2/3 × Q'W,hl,ls = 2/3 × {r['q_warmhaltung']:.2f} "
                             f"= **{r['e_hilf']:.2f} kWh/d**")
            rechenweg([
                f"Gezeigt für das gewählte Konzept **{konzept_gewaehlt}**:",
                f"**Leitungslänge:** L = {laenge_text} = **{r['laenge_m']:g} m**",
                f"**Wärmeverlust Warmhaltung:** Q'W,hl,ls = L × q_hl = {r['laenge_m']:g} m × {k['verlust']} kWh/(m·d) "
                f"= **{r['q_warmhaltung']:.2f} kWh/d**",
                f"**Hilfsenergie:** {hilf_text}",
                f"**Verlustzahl:** ξ = (Q'W,sto,ls + f_hl · Q'W,hl,ls + {GEWICHTUNG_HILFSENERGIE} · E'W,aux) / Q'W "
                f"= ({q_sto_grob:.2f} + {k['f_hl']} · {r['q_warmhaltung']:.2f} + {GEWICHTUNG_HILFSENERGIE} · "
                f"{r['e_hilf']:.2f}) / {q_grob:.1f} = **{r['xi'] * 100:.1f} %**",
            ])
        with bild:
            bild_zeigen(schema_warmhaltekonzepte({k: r["xi"] for k, r in auswertung_konzepte.items()}, konzept_gewaehlt))


    # --- 2.4 Ausstosszeit ---
    with abschnitt("2.4", "Ausstosszeit",
                   "Ungünstigste Entnahmestelle: alle nicht warm gehaltenen Leitungsabschnitte bis zur Armatur."):
        inhalt, bild = mit_bild()
        with inhalt:
            ein, erg = eingaben_ergebnisse("g4")
            with ein:
                abschnitte = st.data_editor(
                    pd.DataFrame({
                        "Abschnitt": ["Verteiler", "Ausstossleitung"],
                        "Innendurchmesser [mm]": [16.0, 11.6],
                        "Länge [m]": [4.0, 12.0],
                    }),
                    num_rows="dynamic", hide_index=True, width="stretch",
                )
                a1, a2 = st.columns(2)
                with a1:
                    armatur = st.selectbox("Entnahmearmatur (Abb. 11)", list(DURCHFLUSS_ARMATUR.keys()), index=2)
                with a2:
                    warm_gehalten = st.checkbox("Verteilleitungen warm gehalten", value=True)

            abschnitte = abschnitte.dropna()
            liste = list(zip(abschnitte["Innendurchmesser [mm]"], abschnitte["Länge [m]"]))
            inhalt = leitungsinhalt_l(liste)
            durchfluss = DURCHFLUSS_ARMATUR[armatur]
            t_em = ausstosszeit_s(inhalt, durchfluss)
            t_max = AUSSTOSSZEIT_MIT_WARMHALTUNG if warm_gehalten else AUSSTOSSZEIT_OHNE_WARMHALTUNG

            with erg:
                r1, r2 = st.columns(2)
                r1.metric("Leitungsinhalt", f"{inhalt:.2f} l")
                r2.metric("Ausstosszeit t_em", f"{t_em:.1f} s", help=f"Zulässig: max. {t_max} s")
                if t_em <= t_max:
                    st.success(f"{t_em:.1f} s ≤ {t_max} s → Anforderung erfüllt")
                else:
                    st.error(f"{t_em:.1f} s > {t_max} s → Leitung kürzen, Durchmesser verkleinern "
                             "oder Warmhaltung näher an die Entnahmestelle")

            rechenweg([
                "**Leitungsinhalt:** V = Σ π/4 · d² · L",
                *[f"- {name}: π/4 · ({d:g} mm / 1000)² · {l:g} m × 1000 = {leitungsinhalt_l([(d, l)]):.2f} l"
                  for name, d, l in zip(abschnitte["Abschnitt"], abschnitte["Innendurchmesser [mm]"],
                                        abschnitte["Länge [m]"])],
                f"- Summe: **{inhalt:.2f} l**",
                f"**Ausstosszeit:** t_em = 2 · V / q = 2 × {inhalt:.2f} l / {durchfluss} l/s = **{t_em:.1f} s**  (Handout 4.1.1)",
            ])
        with bild:
            bild_zeigen(schema_ausstoss(list(zip(abschnitte["Abschnitt"], abschnitte["Innendurchmesser [mm]"], abschnitte["Länge [m]"])),
                            warm_gehalten, armatur, inhalt, t_em, t_max))

    # --- Übergabe an ③ ---
    with resultat:
        resultat_kopf()
        spalten = st.columns(len(auswertung_konzepte) + 1)
        for spalte, (name, werte) in zip(spalten, auswertung_konzepte.items()):
            xi = werte["xi"]
            if xi <= VERLUSTZAHL_ZIELWERT:
                status, farbe = "✓ Zielwert erfüllt", "normal"
            elif xi <= VERLUSTZAHL_GRENZWERT:
                status, farbe = "✓ Grenzwert erfüllt", "normal"
            else:
                status, farbe = "✗ über Grenzwert", "inverse"
            titel = f"ξ {name}" + ("  ← gewählt" if name == konzept_gewaehlt else "")
            spalte.metric(titel, f"{xi * 100:.1f} %", status, delta_color=farbe, delta_arrow="off")
        ok = t_em <= t_max
        spalten[-1].metric("Ausstosszeit t_em", f"{t_em:.1f} s",
                           f"{'✓' if ok else '✗'} max. {t_max} s", delta_color="normal" if ok else "inverse",
                           delta_arrow="off")

    uebergabe("③ Feinauslegung", {
        "Warmhaltekonzept": konzept_gewaehlt,
        "n_cp": f"{stutzen_grob}",
        "Speicherdämmung": f"{daemmung} (Faktor {daemmfaktor})",
    })


# =====================================================================
# ③ Speicher (Feinauslegung, Bauprojekt)
# =====================================================================
with tab_fein:
    resultat = ziel(
        "f", "Speichervolumen und Leistung des Wärmeerzeugers bestimmen.",
        "Mit dem genauen Bedarf aus ① und dem in ② gewählten Konzept wird die <b>tägliche Wärmebilanz</b> "
        "aufgestellt: Nutzwärme plus Speicher-, Warmhalte- und Ausstossverluste. Daraus folgen das "
        "<b>erforderliche Speichervolumen</b> (Stundenspitze plus eine Ladung, mit Faktor f_sto) und die "
        "<b>Wärmeerzeugerleistung</b>, die den Tagesbedarf in den Ladezeiten liefern muss. "
        "Das Summenlinienverfahren kontrolliert den Speicher über den ganzen Tag.",
    )

    # --- 3.1 Speicher ---
    with abschnitt("3.1", "Gewählter Speicher und Speicherverlust",
                   "Speichertyp und Volumen wählen. Der Verlust wird mit n_cp und Dämmung aus ② gerechnet."):
        inhalt, bild = mit_bild()
        with inhalt:
            daemmfaktor = DAEMMUNG_SPEICHER[daemmung]
            uebernommen("f1", "②", {"n_cp": f"{stutzen_grob}", "Speicherdämmung": f"{daemmung} (Faktor {daemmfaktor})"})
            ein, erg = eingaben_ergebnisse("f1")
            with ein:
                e1, e2 = st.columns(2)
                with e1:
                    v_gewaehlt = st.number_input("Gewählter Speicher V [l]", min_value=50, max_value=10000,
                                                 value=500, step=50)
                with e2:
                    speicherart = st.selectbox("Ladeart des Speichers (Abb. 21)", list(F_STO.keys()))
                    f_sto = F_STO[speicherart]
            q_speicher = speicherverlust_kwh(v_gewaehlt, stutzen_grob, daemmfaktor)
            with erg:
                r1, r2 = st.columns(2)
                r1.metric("Speicherverlust Q_W,sto,ls", f"{q_speicher:.2f} kWh/d")
                r2.metric("Faktor f_sto", f"{f_sto:.2f}")
            rechenweg([
                f"**Speicherverlust:** Q_W,sto,ls = ({SPEICHER_VERLUST_FAKTOR} · √V + {STUTZEN_ZUSCHLAG} · (n_cp − 2)) "
                f"· f_Dämmung = ({SPEICHER_VERLUST_FAKTOR} · √{v_gewaehlt} + {STUTZEN_ZUSCHLAG} · ({stutzen_grob} − 2)) "
                f"· {daemmfaktor} = **{q_speicher:.2f} kWh/d**",
                f"**f_sto** = {f_sto} für «{speicherart}» (Abb. 21), wird in 3.5 beim Volumen gebraucht.",
            ])
        with bild:
            bild_zeigen(schema_speicher_grob(v_gewaehlt, stutzen_grob, daemmung, q_speicher))

    # --- 3.2 Leitungs- und Ausstossverluste ---
    with abschnitt("3.2", "Warmhalte- und Ausstossverluste",
                   "Warmhalteverlust des gewählten Konzepts aus 2.3, Ausstossverluste pro Wohnung."):
        konzept_werte = auswertung_konzepte[konzept_gewaehlt]
        inhalt, bild = mit_bild()
        with inhalt:
            uebernommen("f2", "① / 2.3", {
                "Warmhaltekonzept": konzept_gewaehlt,
                "Leitungslänge L": f"{konzept_werte['laenge_m']:g} m",
                "Q_W,hl,ls": f"{konzept_werte['q_warmhaltung']:.2f} kWh/d",
                "Wohnungen N_WE": f"{wohnungen}",
                "Personen n_P": f"{personen:.1f}",
            })
            ein, erg = eingaben_ergebnisse("f2")
            with ein:
                warmhaltung = st.checkbox("Leitungen warm gehalten (Ausstosszeit 10 s)", value=True)
            personen_pro_we = personen / wohnungen
            q_zirk = konzept_werte["q_warmhaltung"] if warmhaltung else 0
            q_ausstoss = ausstossverlust_kwh(wohnungen, personen_pro_we, warmhaltung)
            with erg:
                r1, r2 = st.columns(2)
                r1.metric("Warmhalteverlust Q_W,hl,ls", f"{q_zirk:.2f} kWh/d")
                r2.metric("Ausstossverlust Q_W,em,ls", f"{q_ausstoss:.2f} kWh/d")
            werte = AUSSTOSS_10S if warmhaltung else AUSSTOSS_15S
            k = WARMHALTEKONZEPTE[konzept_gewaehlt]
            if warmhaltung:
                text_warmhaltung = (f"**Warmhaltung** (aus 2.3, Konzept {konzept_gewaehlt[:1]}): Q_W,hl,ls = L × q_hl "
                                    f"= {konzept_werte['laenge_m']:g} m × {k['verlust']} kWh/(m·d) "
                                    f"= **{q_zirk:.2f} kWh/d**")
            else:
                text_warmhaltung = "**Warmhaltung:** keine → Q_W,hl,ls = 0"
            rechenweg([
                text_warmhaltung,
                f"**Ausstoss** (Handout 5.1.4, {'10 s' if warmhaltung else '15 s'}), pro Wohnung mit "
                f"n_P,WE = {personen:.1f} / {wohnungen} = {personen_pro_we:.2f} P:",
                f"- Dusche: {personen_pro_we:.2f} Entnahmen × {werte['dusche']} kWh",
                f"- Spültisch: (6 + 2 × {personen_pro_we:.2f}) Entnahmen × {werte['spueltisch']} kWh",
                f"- Waschtisch: (3 + 2 × {personen_pro_we:.2f}) Entnahmen × {werte['waschtisch']} kWh",
                f"- × {wohnungen} Wohnungen = **{q_ausstoss:.2f} kWh/d**",
            ])
        with bild:
            bild_zeigen(schema_verluste_gebaeude(wohnungen, konzept_gewaehlt, konzept_werte["laenge_m"],
                                                 q_zirk, q_ausstoss, warmhaltung))
            
    # --- 3.3 Wärmebedarf gesamt ---
    with abschnitt("3.3", "Täglicher Wärmebedarf der WW-Versorgung",
                   "Was der Wärmeerzeuger pro Tag liefern muss: Nutzwärme plus alle Verluste."):
        inhalt, bild = mit_bild()
        with inhalt:
            q_gesamt = waermebedarf_gesamt_kwh(energie, q_speicher, q_zirk, q_ausstoss)
            uebernommen("f3", "1.2 / 3.1 / 3.2", {
                "Q_W": f"{energie:.2f}", "Q_W,sto,ls": f"{q_speicher:.2f}",
                "Q_W,hl,ls": f"{q_zirk:.2f}", "Q_W,em,ls": f"{q_ausstoss:.2f} kWh/d",
            })
            with ergebnisse("f3"):
                r1, r2 = st.columns(2)
                r1.metric("Wärmebedarf gesamt Q_W,gen,out", f"{q_gesamt:.2f} kWh/d")
                r2.metric("davon Verluste", f"{q_gesamt - energie:.2f} kWh/d",
                          f"{(q_gesamt - energie) / q_gesamt * 100:.0f} %", delta_color="off", delta_arrow="off")
            rechenweg([
                f"**Q_W,gen,out** = Q_W + Q_W,sto,ls + Q_W,hl,ls + Q_W,em,ls = {energie:.2f} + {q_speicher:.2f} + "
                f"{q_zirk:.2f} + {q_ausstoss:.2f} = **{q_gesamt:.2f} kWh/d**",
            ])
        with bild:
            bild_zeigen(schema_waermebilanz(energie, q_speicher, q_zirk, q_ausstoss))

    # --- 3.4 Stundenspitze ---
    with abschnitt("3.4", "Stundenspitze Q_W,pk", "Grösste Wärmemenge, die in einer Stunde gezapft wird."):
        inhalt, bild = mit_bild()
        with inhalt:
            uebernommen("f4", "①", {"Q_W": f"{energie:.2f} kWh/d", "Personen n_P": f"{personen:.1f}"})
            ein, erg = eingaben_ergebnisse("f4")
            with ein:
                e1, e2 = st.columns(2)
                with e1:
                    methode = st.selectbox("Methode", ["Formel SIA 385/2", "Zapfmenge in der Spitzenstunde",
                                                       "Direkte Eingabe"],
                                           index=0 if personen >= 10 else 1,
                                           help="Die Formel gilt nur für Wohnen ab 10 Personen")
                with e2:
                    if methode == "Zapfmenge in der Spitzenstunde":
                        spitze_l = st.number_input("Zapfmenge in der stärksten Stunde [l]", min_value=0,
                                                   max_value=10000, value=STANDARD_SPITZE_L, step=10,
                                                   help="Startwert: Badewanne 110 l + 2 Duschen à 30 l")
                    elif methode == "Direkte Eingabe":
                        q_direkt = st.number_input("Stundenspitze Q_W,pk [kWh]", min_value=0.0, max_value=1000.0,
                                                   value=10.0, step=0.5)
                if methode == "Formel SIA 385/2" and personen < 10:
                    st.warning("Die Formel gilt erst ab 10 Personen. Für kleine Gebäude die Zapfmenge verwenden.")

            if methode == "Formel SIA 385/2":
                q_spitze = stundenspitze_formel_kwh(energie, personen)
                zeilen = [f"**Formel:** Q_W,pk = Q_W · (0.09 + 0.66/√n_P + 1.98/n_P) = {energie:.2f} · "
                          f"(0.09 + 0.66/√{personen:.1f} + 1.98/{personen:.1f}) = **{q_spitze:.2f} kWh**"]
            elif methode == "Zapfmenge in der Spitzenstunde":
                q_spitze = stundenspitze_zapfung_kwh(spitze_l)
                zeilen = [f"**Zapfmenge:** Q_W,pk = V × {KWH_PRO_LITER} kWh/l = {spitze_l} × {KWH_PRO_LITER} "
                          f"= **{q_spitze:.2f} kWh**"]
            else:
                q_spitze = q_direkt
                zeilen = ["Direkt eingegeben."]
            with erg:
                st.metric("Stundenspitze Q_W,pk", f"{q_spitze:.2f} kWh")
            rechenweg(zeilen)
        with bild:
            bild_zeigen(schema_stundenspitze(stunden_liter, q_spitze, methode))

    # --- 3.5 Ladestrategie und Speichervolumen ---
    with abschnitt("3.5", "Ladestrategie und erforderliches Speichervolumen",
                   "Der Speicher muss die Stundenspitze plus eine Ladung bereithalten. "
                   "Bei Stufenladung kommt eine Reserve für die Ladezeit dazu."):
        t_sto_out = speicher_austrittstemperatur(konzept_gewaehlt)
        inhalt, bild = mit_bild()
        with inhalt:
            uebernommen("f5", "① / 3.1 / 3.3 / 3.4", {
                "Q_W,pk": f"{q_spitze:.2f} kWh", "Q_W,gen,out": f"{q_gesamt:.2f} kWh/d",
                "θ_sto,out (aus Konzept ②)": f"{t_sto_out} °C", "θ_c": f"{t_kalt} °C",
                "f_sto": f"{f_sto}", "gewählt": f"{v_gewaehlt} l",
            })
            ein, erg = eingaben_ergebnisse("f5")
            with ein:
                e1, e2, e3 = st.columns(3)
                with e1:
                    ladezyklen = st.number_input("Ladezyklen pro Tag n_z", min_value=1, max_value=24, value=2)
                with e2:
                    ladezeit = st.number_input("Ladezeit pro Ladung t_z [h]", min_value=0.5, max_value=12.0,
                                               value=2.0, step=0.5)
                with e3:
                    ladeart = st.radio("Ladeprinzip (Skript B4, Kap. 4.6)", ["Schichtladung", "Stufenladung"],
                                       help="Stufenladung: Wärme erst am Ladeende nutzbar → Reserve für die Ladezeit")

            q_bereit_ohne = bereitschaftsvolumen_kwh(q_spitze, q_gesamt, ladezyklen)
            q_reserve = reserve_ladezeit_kwh(q_gesamt, ladezeit) if ladeart == "Stufenladung" else 0
            q_bereit = q_bereit_ohne + q_reserve
            v_erf = speichervolumen_erforderlich_l(q_bereit, t_sto_out, t_kalt, f_sto)

            with erg:
                r1, r2 = st.columns(2)
                r1.metric("Bereitschaftsvolumen Q_W,sto,cont", f"{q_bereit:.2f} kWh",
                          f"davon Reserve {q_reserve:.2f} kWh" if q_reserve else None,
                          delta_color="off", delta_arrow="off")
                r2.metric("Erforderliches Volumen V_W,sto", f"{v_erf:.0f} l")
                if speicher_genuegt(v_gewaehlt, v_erf):
                    st.success(f"Erforderlich {v_erf:.0f} l ≤ gewählt {v_gewaehlt} l → Nachweis erfüllt")
                else:
                    st.error(f"Erforderlich {v_erf:.0f} l > gewählt {v_gewaehlt} l → grösseren Speicher in 3.1 wählen")

            zeilen = [
                f"**Bereitschaftsvolumen:** Q_W,sto,cont = Q_W,pk + Q_W,gen,out / n_z = {q_spitze:.2f} + "
                f"{q_gesamt:.2f} / {ladezyklen} = {q_bereit_ohne:.2f} kWh",
            ]
            if q_reserve:
                zeilen.append(f"**Reserve Stufenladung:** Q_W,gen,out / 24 h × t_z = {q_gesamt:.2f} / 24 × {ladezeit} "
                              f"= {q_reserve:.2f} kWh → total **{q_bereit:.2f} kWh**")
            zeilen.append(f"**Volumen:** V_W,sto = Q_W,sto,cont / (c_W · (θ − θ_c)) · f_sto = {q_bereit:.2f} kWh / "
                          f"({C_WASSER / 1000:.6f} kWh/(l·K) · ({t_sto_out} − {t_kalt}) K) · {f_sto} = **{v_erf:.0f} l**")
            rechenweg(zeilen)
        with bild:
            bild_zeigen(schema_speichervolumen(q_spitze, q_gesamt / ladezyklen, q_reserve, f_sto, v_erf, v_gewaehlt))

    # --- 3.6 Wärmeerzeugerleistung ---
    with abschnitt("3.6", "Wärmeerzeugerleistung (Ladeleistung)",
                   "Leistung, die der Erzeuger braucht, um den Tagesbedarf in den gewählten Ladezeiten zu liefern."):
        inhalt, bild = mit_bild()
        with inhalt:
            uebernommen("f7", "3.1 / 3.3 / 3.5", {
                "Q_W,gen,out": f"{q_gesamt:.2f} kWh/d", "Ladezyklen n_z": f"{ladezyklen}",
                "Ladezeit t_z": f"{ladezeit} h", "Speicher": f"{v_gewaehlt} l",
            })
            phi_gen = ladeleistung_kw(q_gesamt, ladezyklen, ladezeit)
            with ergebnisse("f7"):
                st.metric("Wärmeerzeugerleistung Φ_W,gen", f"{phi_gen:.1f} kW")
            rechenweg([
                f"**Ladeleistung:** Φ_W,gen = Q_W,gen,out / n_z / t_z = {q_gesamt:.2f} / {ladezyklen} / {ladezeit} "
                f"= **{phi_gen:.1f} kW**",
            ])
        with bild:
            bild_zeigen(schema_ladeleistung("Wärme-\nerzeuger", phi_gen, ladezyklen, ladezeit, q_gesamt, v_gewaehlt))

    # --- 3.7 Kontrolle mit dem Summenlinienverfahren ---
    with abschnitt("3.7", "Kontrolle mit dem Summenlinienverfahren",
                   "Zapfung (Tagesprofil aus ①) und Ladung Stunde für Stunde aufsummiert. "
                   "Der grösste Abstand der beiden Linien ist der nötige Speicherinhalt."):
        uebernommen("f6", "① / 3.3 / 3.5 / 3.6", {
            "Tagesprofil": profil_name, "Q_W,gen,out": f"{q_gesamt:.2f} kWh/d",
            "Ladungen": f"{ladezyklen} × {ladezeit} h",
        })
        ein, erg = eingaben_ergebnisse("f6")
        with ein:
            ladestart = st.number_input("Start erste Ladung [Uhr]", min_value=0, max_value=23, value=4,
                                        help="Die weiteren Ladungen folgen gleichmässig verteilt über den Tag")

        zapfung = zapfung_pro_stunde_kwh(energie, q_gesamt, profil)
        ladung = ladung_pro_stunde_kwh(q_gesamt, ladeanteile(ladezyklen, ladezeit, ladestart))
        zapf_summe = summenlinie(zapfung)
        lade_summe = summenlinie(ladung)
        q_summenlinie = speicherbedarf_kwh(zapf_summe, lade_summe)
        v_summenlinie = speichervolumen_erforderlich_l(q_summenlinie, t_sto_out, t_kalt, f_sto)

        with erg:
            r1, r2, r3 = st.columns(3)
            r1.metric("Speicherinhalt nötig", f"{q_summenlinie:.1f} kWh")
            r2.metric("Volumen nach Summenlinie", f"{v_summenlinie:.0f} l")
            r3.metric("Ladeleistung", f"{max(ladung):.1f} kW")
            if speicher_genuegt(v_gewaehlt, v_summenlinie):
                st.success(f"Gewählter Speicher {v_gewaehlt} l reicht über den ganzen Tag")
            else:
                st.warning(f"Gewählter Speicher {v_gewaehlt} l reicht nicht: Ladezeiten verschieben oder grösser wählen")

        bild, _ = st.columns([5, 2], gap="large")
        with bild:
            st.pyplot(summenlinien_diagramm(zapf_summe, lade_summe, speicherinhalt_kwh(zapf_summe, lade_summe)))
        rechenweg([
            "**Zapfung pro Stunde:** Q_W · Anteil_h / 100 + Verluste / 24",
            "**Ladung pro Stunde:** Q_W,gen,out gleichmässig auf die Ladestunden verteilt",
            "**Summenlinien:** Stundenwerte fortlaufend aufaddiert",
            f"**Speicherinhalt:** max(Ladung − Zapfung) − min(Ladung − Zapfung) = **{q_summenlinie:.1f} kWh**",
            f"**Volumen:** {q_summenlinie:.1f} kWh / ({C_WASSER / 1000:.6f} · ({t_sto_out} − {t_kalt})) · {f_sto} "
            f"= **{v_summenlinie:.0f} l**",
        ])

    with resultat:
        resultat_kopf()
        ok = speicher_genuegt(v_gewaehlt, v_erf)
        r1, r2, r3, r4 = st.columns(4)
        r1.metric("Erforderliches Speichervolumen", f"{v_erf:.0f} l",
                  f"{'✓' if ok else '✗'} gewählt {v_gewaehlt} l", delta_color="normal" if ok else "inverse",
                  delta_arrow="off")
        r2.metric("Wärmeerzeugerleistung Φ_W,gen", f"{phi_gen:.1f} kW",
                  f"{ladezyklen} × {ladezeit} h Ladung", delta_color="off", delta_arrow="off")
        r3.metric("Wärmebedarf gesamt Q_W,gen,out", f"{q_gesamt:.2f} kWh/d")
        ok_sl = speicher_genuegt(v_gewaehlt, v_summenlinie)
        r4.metric("Kontrolle Summenlinie", f"{v_summenlinie:.0f} l",
                  f"{'✓ reicht' if ok_sl else '✗ reicht nicht'}", delta_color="normal" if ok_sl else "inverse",
                  delta_arrow="off")


# =====================================================================
# ④ Wärmeerzeugung und Ladeprinzip
# =====================================================================
with tab_erzeuger:
    resultat = ziel(
        "e", "Vertiefung: Wie wirken sich Ladeprinzip und Wärmeerzeuger aus?",
        "Die Auslegung ist mit ③ abgeschlossen. Hier wird der <b>Ladevorgang im Speicher simuliert</b> "
        "(Schicht- oder Stufenladung) und gezeigt, was das für Ladedauer, Effizienz (COP bzw. Nutzungsgrad) "
        "und den <b>Endenergiebedarf</b> pro Tag und Jahr bedeutet.",
    )

    # --- 4.1 Ladeverlauf ---
    with abschnitt("4.1", "Ladeverlauf im Speicher (Simulation)",
                   "Simulation beider Ladeprinzipien mit der Wärmeerzeugerleistung aus 3.6."):
        uebernommen("e2", "① / ③", {
            "Ladeprinzip aus ③": ladeart, "θ_W / θ_c": f"{t_warm} / {t_kalt} °C", "Φ_W,gen": f"{phi_gen:.1f} kW",
        })
        spalten_titel("✏️ Eingaben")
        c1, c2, c3, c4, c5 = st.columns(5)
        with c1:
            erzeuger = st.radio("Wärmeerzeuger", ["Wärmepumpe", "Holzfeuerung"])
        with c2:
            if erzeuger == "Wärmepumpe":
                t_quelle = st.number_input("Quellentemperatur [°C]", min_value=-20.0, max_value=20.0, value=0.0,
                                           step=1.0, help="Erdsonde ca. 0 °C, Aussenluft im Jahresmittel ca. 5 °C")
        with c3:
            anteil_warm = st.slider("Warmer Anteil beim Ladestart [%]", 0, 80, 20, step=5,
                                    help="Restinhalt über dem Fühler EIN (Spitzendeckung)") / 100
        with c4:
            zapfung = st.number_input("Zapfung während der Ladung [l/h]", min_value=0, max_value=500, value=0,
                                      step=10, help="Skript S. 47: Gleichzeitiger Bezug stört vor allem die Stufenladung")
        with c5:
            anzeige = st.radio("Ladeprinzip anzeigen", ["Schichtladung", "Stufenladung"],
                               index=["Schichtladung", "Stufenladung"].index(ladeart))

        t_q = t_quelle if erzeuger == "Wärmepumpe" else 0
        verlaeufe = {}
        for art in ["Schichtladung", "Stufenladung"]:
            verlaeufe[art] = ladung_simulieren(art, v_gewaehlt, phi_gen, t_warm, t_kalt, t_q,
                                               anteil_warm=anteil_warm, zapfung_l_h=zapfung)
        auswertung = {art: ladung_auswerten(v, t_warm) for art, v in verlaeufe.items()}
        verlauf = verlaeufe[anzeige]
        a = auswertung[anzeige]

        vergleich = pd.DataFrame({
            "Ladeprinzip": list(verlaeufe),
            "Ladedauer [min]": [auswertung[x]["dauer_min"] for x in verlaeufe],
            "Wärme [kWh]": [auswertung[x]["waerme_kwh"] for x in verlaeufe],
            "Strom WP [kWh]": [auswertung[x]["strom_kwh"] for x in verlaeufe],
            "COP Mittel [-]": [auswertung[x]["cop_mittel"] for x in verlaeufe],
            "Min. Temperatur oben T1 [°C]": [auswertung[x]["t_oben_min"] for x in verlaeufe],
        })
        with ergebnisse("e2"):
            r1, r2 = st.columns([1, 3])
            r1.metric(f"Ladedauer ({anzeige})", f"{a['dauer_min']} min", f"{a['dauer_min'] / 60:.1f} h",
                      delta_color="off", delta_arrow="off")
            with r2:
                st.dataframe(vergleich.round(2), hide_index=True, width="stretch")
            if erzeuger == "Wärmepumpe":
                gewinn = auswertung["Stufenladung"]["cop_mittel"] / auswertung["Schichtladung"]["cop_mittel"] - 1
                st.caption(f"Stufenladung ist in dieser Simulation {gewinn * 100:.0f} % effizienter "
                           "(Skript: 15–20 %, gemessen).")
            if not a["fertig"]:
                st.warning("Ladung nach 10 h nicht abgeschlossen: Zapfung zu gross oder Leistung zu klein.")

        minute = st.slider("Zeitpunkt [min]", 0, verlauf[-1]["minute"], verlauf[-1]["minute"] // 3)
        bild1, bild2, bild3 = st.columns([0.9, 3.2, 3.0])
        with bild1:
            st.pyplot(speicher_einzeln(verlauf[minute]["temp"], anzeige, t_kalt, t_warm, f"{minute} min"))
        with bild2:
            st.pyplot(ladeverlauf_diagramm(verlauf, anzeige, markierung=minute))
        with bild3:
            st.pyplot(speicher_schema(verlauf, anzeige, t_kalt, t_warm))
        rechenweg([
            "Der Speicher wird in Schichten aufgeteilt und Minute für Minute gerechnet (wwrechner/ladung.py).",
            "**Schichtladung:** Wasser kommt oben mit Solltemperatur in den Speicher.",
            "**Stufenladung:** Wasser kommt auf Höhe des Ladestutzens mit +ΔT in den Speicher.",
            "**COP** = Gütegrad · T_VL / (T_VL − T_Quelle), T in Kelvin (Gütegrad in tabellen.py).",
        ])

    # --- 4.2 Endenergie ---
    with abschnitt("4.2", "Nutzungsgrad und Endenergie",
                   "Wie viel Strom bzw. Brennstoff der Erzeuger für den täglichen Wärmebedarf braucht."):
        inhalt, bild = mit_bild()
        with inhalt:
            if erzeuger == "Holzfeuerung":
                ein, erg = eingaben_ergebnisse("e3")
                with ein:
                    e1, e2 = st.columns(2)
                    with e1:
                        brennstoff = st.selectbox("Brennstoff (Abb. 22)", list(ETA_HOLZ_WW.keys()))
                    with e2:
                        kondensation = st.checkbox("Mit Abgaskondensation")
                        modulierend = st.checkbox("Modulierender Brenner")
                eta = wirkungsgrad_holz(brennstoff, kondensation, modulierend)
                name_eta = "Nutzungsgrad η_per,W"
                herkunft = "Abb. 22"
            else:
                uebernommen("e3", "4.1", {f"mittlerer COP ({ladeart})": f"{auswertung[ladeart]['cop_mittel']:.2f}"},
                            hinweis="Es zählt das in ③ gewählte Ladeprinzip.")
                erg = ergebnisse("e3")
                eta = auswertung[ladeart]["cop_mittel"]
                name_eta = f"COP ({ladeart})"
                herkunft = "Simulation 4.1"

            with erg:
                r1, r2, r3 = st.columns(3)
                if eta is None:
                    r1.metric(name_eta, "–")
                    st.warning(f"{brennstoff} ist in Abb. 22 nicht mit modulierendem Brenner aufgeführt.")
                else:
                    e_tag = endenergie_kwh(q_gesamt, eta)
                    e_jahr = endenergie_jahr_kwh(e_tag)
                    r1.metric(name_eta, f"{eta:.2f}")
                    r2.metric("Endenergie pro Tag", f"{e_tag:.1f} kWh/d")
                    r3.metric("Endenergie pro Jahr", f"{e_jahr:,.0f} kWh/a".replace(",", "'"))
            if eta is not None:
                rechenweg([
                    f"**{name_eta}** = {eta:.2f} ({herkunft})",
                    f"**Endenergie pro Tag:** E = Q_W,gen,out / η = {q_gesamt:.2f} / {eta:.2f} = **{e_tag:.1f} kWh/d**",
                    f"**Endenergie pro Jahr:** E × {TAGE_PRO_JAHR} d × {JAHRESFAKTOR} = {e_tag:.1f} × {TAGE_PRO_JAHR} × "
                    f"{JAHRESFAKTOR} = **{e_jahr:,.0f} kWh/a**".replace(",", "'"),
                ])
        with bild:
            bild_zeigen(schema_endenergie(erzeuger, eta, q_gesamt))

    with resultat:
        resultat_kopf()
        r1, r2, r3 = st.columns(3)
        r1.metric(f"Ladedauer ({ladeart})", f"{auswertung[ladeart]['dauer_min']} min")
        if eta is None:
            r2.metric(name_eta, "–")
        else:
            r2.metric(name_eta, f"{eta:.2f}")
            r3.metric("Endenergie pro Jahr", f"{e_jahr:,.0f} kWh/a".replace(",", "'"))
