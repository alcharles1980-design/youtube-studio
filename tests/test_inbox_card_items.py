"""INBOX rows that asked for a line on an agent's card, closed because the card says it (coach, 17 Dec 2026). A card line held by nothing can vanish in the next
rewrite; this test keeps each one. Loose on wording (another agent may reword a card), strict on the meaning.
  i022: the showrunner never changes content itself (script, pictures ...) and hands a fix to the scriptwriter (.claude/agents/showrunner.md, Never line and rule 8).
Run: python3 tests/test_inbox_card_items.py"""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
sr = (ROOT / '.claude/agents/showrunner.md').read_text()
never = next((l for l in sr.splitlines() if l.startswith('**Never:**')), '')
if not re.search(r'(write|chang)\w*[^.]{0,40}content', never, re.I) or 'script' not in never.lower() or 'picture' not in never.lower():
    fails.append('i022: the showrunner card\'s **Never:** line no longer says it never writes or changes content (script, pictures)')
if not re.search(r'hand the fix to the scriptwriter', sr, re.I):
    fails.append('i022: the showrunner card no longer says a script fix goes to the scriptwriter (handoff note)')
print('\n'.join(fails) if fails else 'card items: the showrunner card keeps its no-content-edits line (i022)'); sys.exit(1 if fails else 0)
