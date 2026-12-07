# WW-Rechner – Trinkwarmwasser-Speicherauslegung nach SIA 385/2

Web-App zur Auslegung von Trinkwarmwasser-Speichern: vom Tagesbedarf einer Nutzung über die Grob- und
Feinauslegung des Speichers bis zur Wärmeerzeugung. Jeder Rechenschritt zeigt Eingaben, Ergebnis,
Rechenweg mit eingesetzten Zahlen und ein Schema.

Projekt im Modul **Digital Twin Programmieren**, HSLU, HS26 · Team: **Philipp Rickenbach, Gion Blaser**

**Online-Version:** _Link folgt_

---

## Funktionen

Die App ist in vier Tabs gegliedert, die dem Rechenweg folgen. Werte aus einem Tab werden in den nächsten übernommen.

| Tab | Abschnitte |
|---|---|
| **① WW-Tagesbedarf** | 1.1 Nutzung und Belegung (Auswahl aus 28 Nutzungen nach SIA 385/2) · 1.2 Tagesbedarf und Wärmebedarf (mit Streuungszuschlag) · 1.3 Tagesprofil (SIA 385/2 bzw. SIA 2024, anpassbar) |
| **② Speicher Grobauslegung** | 2.1 Wärmebedarf grob · 2.2 Speicher und Speicherverlust · 2.3 Warmhaltekonzepte A/B/C und Verlustzahl ξ · 2.4 Ausstosszeit |
| **③ Speicher Feinauslegung** | 3.1 Gewählter Speicher · 3.2 Warmhalte- und Ausstossverluste · 3.3 Täglicher Wärmebedarf · 3.4 Stundenspitze (drei Methoden) · 3.5 Ladestrategie und erforderliches Speichervolumen · 3.6 Wärmeerzeugerleistung · 3.7 Kontrolle mit dem Summenlinienverfahren |
| **④ Wärmeerzeugung und Ladeprinzip** | 4.1 Ladeverlauf im Speicher (Simulation Schicht- und Stufenladung, Wärmepumpe) · 4.2 Nutzungsgrad und Endenergie |

---

## Installation und Start

Voraussetzung: Python 3.12, Git.

```bash
git clone https://github.com/Gion-Hub/ww_rechner.git
cd ww_rechner
```

Umgebung mit **Conda**:

```bash
conda create -n tww python=3.12 -y
conda activate tww
pip install -r requirements.txt
```

oder mit **venv** (Windows):

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

App starten (öffnet `http://localhost:8501`), beenden mit `Ctrl+C`:

```bash
streamlit run app.py
```

Tests ausführen:

```bash
pytest
```

---

## Aufbau

```
ww_rechner/
├── app.py                  Streamlit-Oberfläche: Eingaben, Anzeige, keine Formeln
├── wwrechner/              Rechenkern als Python-Paket (läuft ohne Streamlit)
│   ├── tabellen.py         Konstanten und Normwerte
│   ├── berechnung.py       eine Funktion pro Formel
│   ├── summenlinie.py      Summenlinienverfahren
│   ├── ladung.py           Ladesimulation Schicht-/Stufenladung, Wärmepumpe
│   ├── datenbank.py        SQLite-Datenbank: Nutzungen und Tagesprofile
│   ├── diagramme.py        Diagramme (Matplotlib)
│   ├── schemas.py          Schemas zu den Rechenschritten (Matplotlib)
│   └── oberflaeche.py      Bausteine für das einheitliche Layout
├── daten/
│   ├── nutzungen.csv       28 Nutzungen nach SIA 385/2, Anhang A.3
│   └── profile.csv         12 Tagesprofile (SIA 385/2, SIA 2024)
├── tests/                  automatische Tests (pytest)
├── requirements.txt        Python-Module mit Versionen
└── pytest.ini              Einstellungen für pytest
```

**Drei Regeln für den Aufbau**

1. Keine Formeln in `app.py`: Die Oberfläche ruft nur Funktionen aus `wwrechner` auf und zeigt an.
2. Kein `print()` und kein `input()` im Rechenkern: Funktionen bekommen Werte und geben Werte zurück.
3. Normwerte nur in `tabellen.py` bzw. in den CSV-Dateien: eine Quelle pro Wert.

Dadurch ist der Rechenkern unabhängig von der Oberfläche testbar und könnte mit einer anderen Oberfläche weiterverwendet werden.

---

## Datenbank

Die SQLite-Datenbank `daten/wwrechner.db` wird beim Start automatisch aus den CSV-Dateien erstellt und
neu aufgebaut, sobald eine CSV-Datei geändert wurde. Sie liegt deshalb nicht im Repository.

| Tabelle | Inhalt | Schlüssel |
|---|---|---|
| `profile` | 12 Tagesprofile mit 24 Stundenwerten, Quelle, Ruhetage pro Woche, Nutzungstage pro Jahr | Primärschlüssel `name` |
| `nutzungen` | 28 Nutzungen: Gruppe, Nutzung, Standard, Bezugseinheit, V<sub>W</sub>, σ<sub>V</sub>, Q<sub>W</sub>, σ<sub>Q</sub> | Primärschlüssel `id`, Fremdschlüssel `profil` → `profile(name)` |

Eine neue Nutzung oder ein neues Tagesprofil wird als Zeile in der jeweiligen CSV-Datei ergänzt; der Code bleibt unverändert.

---

## Tests

`pytest` prüft jede Formel mit Kontrollwerten (zum Beispiel aus dem Handout), die Datenbank mit einer temporären
Test-Datenbank inklusive Fremdschlüssel, das Summenlinienverfahren mit einer Handrechnung und die Energiebilanz
der Ladesimulation. Stand: 66 Tests.

---

## Verwendete Module

| Modul | Einsatz |
|---|---|
| Streamlit | Web-Oberfläche |
| pandas | Tabellen, Einlesen der CSV-Dateien, Datenbankabfragen |
| Matplotlib | Diagramme und Schemas |
| SQLite (`sqlite3`) | Datenbank der Nutzungen und Tagesprofile |
| pytest | automatische Tests |

---

## Quellen und Annahmen

- **SIA 385/2:2025** – Warmwasserbedarf pro Bezugseinheit mit Standardabweichung (Anhang A.3), Tagesprofil Wohnen (Anhang F), Verluste, Verlustzahl, Speicherauslegung
- **SIA 2024** – Personenprofile (Nutzungstag) sowie Ruhe- und Nutzungstage für Nicht-Wohnnutzungen
- Handout und Skript B4 «Erzeugung mit Umweltenergie», Kap. 4.6 (Schicht- und Stufenladung) aus dem Unterricht

**Annahmen**

- Für Nicht-Wohnnutzungen wird die Personenanwesenheit nach SIA 2024 als Näherung für die Warmwasserzapfung
  verwendet und auf 100 % normiert. Bei Hotel, Heimen und Spital sind die Nachtstunden 0–6 Uhr auf 0.1 gesetzt
  (Schlafenszeit). Jedes Profil kann in der App angepasst werden.
- Badewannen haben kein Profil und werden gleichmässig über den Tag verteilt.
- Das Summenlinienverfahren rechnet mit Stundenwerten; kurze Spitzen innerhalb einer Stunde deckt die
  Stundenspitze in Abschnitt 3.4 ab.

---

## Hilfsmittel

Bei der Entwicklung wurde der KI-Assistent Claude (Anthropic) als Lernbegleitung eingesetzt: für Erklärungen,
Fehlersuche und Code-Vorschläge, die wir abgetippt, getestet und angepasst haben.