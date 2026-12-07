from wwrechner.bericht import als_csv, stundentabelle


def test_stundentabelle_hat_24_zeilen():
    tabelle = stundentabelle([100 / 24] * 24, [10] * 24)
    assert len(tabelle) == 24


def test_stundentabelle_spalten_und_stunden():
    tabelle = stundentabelle([100 / 24] * 24, [10] * 24)
    assert list(tabelle.columns) == ["Stunde", "Anteil [%]", "Warmwasser [l/h]"]
    assert tabelle["Stunde"].iloc[0] == "00–01"
    assert tabelle["Stunde"].iloc[23] == "23–24"


def test_als_csv_mit_semikolon():
    tabelle = stundentabelle([100 / 24] * 24, [10] * 24)
    text = als_csv(tabelle).decode("utf-8-sig")
    assert text.startswith("Stunde;Anteil [%];Warmwasser [l/h]")