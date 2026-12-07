"""Tests für die Nutzungs-Datenbank. Jeder Test arbeitet mit einer eigenen, temporären Datenbank."""

import sqlite3

import pytest

from wwrechner.berechnung import bedarf_mit_streuung, profil_normieren
from wwrechner.datenbank import (
    datenbank_erstellen,
    gruppen_laden,
    nutzungen_laden,
    nutzungstage_laden,
    profil_laden,
    profilnamen_laden,
)


# --- Nutzungen ---

def test_datenbank_enthaelt_28_nutzungen(tmp_path):
    db = tmp_path / "test.db"
    datenbank_erstellen(db)
    anzahl = sum(len(nutzungen_laden(g, db)) for g in gruppen_laden(db))
    assert anzahl == 28


def test_gruppen_in_richtiger_reihenfolge(tmp_path):
    db = tmp_path / "test.db"
    datenbank_erstellen(db)
    assert gruppen_laden(db) == ["Wohnen", "Büro", "Gastronomie", "Beherbergung", "Heimwesen", "Weitere"]


def test_restaurant_kennwerte(tmp_path):
    db = tmp_path / "test.db"
    datenbank_erstellen(db)
    gastro = nutzungen_laden("Gastronomie", db)
    restaurant = gastro[gastro["standard"] == "mehrere Gänge"].iloc[0]
    assert restaurant["einheit"] == "Mahlzeit"
    assert restaurant["vw_l"] == 10


def test_datenbank_wird_automatisch_erstellt(tmp_path):
    db = tmp_path / "neu.db"
    assert not db.exists()
    gruppen_laden(db)
    assert db.exists()


def test_bedarf_mit_streuung_wenige_einheiten():
    # EFH einfach, 4 Personen: (40 + 2 · 5) · 4 = 200 l/d
    assert bedarf_mit_streuung(40, 5.0, 4) == 200


def test_bedarf_mit_streuung_viele_einheiten():
    # MFH, 20 Personen: (35 + 2 · 5 / √20) · 20 = 744.7 l/d
    assert round(bedarf_mit_streuung(35, 5.0, 20), 1) == 744.7


# --- Tagesprofile ---

def test_zwoelf_profile_vorhanden(tmp_path):
    db = tmp_path / "test.db"
    datenbank_erstellen(db)
    namen = profilnamen_laden(db)
    assert len(namen) == 12
    assert namen[:3] == ["Wohnen Mo-Fr", "Wohnen Sa-So", "Gleichmässig"]
    assert "SIA 2024 6.01 Restaurant" in namen


def test_jedes_profil_hat_24_werte_und_ergibt_normiert_100_prozent(tmp_path):
    db = tmp_path / "test.db"
    datenbank_erstellen(db)
    for name in profilnamen_laden(db):
        werte = profil_laden(name, db)
        assert len(werte) == 24
        assert round(sum(profil_normieren(werte)), 6) == 100


def test_restaurantprofil_aus_sia_2024(tmp_path):
    # SIA 2024 Raumnutzung 6.01: Spitzen 12–13 Uhr und 21–22 Uhr (Wert 1), nachts leer
    db = tmp_path / "test.db"
    datenbank_erstellen(db)
    werte = profil_laden("SIA 2024 6.01 Restaurant", db)
    assert werte[12] == 1 and werte[21] == 1
    assert werte[3] == 0


def test_hotel_nachts_auf_0_1_gesetzt(tmp_path):
    db = tmp_path / "test.db"
    datenbank_erstellen(db)
    werte = profil_laden("SIA 2024 2.01 Hotelzimmer", db)
    assert werte[0:6] == [0.1] * 6


def test_nutzungstage_buero(tmp_path):
    db = tmp_path / "test.db"
    datenbank_erstellen(db)
    assert nutzungstage_laden("SIA 2024 3.01 Büro", db) == (2, 261)


def test_wohnen_verweist_auf_wohnprofil(tmp_path):
    db = tmp_path / "test.db"
    datenbank_erstellen(db)
    wohnen = nutzungen_laden("Wohnen", db)
    assert set(wohnen["profil"]) == {"Wohnen Mo-Fr"}


def test_heime_verwenden_hotelprofil(tmp_path):
    db = tmp_path / "test.db"
    datenbank_erstellen(db)
    heime = nutzungen_laden("Heimwesen", db)
    altersheim = heime[heime["nutzung"] == "Altersheim"].iloc[0]
    assert altersheim["profil"] == "SIA 2024 2.01 Hotelzimmer"


def test_profil_normieren():
    assert profil_normieren([1, 1, 2] + [0] * 21)[:3] == [25, 25, 50]
    assert profil_normieren([0] * 24) == [100 / 24] * 24


def test_fremdschluessel_verhindert_unbekanntes_profil(tmp_path):
    db = tmp_path / "test.db"
    datenbank_erstellen(db)
    verbindung = sqlite3.connect(db)
    verbindung.execute("PRAGMA foreign_keys = ON")
    with pytest.raises(sqlite3.IntegrityError):
        verbindung.execute(
            "INSERT INTO nutzungen (gruppe, nutzung, standard, einheit, vw_l, sigma_v, qw_kwh, sigma_q, profil) "
            "VALUES ('Test', 'Test', 'Test', 'Person', 1, 0, 0, 0, 'gibt es nicht')"
        )
    verbindung.close()