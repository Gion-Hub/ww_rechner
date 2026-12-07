"""SQLite-Datenbank mit den Kennwerten der Nutzungen (SIA 385/2, Anhang A.3) und den Tagesprofilen
(Wohnen nach SIA 385/2 Anhang F, übrige Nutzungen als Personenprofil nach SIA 2024).

Die Datenbank wird automatisch aus den CSV-Dateien im Ordner daten/ erstellt:
beim ersten Start und jedes Mal, wenn eine CSV-Datei geändert wurde.
"""

import sqlite3
from pathlib import Path

import pandas as pd

DATEN_ORDNER = Path(__file__).resolve().parent.parent / "daten"
CSV_DATEI = DATEN_ORDNER / "nutzungen.csv"
PROFIL_CSV = DATEN_ORDNER / "profile.csv"
DB_DATEI = DATEN_ORDNER / "wwrechner.db"

STUNDEN = [f"h{h:02d}" for h in range(24)]  # Spaltennamen h00 … h23


def datenbank_erstellen(db_datei=DB_DATEI, csv_datei=CSV_DATEI, profil_csv=PROFIL_CSV):
    """Erstellt die Tabellen 'profile' und 'nutzungen' und füllt sie mit den Werten aus den CSV-Dateien."""
    profile = pd.read_csv(profil_csv, sep=";")
    nutzungen = pd.read_csv(csv_datei, sep=";")

    verbindung = sqlite3.connect(db_datei)
    verbindung.execute("PRAGMA foreign_keys = ON")
    verbindung.execute("DROP TABLE IF EXISTS nutzungen")
    verbindung.execute("DROP TABLE IF EXISTS profile")

    # Tabelle 1: Tagesprofile, eine Zeile pro Profil, 24 Spalten für die Stundenwerte
    # (Wohnen: Anteile in %, SIA 2024: Personenanwesenheit 0 bis 1; die Rechnung normiert beides auf 100 %)
    stunden_spalten = ", ".join(f"{s} REAL NOT NULL" for s in STUNDEN)
    verbindung.execute(f"""
        CREATE TABLE profile (
            name                  TEXT PRIMARY KEY,
            quelle                TEXT NOT NULL,
            ruhetage_pro_woche    INTEGER NOT NULL,
            nutzungstage_pro_jahr INTEGER NOT NULL,
            {stunden_spalten}
        )
    """)
    platzhalter = ", ".join("?" * (4 + 24))
    verbindung.executemany(f"INSERT INTO profile VALUES ({platzhalter})", profile.values.tolist())

    # Tabelle 2: Nutzungen, jede verweist über 'profil' auf eine Zeile in 'profile' (Fremdschlüssel)
    verbindung.execute("""
        CREATE TABLE nutzungen (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            gruppe   TEXT NOT NULL,
            nutzung  TEXT NOT NULL,
            standard TEXT NOT NULL,
            einheit  TEXT NOT NULL,
            vw_l     REAL NOT NULL,
            sigma_v  REAL NOT NULL,
            qw_kwh   REAL NOT NULL,
            sigma_q  REAL NOT NULL,
            profil   TEXT NOT NULL REFERENCES profile(name)
        )
    """)
    verbindung.executemany(
        "INSERT INTO nutzungen (gruppe, nutzung, standard, einheit, vw_l, sigma_v, qw_kwh, sigma_q, profil) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        nutzungen.values.tolist(),
    )
    verbindung.commit()
    verbindung.close()


def verbinden(db_datei=DB_DATEI):
    """Öffnet die Datenbank. Fehlt sie oder ist eine CSV-Datei neuer, wird sie zuerst (neu) erstellt."""
    db_datei = Path(db_datei)
    if not db_datei.exists():
        datenbank_erstellen(db_datei)
    else:
        db_zeit = db_datei.stat().st_mtime
        if CSV_DATEI.stat().st_mtime > db_zeit or PROFIL_CSV.stat().st_mtime > db_zeit:
            datenbank_erstellen(db_datei)
    return sqlite3.connect(db_datei)


def gruppen_laden(db_datei=DB_DATEI):
    """Liste aller Gruppen (Wohnen, Büro, Gastronomie …) in der Reihenfolge der Tabelle."""
    verbindung = verbinden(db_datei)
    zeilen = verbindung.execute(
        "SELECT gruppe FROM nutzungen GROUP BY gruppe ORDER BY MIN(id)"
    ).fetchall()
    verbindung.close()
    return [zeile[0] for zeile in zeilen]


def nutzungen_laden(gruppe, db_datei=DB_DATEI):
    """Alle Nutzungen einer Gruppe als pandas-Tabelle."""
    verbindung = verbinden(db_datei)
    tabelle = pd.read_sql(
        "SELECT * FROM nutzungen WHERE gruppe = ? ORDER BY id",
        verbindung,
        params=(gruppe,),
    )
    verbindung.close()
    return tabelle


def profilnamen_laden(db_datei=DB_DATEI):
    """Namen aller Tagesprofile in der Reihenfolge der CSV-Datei."""
    verbindung = verbinden(db_datei)
    zeilen = verbindung.execute("SELECT name FROM profile ORDER BY rowid").fetchall()
    verbindung.close()
    return [zeile[0] for zeile in zeilen]


def profil_laden(name, db_datei=DB_DATEI):
    """Die 24 Stundenwerte eines Profils, so wie sie in der Datenbank stehen (noch nicht auf 100 % normiert)."""
    verbindung = verbinden(db_datei)
    zeile = verbindung.execute(
        f"SELECT {', '.join(STUNDEN)} FROM profile WHERE name = ?", (name,)
    ).fetchone()
    verbindung.close()
    return list(zeile)


def nutzungstage_laden(name, db_datei=DB_DATEI):
    """Ruhetage pro Woche und Nutzungstage pro Jahr eines Profils (SIA 2024)."""
    verbindung = verbinden(db_datei)
    zeile = verbindung.execute(
        "SELECT ruhetage_pro_woche, nutzungstage_pro_jahr FROM profile WHERE name = ?", (name,)
    ).fetchone()
    verbindung.close()
    return zeile[0], zeile[1]
