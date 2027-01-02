"""Offline checks for directory submissions, before any source links are visited."""
import csv
import re
import unicodedata
from datetime import UTC, datetime, date
from urllib.parse import unquote, urlsplit


def normalized(text):
    return ' '.join(unicodedata.normalize('NFKC', text).casefold().split())


PACK = 'https://education.github.com/pack'
STUDENT_TYPES = {'Free', 'Credits', 'Discount', 'Trial'}
PROOFS = {'GitHub Education', 'School email', 'Enrollment', 'SheerID', 'School invitation'}


def check(source, students=False):
    reader = csv.DictReader(source, delimiter='\t', strict=True)
    expected = 'name category icon color card model description limit url reviewed'.split()
    if students:
        expected += ['proof', 'term']
    if reader.fieldnames != expected:
        raise ValueError('Keep the original catalog header, column order and tabs.')
    names, sources = {}, {}
    for row in reader:
        line = reader.line_num
        if None in row or any(not v or v.strip() != v or v.startswith(('=', '+', '-', '@'))
                              or any(ch in v for ch in '\n\r\t|<>') for v in row.values()):
            raise ValueError(f'Line {line}: fill every field, including icon; avoid formulas, markup and extra columns.')
        name = normalized(row['name'])
        if name in names:
            raise ValueError(f'Line {line}: duplicate name from line {names[name]}.')
        names[name] = line
        url = urlsplit(row['url'])
        if (url.scheme != 'https' or not url.hostname or url.username is not None or
                not re.fullmatch(r'[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', url.netloc) or
                url.hostname.endswith(('.local', '.internal', '.localhost')) or
                any(ch in row['url'] for ch in ' ()\\') or any(ch in row['name'] for ch in '[]')):
            raise ValueError(f'Line {line}: use a direct public HTTPS source and plain-text name.')
        if url.query or re.search(r'/(?:ref|refer|invite|affiliate|referral|r)(?:/|$)', unquote(url.path), re.I):
            raise ValueError(f'Line {line}: use a canonical URL without query parameters, invites or referral paths.')
        anchor = ''
        if students and row['url'].startswith(PACK + '#'):
            if not re.fullmatch('[a-z0-9-]+', url.fragment) or row['proof'] != 'GitHub Education':
                raise ValueError(f'Line {line}: invalid GitHub Education offer anchor or verification method.')
            anchor = url.fragment
        key = (url.hostname.removeprefix('www.'), url.path.rstrip('/'), anchor)
        if key in sources:
            raise ValueError(f'Line {line}: duplicate source from line {sources[key]}. Update the existing entry.')
        sources[key] = line
        if row['model'] not in (STUDENT_TYPES if students else {'Open source', 'Hosted'}):
            raise ValueError(f'Line {line}: invalid model.')
        if students and row['proof'] not in PROOFS:
            raise ValueError(f'Line {line}: invalid verification method.')
        cards = {'No', 'Unknown', 'Required'}
        if students:
            cards.add('Card or PayPal')
        if (row['card'] not in cards or not re.fullmatch('[a-z0-9-]+', row['icon']) or
                not re.fullmatch('[a-fA-F0-9]{6}', row['color']) or
                date.fromisoformat(row['reviewed']) > datetime.now(UTC).date()):
            raise ValueError(f'Line {line}: invalid card, icon, color or review date.')
    if not names:
        raise ValueError('The catalog must contain at least one entry.')


if __name__ == '__main__':
    with open('resources.tsv', encoding='utf-8', newline='') as source:
        check(source)
    with open('students.tsv', encoding='utf-8', newline='') as source:
        check(source, students=True)
