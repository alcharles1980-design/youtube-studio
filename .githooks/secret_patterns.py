"""The ONE Python reader of .githooks/secret-patterns.txt (one pattern per line, no comments). Fails CLOSED: a missing, empty or broken list
raises SecretListError, and `mask` then hides every long token run instead of nothing (15 Dec 2026 review: a bad pattern turned the scan off).
Use: import importlib.util; load it from the file path (the folder name starts with a dot, so it cannot be imported by name)."""
import pathlib, re, sys
sys.dont_write_bytecode = True

LIST = pathlib.Path(__file__).resolve().parent / 'secret-patterns.txt'


class SecretListError(Exception):
    pass


def patterns(path=LIST):
    """-> the list of pattern strings; raises SecretListError when the file is missing, empty, or a line is not a valid regular expression."""
    try:
        lines = pathlib.Path(path).read_text().splitlines()
    except OSError as e:
        raise SecretListError(f'{path} cannot be read ({e.strerror}): secrets cannot be checked. Restore it: git checkout -- .githooks/secret-patterns.txt')
    pats = [l for l in lines if l.strip()]
    if not pats:
        raise SecretListError(f'{path} is empty: secrets cannot be checked')
    for l in pats:
        try: re.compile(l)
        except re.error as e:
            raise SecretListError(f'{path} has a pattern Python cannot read ({e}): {l[:60]}')
    return pats


def regex(path=LIST):
    return re.compile('|'.join(f'(?:{p})' for p in patterns(path)))


def find(text, path=LIST):
    """-> the first match or None. Raises SecretListError when the list is unusable (the caller must treat that as a failure)."""
    return regex(path).search(text)


def mask(text, path=LIST):
    try: return regex(path).sub('[masked]', text)
    except SecretListError: return re.sub(r'[A-Za-z0-9_+/=.-]{32,}', '[masked]', text)
