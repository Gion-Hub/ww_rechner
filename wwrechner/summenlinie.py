"""Summenlinienverfahren: Zapf- und Ladesummenlinie über 24 Stunden.

Die Zapfsummenlinie zählt auf, wie viel Wärme bis zu einer Uhrzeit entnommen wurde,
die Ladesummenlinie, wie viel nachgeladen wurde. Der grösste Abstand der beiden
Linien ist der Wärmeinhalt, den der Speicher puffern muss.
"""


def zapfung_pro_stunde_kwh(nutzwaerme_kwh, gesamtwaerme_kwh, profil_prozent):
    """Wärmeentnahme pro Stunde [kWh]: Nutzwärme nach Tagesprofil, Verluste gleichmässig über 24 h."""
    verluste_pro_stunde = (gesamtwaerme_kwh - nutzwaerme_kwh) / 24
    return [nutzwaerme_kwh * anteil / 100 + verluste_pro_stunde for anteil in profil_prozent]


def ladeanteile(ladezyklen, ladezeit_h, start_h):
    """Für jede Stunde: welcher Anteil der Stunde geladen wird (0 bis 1).
    Die Ladungen sind gleichmässig über den Tag verteilt, auch über Mitternacht hinweg."""
    anteile = [0.0] * 24
    abstand = 24 / ladezyklen
    for zyklus in range(ladezyklen):
        beginn = start_h + zyklus * abstand
        ende = beginn + ladezeit_h
        for stunde in range(24):
            for tag in (0, 24, 48):  # gleiche Stunde am nächsten Tag, falls die Ladung über Mitternacht geht
                ueberlappung = min(stunde + 1 + tag, ende) - max(stunde + tag, beginn)
                if ueberlappung > 0:
                    anteile[stunde] = min(1.0, anteile[stunde] + ueberlappung)
    return anteile


def ladung_pro_stunde_kwh(tagesmenge_kwh, anteile):
    """Verteilt die Tagesmenge auf die Ladestunden. Über den Tag wird genau so viel geladen wie entnommen."""
    summe = sum(anteile)
    return [tagesmenge_kwh * anteil / summe for anteil in anteile]


def summenlinie(stundenwerte):
    """Aufsummierte Werte: 25 Punkte von 0 bis 24 Uhr, beginnt bei 0."""
    summe = [0.0]
    for wert in stundenwerte:
        summe.append(summe[-1] + wert)
    return summe


def speicherbedarf_kwh(zapf_summe, lade_summe):
    """Grösster Abstand der beiden Summenlinien = Wärmeinhalt, den der Speicher puffern muss."""
    differenz = [z - l for z, l in zip(zapf_summe, lade_summe)]
    return max(differenz) - min(differenz)


def speicherinhalt_kwh(zapf_summe, lade_summe):
    """Speicherinhalt über den Tag, so gewählt, dass der Speicher nie leer wird (Minimum = 0)."""
    differenz = [z - l for z, l in zip(zapf_summe, lade_summe)]
    inhalt_um_mitternacht = max(differenz)
    return [inhalt_um_mitternacht - d for d in differenz]