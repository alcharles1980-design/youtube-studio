"""Normalise a saved source's text the way the ledger's quotes were read: table bars and dot leaders removed, white
space collapsed. Used by check_quotes.py (source-researcher, 17 Dec 2026)."""
import re
def norm(s):
    s = s.replace('\xa0', ' ').replace('|', ' ')
    s = re.sub(r'\.{3,}', ' ', s)
    s = re.sub(r'\s+', ' ', s)
    return s.strip()
