from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

import icalendar
import recurring_ical_events
import requests

TZ = ZoneInfo("Europe/Berlin")


def freie_fenster(belegt, von, bis, min_dauer, max_dauer):
    """belegt: Liste aus (start, ende) aller Kalender"""
    ergebnis = []
    frei_ab = von
    for start, ende in sorted(belegt) + [(bis, bis)]:
        luecke = min(start, bis) - frei_ab
        if luecke >= min_dauer:
            dauer = min(luecke, max_dauer)
            ergebnis.append((frei_ab, frei_ab + dauer))
        frei_ab = max(frei_ab, ende)
    return ergebnis

def als_datetime(wert):
    if not isinstance(wert, datetime):    # ganztägig: nur ein Datum
        wert = datetime.combine(wert, time.min)
    if wert.tzinfo is None:               # ohne Zeitzone
        wert = wert.replace(tzinfo=TZ)
    return wert.astimezone(TZ)

def lade_belegt(links, von, bis, ignore_ganztaegig = False):
    belegt = []
    for link in links:
        url = link.replace("webcal://", "https://")
        antwort = requests.get(url, timeout=10)
        antwort.raise_for_status()
        kalender = icalendar.Calendar.from_ical(antwort.content)
        for e in recurring_ical_events.of(kalender).between(von, bis):
            if e.get("TRANSP") == "TRANSPARENT":   # als "frei" markiert
                continue
            if e.get("STATUS") == "CANCELLED":     # abgesagt
                continue
            ganztaegig = not isinstance(e["DTSTART"].dt, datetime)
            if ignore_ganztaegig and ganztaegig:
                continue
            belegt.append((als_datetime(e["DTSTART"].dt),
                           als_datetime(e["DTEND"].dt)))
    return belegt

def schlage_termine_vor(belegt, erster_tag, letzter_tag, min_dauer,
                        uhr_von=time(18), uhr_bis=time(22),
                        wochentage=None, wochen_im_monat=None):
    vorschlaege = []
    tag = erster_tag
    while tag <= letzter_tag:
        # der wievielte dieses Wochentags im Monat. Tag 1–7 ergibt 1, Tag 8–14 ergibt 2 (// teilt ohne Rest)
        nummer_tag_in_monat = (tag.day - 1) // 7 + 1

        #ist das das letzte Auftreten des Wochentags im Monat
        ist_letzte = (tag + timedelta(days=7)).month != tag.month

        #wenn Anforderungen an den Wochentag übergeben wurden, entspricht der derzeitige Tag diesen  
        passt_tag = wochentage is None or tag.weekday() in wochentage

        #wenn Anforderungen an die Woche übergeben wurden, entspricht die derzeitige Woche diesen  
        passt_woche = (wochen_im_monat is None
                       or nummer_tag_in_monat in wochen_im_monat
                       or (ist_letzte and -1 in wochen_im_monat))

        if passt_tag and passt_woche:
            
            end_tag = tag
            if uhr_bis <= uhr_von:          # über Mitternacht
                end_tag = tag + timedelta(days=1)
            von = datetime.combine(tag, uhr_von, tzinfo=TZ)
            bis = datetime.combine(end_tag, uhr_bis, tzinfo=TZ)
            vorschlaege += freie_fenster(belegt, von, bis, min_dauer)

        tag += timedelta(days=1)
    return vorschlaege