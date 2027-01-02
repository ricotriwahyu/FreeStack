"""Validate the curated directory and publish searchable, portable snapshots."""

import csv
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from check_catalog import PACK, check, normalized

SITE = Path('site')
CONFIG = json.loads(Path('config.json').read_text(encoding='utf-8'))
REPO = CONFIG['repo']
HOME = f'https://ricotriwahyu.github.io/{REPO}/'
GIT = f'https://github.com/ricotriwahyu/{REPO}'
TODAY = datetime.now(UTC).date().isoformat()


def probe(url):
    try:
        req = Request(url, headers={'User-Agent': f'{REPO} link checker (+{GIT})'})
        with urlopen(req, timeout=12) as response:
            if url == PACK:
                ids = set(re.findall(r'\bid="([a-z0-9-]+)"', response.read(2000000).decode('utf-8', 'replace')))
                return response.status, ids
            return response.status, None
    except HTTPError as exc:
        return exc.code, None
    except (OSError, HTTPException, ValueError):
        return 0, None


def read_rows(catalog='resources'):
    with open(f'{catalog}.tsv', encoding='utf-8', newline='') as source:
        check(source, students=catalog == 'students')
        source.seek(0)
        rows = list(csv.DictReader(source, delimiter='\t'))
    for r in rows:
        if not (SITE / 'assets' / (r['icon'] + '.svg')).exists():
            r['icon'] = ''
    return rows


def refresh(rows, previous, online):
    history = {r['url']: r for r in previous.get('items', [])}
    if online:
        pages = list(dict.fromkeys(r['url'].partition('#')[0] for r in rows))
        with ThreadPoolExecutor(6) as pool:
            results = dict(zip(pages, pool.map(probe, pages)))
        if not any(200 <= code < 300 for code, _ in results.values()):
            raise RuntimeError('All sources unreachable; keeping previous export')
    for row in rows:
        old = history.get(row['url'], {})
        row['added'] = old.get('added', TODAY)
        if online:
            page, _, anchor = row['url'].partition('#')
            code, ids = results[page]
            row['status'] = 404 if anchor and ids is not None and anchor not in ids else code
        else:
            row['status'] = old.get('status')
        row['checked'] = TODAY if online else old.get('checked')
        row['lastReachable'] = (TODAY if online and 200 <= row['status'] < 300 else old.get('lastReachable'))
        if row['status'] in (404, 410):
            print('::warning::Review missing link:', row['url'])
    return rows


def export(catalog, rows, previous):
    removed = {r['name']: r for r in previous.get('removed', [])}
    for item in previous.get('items', []):
        removed.setdefault(item['name'], {'name': item['name'], 'removed': TODAY})
    for item in rows:
        removed.pop(item['name'], None)
    data = {'date': TODAY, 'items': rows, 'removed': list(removed.values())}
    (SITE / f'{catalog}.json').write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    with (SITE / f'{catalog}.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(catalog, len(rows), 'entries;', sum(r['status'] == 200 for r in rows), 'HTTP 200')


def publish(rows, students):
    categories = sorted({item['category'] for item in rows})
    lines = [f'# {CONFIG["brand"]}', '', CONFIG['intro'], '',
             f'**[Browse the directory]({HOME})** · [JSON](site/resources.json) · [CSV](site/resources.csv) · [Suggest a tool]({GIT}/issues/new?template=resource.yml)', '',
             f'![Directory preview](preview.png)', '',
             f'**{len(rows)} resources** across **{len(categories)} categories** · Updated {TODAY} UTC', '',
             f'**[Student benefits]({HOME}#students)** · {len(students)} offers · [Student JSON](site/students.json) · [Student CSV](site/students.csv)', '',
             'Daily checks track link availability. Limits and card requirements are reviewed manually. Unknown means the requirement was not confirmed. Follow the source links for current terms. Local tools may require your own hardware.', '',
             '## Student benefits', '', '[Preview the student directory](students-preview.png) · Student plans are separate from the general catalog. Free access can expire; credits can run out; discounts still require payment. Always check local eligibility and renewal terms.', '',
             'Eligibility and offers are reviewed against provider pages and the [GitHub Student Developer Pack](https://education.github.com/pack). Student directory inspired by [Claimable](https://claimable.rusha.ngis.ing/).', '',
             '| Offer | Type | Benefit | Verification | Term and restrictions |', '| --- | --- | --- | --- | --- |']
    for r in students:
        lines.append('| [{name}]({url}) | {model} | {limit} | {proof} | {term} |'.format(**r))
    lines.append('')
    for category in categories:
        lines.extend([f'## {category}', '', '| Resource | Free allowance | Card | Reviewed |', '| --- | --- | --- | --- |'])
        for r in rows:
            if r['category'] == category:
                lines.append('| [{name}]({url}) | {limit} | {card} | {reviewed} |'.format(**r))
        lines.append('')
    lines.extend(['## Contributing', '', 'Submit a source-backed correction through Issues, or edit `resources.tsv` and open a pull request. Include an official HTTPS link, plan limits, and review date. Remove discontinued offers from the TSV to archive them on the next build.', '',
                  'Use Python 3.11+. Run `python build.py` for an offline build, `python build.py --check` for live link checks, then `python -m http.server 8000 --directory site`. Open http://localhost:8000. Optional: `python assets.py` refreshes icons and fonts.', '',
                  'The code is MIT licensed. Brand marks belong to their owners. Glyphs: [Simple Icons](https://simpleicons.org/). Inter and Space Grotesk are bundled with their font licenses in `site/assets`.', ''])
    Path('README.md').write_text('\n'.join(lines), encoding='utf-8')
    template = Path('index.template').read_text(encoding='utf-8')
    for key, value in {**CONFIG, 'git': GIT, 'count': str(len(rows)), 'categories': str(len(categories)), 'students':str(len(students))}.items():
        template = template.replace('{{' + key + '}}', value)
    (SITE / 'index.html').write_text(template, encoding='utf-8')


if __name__ == '__main__':
    catalogs = {name:read_rows(name) for name in ('resources', 'students')}
    names = [normalized(r['name']) for rows in catalogs.values() for r in rows]
    if len(names) != len(set(names)):
        raise ValueError('Tool and student offer names must be distinct for bookmarks.')
    for name, rows in catalogs.items():
        path = SITE / f'{name}.json'
        previous = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
        export(name, refresh(rows, previous, '--check' in sys.argv), previous)
    publish(catalogs['resources'], catalogs['students'])
