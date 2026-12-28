from datetime import datetime, timedelta

from test_termine import freie_fenster


def t(h):
    return datetime(2027, 1, 9, h)

def test_ueberlappende_termine():
    belegt = [(t(10), t(12)), (t(11), t(13))]
    ergebnis = freie_fenster(belegt, t(9), t(18), timedelta(hours=2))
    assert ergebnis == [(t(13), t(18))]