"""Build Jekyll paper data offline, optionally refreshing the DBLP snapshot."""
import argparse
from difflib import SequenceMatcher
from html import escape
from pathlib import Path
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

import yaml

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / '_data'
CACHE = ROOT / 'scripts/dblp.xml'
PID = '35/408-5'
URL = f'https://api.dblp.org/v1/pid/{PID}.xml'
MIN_PUBLICATION_YEAR = 2019
GROUPS = ['Conference Papers', 'Journal Articles', '中文论文', 'Preprints']


def read(name):
    return yaml.safe_load((DATA / (name + '.yml')).read_text())


def warn(message):
    print(f'::warning::{message}', file=sys.stderr)


def parse(raw):
    root = ET.fromstring(raw)
    rows = root.findall('r/*')
    if (root.tag != 'dblpperson' or root.get('pid') != PID or not rows
            or len(rows) != int(root.get('n', 0))):
        raise ValueError('Unexpected author or incomplete DBLP response')
    papers = {}
    for x in rows:
        key = x.attrib['key']
        if key in papers or not re.fullmatch(r'[\w./-]+', key):
            raise ValueError(key)
        authors = [re.sub(r' \d{4}$', '', a.text) for a in x.findall('author')]
        title = ''.join(x.find('title').itertext()).rstrip('.')
        if not authors or not title:
            raise ValueError(key)
        item = dict(dblp=key, authors=authors, title=title, year=int(x.findtext('year')),
                    venue=x.findtext('booktitle') or x.findtext('journal') or x.tag)
        volume = x.findtext('volume', '')
        if x.findtext('number'):
            volume += '(' + x.findtext('number') + ')'
        pages = x.findtext('pages', '')
        item['details'] = ': '.join(filter(None, [volume, pages]))
        item['pages'] = pages
        for ee in x.findall('ee'):
            link = ee.text or ''
            if link.startswith('https://doi.org/'):
                item['doi'] = link.split('doi.org/')[1]
            if link.startswith('https://eprint.iacr.org/'):
                item['eprint'] = link.split('org/')[1]
            if 'arXiv.' in link:
                item['arxiv'] = link.split('arXiv.')[1]
        papers[key] = item
    return papers


def normalized(title):
    return ''.join(c for c in title.casefold() if c.isalnum())


def match(item, candidates):
    title = normalized(item['title'])
    hits = []
    for other in candidates:
        target = normalized(other['title'])
        common = set(item['authors']).intersection(other['authors'])
        if title == target and (common - {'Cong Peng', '彭聪'} or item['authors'] == other['authors']):
            hits.append(other)
        elif SequenceMatcher(None, title, target).ratio() > .92:
            warn(f"Check possible duplicate: {item['title']} / {other.get('dblp')}")
    if len(hits) > 1:
        warn(f"Multiple matches for {item['title']}, please specify dblp")
    return hits[0] if len(hits) == 1 else None


def manual_files():
    for path in sorted((ROOT / '_publications').glob('*.md')):
        sections = path.read_text().splitlines()
        if not sections or sections[0] != '---' or '---' not in sections[1:]:
            raise ValueError(f'{path}: missing YAML delimiters')
        item = yaml.safe_load('\n'.join(sections[1:sections.index('---', 1)]))
        for field in ('title', 'authors', 'venue', 'year'):
            if not item.get(field):
                raise ValueError(f'{path}: missing {field}')
        if isinstance(item['authors'], str):
            item['authors'] = [n.strip() for n in item['authors'].split(',')]
        if item['year'] != 'early access' and not re.fullmatch(r'\d{4}', str(item['year'])):
            raise ValueError(f'{path}: invalid year')
        yield item


def merge(records, manual, overrides):
    formal, preprints = [], []
    for key, record in records.items():
        item = {**record, **overrides.get(key, {})}
        if isinstance(item['authors'], str):
            item['authors'] = [n.strip() for n in item['authors'].split(',')]
        (preprints if key.startswith(('journals/iacr/', 'journals/corr/')) else formal).append(item)
    used = set()
    for item in manual:
        if item.get('dblp'):
            hit = next((p for p in formal if p['dblp'] == item['dblp']), None)
            if not hit:
                warn(f"Missing DBLP record {item['dblp']}")
        else:
            hit = match(item, formal)
        if hit:
            if not hit.get('dblp'):
                raise ValueError('Duplicate manual paper: ' + item['title'])
            if hit['dblp'] in used:
                raise ValueError('Duplicate manual paper: ' + item['title'])
            used.add(hit['dblp'])
            # Published metadata replaces provisional fields. Keep personal annotations.
            for field in ('hidden', 'selected', 'corresponding', 'award', 'iacr', 'badges', 'eprint', 'arxiv'):
                if field in item:
                    hit.setdefault(field, item[field])
        else:
            formal.append(item)
    for item in preprints:
        hit = match(item, formal)
        if hit:
            hit['preprint_dblp'] = item['dblp']
            for field in ('eprint', 'arxiv', 'selected', 'award', 'corresponding'):
                if field in item:
                    hit.setdefault(field, item[field])
        else:
            item['category'] = 'Preprints'
            formal.append(item)
    return formal


def render(item, venues, series, students):
    year = item['year']
    if year != 'early access' and int(year) < MIN_PUBLICATION_YEAR:
        return None
    key = item.get('dblp', '')
    code = series.get(key.rpartition('/')[0], item['venue'])
    if code not in venues and code.upper() in venues:
        code = code.upper()
    venue = venues.get(code, {})
    if item.get('hidden', venue.get('hidden', False)):
        return None
    default = GROUPS[0] if key.startswith('conf/') else GROUPS[1]
    group = item.get('category', venue.get('category', default))
    name = escape(venue.get('name', item['venue']))
    authors = []
    for author in item['authors']:
        label = escape(author)
        if author in item.get('corresponding', []):
            label += r'\*'
        if author in ('Cong Peng', '彭聪'):
            label = '**' + label + '**'
        elif author in students:
            label = '<u>' + label + '</u>'
        authors.append(label)
    paper = dict(title=item['title'], category=group, authors=', '.join(authors), year=year)
    if group == GROUPS[0]:
        paper['venue'] = escape(code)
        citation = f'_{name}, **{escape(code)} {year}**_'
        if item.get('pages'):
            citation += ': ' + escape(item['pages']) + '.'
    else:
        details = item.get('details')
        if group == 'Preprints':
            details = item.get('arxiv') or item.get('eprint')
        citation = f'_{name}_, {year}' + (('' if str(details).startswith('(') else ', ') + escape(str(details)) if details else '') + '.'
    paper['citation'] = citation
    for field in ('selected', 'award', 'iacr', 'dblp', 'doi', 'eprint', 'arxiv', 'preprint_dblp', 'badges'):
        value = item.get(field, venue.get(field))
        if value:
            paper[field] = value
    return paper


def generate(records):
    venues = read('venues')
    series = {s: code for code, v in venues.items() for s in v.get('series', [])}
    students = set(read('students') or [])
    overrides = read('overrides') or {}
    for key in overrides.keys() - records.keys():
        warn(f'Unmatched override: {key}')
    items = merge(records, manual_files(), overrides)
    papers = []
    for item in items:
        paper = render(item, venues, series, students)
        if paper is not None:
            papers.append(paper)

    def sort_key(paper):
        year = paper['year']
        return GROUPS.index(paper['category']), -int(year) if str(year).isdigit() else 0

    papers.sort(key=sort_key)
    print(f"{len(records)} DBLP records -> {len(papers)} papers, {sum(bool(p.get('selected')) for p in papers)} selected")
    return '# Generated by scripts/sync_dblp.py\n' + '\n'.join(
        yaml.safe_dump([p], allow_unicode=True, sort_keys=False, width=500) for p in papers)


def save(path, content):
    if not path.exists() or path.read_bytes() != content:
        tmp = path.with_suffix('.tmp')
        tmp.write_bytes(content)
        tmp.replace(path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--refresh', action='store_true')
    args = parser.parse_args()
    raw = CACHE.read_bytes()
    records = parse(raw)
    if args.refresh:
        try:
            response = subprocess.check_output([
                'curl', '-fsSL', '--max-time', '35', '--retry', '2', '-A',
                'PersonalPage/1.0 (+https://cpeng-crypto.github.io/)', URL])
            fresh = parse(response)
            missing = records.keys() - fresh.keys()
            if missing:
                raise ValueError('Review removed DBLP keys: ' + ', '.join(sorted(missing)))
            raw, records = response, fresh
            print('DBLP refresh OK')
        except (subprocess.CalledProcessError, ET.ParseError, ValueError, KeyError, AttributeError, TypeError) as exc:
            warn(f'Using cached DBLP data: {exc}')
    output = generate(records)
    save(CACHE, raw.rstrip() + b'\n')
    save(DATA / 'publications.yml', output.encode())


if __name__ == '__main__':
    main()
