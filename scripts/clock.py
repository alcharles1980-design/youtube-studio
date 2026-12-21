"""One clock for the whole repo (setup review, 14 Dec 2026).

Every date a tool WRITES or COMPARES uses the repo's one clock: US Eastern (America/New_York, "ET"). That is the clock Albert's
notes and decisions are stamped in across his repos ("Albert, 14 Dec 2026 22:39 ET"); it says nothing about where he lives.
The cloud workspace happens to run on Eastern time and GitHub's runners on UTC, and a note given at 22:30 ET on the 14th must not
be filed under the 15th.
Use these helpers instead of datetime.date.today() / datetime.now():

    from clock import today, now, stamp, day_text
    today()      -> datetime.date in US Eastern
    now()        -> timezone-aware datetime in US Eastern
    stamp()      -> '2026-12-14 23:05 ET'   (for logs and generated files)
    day_text()   -> '14 Dec 2026'           (the form used in status pages and in Albert's word: **Albert (14 Dec 2026):** "...")

Importing from a script outside scripts/:  sys.path.insert(0, str(ROOT / 'scripts')); from clock import today
"""
import datetime
from zoneinfo import ZoneInfo

TZ = ZoneInfo('America/New_York')
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()


def now():
    return datetime.datetime.now(TZ)


def today():
    return now().date()


def stamp(dt=None):
    return (dt or now()).strftime('%Y-%m-%d %H:%M') + ' ET'


def day_text(d=None):
    d = d or today()
    return f'{d.day} {MONTHS[d.month - 1]} {d.year}'


def selftest():
    import os, time
    fails = []
    for tz in ('UTC', 'Asia/Tokyo', 'America/Los_Angeles'):          # the answer must not depend on the machine's own zone
        os.environ['TZ'] = tz; time.tzset()
        if now().utcoffset() not in (datetime.timedelta(hours=-5), datetime.timedelta(hours=-4)): fails.append(f'offset wrong under TZ={tz}')
    if day_text(datetime.date(2026, 12, 4)) != '4 Dec 2026': fails.append('day_text')
    if not stamp(datetime.datetime(2026, 12, 14, 23, 5, tzinfo=TZ)).startswith('2026-12-14 23:05 ET'): fails.append('stamp')
    print('clock selftest:', 'PASS' if not fails else 'FAIL ' + '; '.join(fails)); return 1 if fails else 0


if __name__ == '__main__':
    import sys
    sys.exit(selftest() if sys.argv[1:] == ['selftest'] else (print(stamp(), '|', day_text()) or 0))
