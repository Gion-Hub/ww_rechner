"""Tests für das Summenlinienverfahren."""

from wwrechner.summenlinie import (
    ladeanteile,
    ladung_pro_stunde_kwh,
    speicherbedarf_kwh,
    speicherinhalt_kwh,
    summenlinie,
    zapfung_pro_stunde_kwh,
)


def test_summenlinie_zaehlt_auf():
    assert summenlinie([1, 2, 3]) == [0, 1, 3, 6]


def test_zapfung_ergibt_gesamtwaerme():
    # 20 kWh Nutzwärme gleichmässig, 4.8 kWh Verluste → total 24.8 kWh
    zapfung = zapfung_pro_stunde_kwh(20, 24.8, [100 / 24] * 24)
    assert round(sum(zapfung), 6) == 24.8


def test_ladeanteile_durchgehend():
    assert ladeanteile(1, 24, 0) == [1.0] * 24


def test_ladeanteile_zwei_ladungen():
    # 2 Ladungen à 2 h ab 4 Uhr: 04–06 und 16–18 Uhr
    anteile = ladeanteile(2, 2, 4)
    assert [h for h in range(24) if anteile[h] > 0] == [4, 5, 16, 17]


def test_ladeanteile_ueber_mitternacht():
    # Nachtladung 22–02 Uhr
    anteile = ladeanteile(1, 4, 22)
    assert [h for h in range(24) if anteile[h] > 0] == [0, 1, 22, 23]


def test_ladeanteile_halbe_stunde():
    anteile = ladeanteile(1, 1.5, 6)
    assert anteile[6] == 1.0 and anteile[7] == 0.5


def test_ladung_gleich_tagesmenge():
    ladung = ladung_pro_stunde_kwh(30, ladeanteile(2, 2, 4))
    assert round(sum(ladung), 6) == 30


def test_kein_speicher_wenn_ladung_gleich_zapfung():
    werte = [1] * 24
    assert speicherbedarf_kwh(summenlinie(werte), summenlinie(werte)) == 0


def test_speicherbedarf_alles_um_12_uhr():
    # 24 kWh werden zwischen 12 und 13 Uhr gezapft, geladen wird gleichmässig 1 kWh/h:
    # bis 12 Uhr laufen 12 kWh auf Vorrat, nach 13 Uhr fehlen 11 kWh → 23 kWh Speicher
    zapfung = [0] * 24
    zapfung[12] = 24
    assert speicherbedarf_kwh(summenlinie(zapfung), summenlinie([1] * 24)) == 23


def test_speicherinhalt_nie_negativ_und_maximum_gleich_bedarf():
    zapfung = [0] * 24
    zapfung[12] = 24
    zapf, lade = summenlinie(zapfung), summenlinie([1] * 24)
    inhalt = speicherinhalt_kwh(zapf, lade)
    assert min(inhalt) == 0
    assert max(inhalt) == speicherbedarf_kwh(zapf, lade)