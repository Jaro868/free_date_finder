from datetime import datetime

from termine import TZ, lade_belegt

date_von = datetime(2027, 1, 9, tzinfo=TZ)
date_bis = datetime(2027, 1, 31, tzinfo=TZ)
time_spans = [18, 20]

belegt = lade_belegt([thomas_link], date_von, date_bis)
print(belegt)