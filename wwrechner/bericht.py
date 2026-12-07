"""Export der Ergebnisse als Tabelle (CSV) für den Download."""

import pandas as pd


def stundentabelle(profil, stunden_liter):
    """Erstellt eine Tabelle mit 24 Stunden: Anteil in % und Warmwasser in l/h."""
    stunden = [f"{h:02d}–{h + 1:02d}" for h in range(24)]
    return pd.DataFrame({
        "Stunde": stunden,
        "Anteil [%]": [round(w, 2) for w in profil],
        "Warmwasser [l/h]": [round(w, 1) for w in stunden_liter],
    })


if __name__ == "__main__":
    print(stundentabelle([100 / 24] * 24, [10] * 24))



def als_csv(tabelle):
    """Wandelt eine Tabelle in CSV-Bytes um (Semikolon, für Excel geeignet)."""
    return tabelle.to_csv(index=False, sep=";").encode("utf-8-sig")