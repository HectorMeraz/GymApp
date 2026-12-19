"""Builds docs/productos-mx.json, the catalogue of common products in Mexico.

    python tools/make_catalog.py

tools/catalog.txt says which products go in and how they are shown (name, brand, food group
and portion, checked by hand). The figures per 100 g or ml come from Open Food Facts
(https://world.openfoodfacts.org, ODbL 1.0) by barcode, so running it again refreshes them.
A product whose figures are missing or do not add up is left out and reported.
"""
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIST = ROOT / 'tools' / 'catalog.txt'
OUT = ROOT / 'docs' / 'productos-mx.json'
API = 'https://world.openfoodfacts.org/api/v2/search?'
COLS = ['ean', 'n', 'b', 'g', 'u', 'ps', 'pc', 'pw', 'k', 'pr', 'cb', 'gr', 'gs', 'az', 'na', 'ed', 'kw', 'alt']
FIGURES = {'k': 'energy-kcal', 'pr': 'proteins', 'cb': 'carbohydrates', 'gr': 'fat', 'gs': 'saturated-fat',
           'az': 'sugars', 'na': 'sodium'}
SWEETENERS = re.compile(r'e9(50|51|52|54|55|60|61|62|69)')
WORDS = {'pieza', 'reb', 'taza', 'cda', 'cdita', 'scoop', 'lata', 'bolsa'}


def get(url):
    for i in range(8):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'product-catalog/1.0'})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except OSError:
            if i == 7:
                raise
            time.sleep(8)


def rows():
    """code[,more codes] | name | brand | group | portion g/ml | pieces word | extra search words | figures to leave empty"""
    seen = {}
    for n, line in enumerate(LIST.read_text(encoding='utf-8').splitlines(), 1):
        if not line.strip() or line.startswith('#'):
            continue
        f = [x.strip() for x in line.split('|')]
        f += [''] * (8 - len(f))
        codes = f[0].split(',')
        m = re.fullmatch(r'(\d+(?:\.\d+)?) ?(g|ml)', f[4])
        p = re.fullmatch(r'(\d+(?:\.\d+)?) (\w+)', f[5]) if f[5] else None
        if not m or (f[5] and (not p or p[2] not in WORDS)) or f[3] not in ('a', 'le', 'l', 'c', 'f', 'v', 'g', 'z', ''):
            sys.exit(f'catalog.txt:{n}: {line}')
        for c in codes + [(f[1] + '|' + f[2]).lower()]:
            if c in seen:
                sys.exit(f'catalog.txt:{n}: {c} is already on line {seen[c]}')
            seen[c] = n
        yield {'ean': codes[0], 'alt': ' '.join(codes[1:]), 'n': f[1], 'b': f[2], 'g': f[3], 'ps': float(m[1]), 'u': m[2],
               'pc': float(p[1]) if p else None, 'pw': p[2] if p else '', 'kw': f[6], 'skip': f[7].split()}


def problem(x):
    missing = [k for k in ('k', 'pr', 'cb', 'gr') if x[k] is None]
    if missing:
        return 'missing ' + ', '.join(missing)
    macros = 4 * x['pr'] + 4 * x['cb'] + 9 * x['gr']
    if x['k'] > 905 or abs(x['k'] - macros) > max(15, .25 * max(x['k'], macros)):
        return f"{x['k']} kcal, but its macros add up to {macros:.0f}"
    return ''


def main():
    items = list(rows())
    found = {}
    codes = [x['ean'] for x in items]
    for i in range(0, len(codes), 50):
        q = {'code': ','.join(codes[i:i + 50]), 'page_size': 50, 'fields': 'code,nutriments,additives_tags'}
        for p in get(API + urllib.parse.urlencode(q)).get('products', []):
            found[p['code']] = p
        print(f'{min(i + 50, len(codes))}/{len(codes)}', file=sys.stderr)
        time.sleep(7)
    out = []
    for x in items:
        p = found.get(x['ean'])
        if not p:
            print('not found:', x['ean'], x['n'], x['b'])
            continue
        n = p.get('nutriments') or {}
        for k, name in FIGURES.items():
            v = n.get(name + '_100g')
            x[k] = None if v in (None, '') else round(float(v) * (1000 if k == 'na' else 1), 1)
        x.update(dict.fromkeys(x['skip']))
        x['ed'] = int(any(SWEETENERS.search(a) for a in p.get('additives_tags') or []))
        if x['k'] is not None and x['k'] <= 1:  # sugar-free drinks whose entry skips the zeros
            x.update({k: x[k] or 0 for k in ('pr', 'cb', 'gr')})
        why = problem(x)
        if why:
            print('left out:', x['ean'], x['n'], x['b'], '-', why)
            continue
        out.append([int(v) if isinstance(v, float) and v.is_integer() else v for v in (x[c] for c in COLS)])
    head = {'source': 'Open Food Facts contributors', 'url': 'https://world.openfoodfacts.org',
            'license': 'ODbL 1.0, https://opendatacommons.org/licenses/odbl/1-0/'}
    lines = ',\n'.join(json.dumps(r, ensure_ascii=False, separators=(',', ':')) for r in out)
    body = json.dumps(head, ensure_ascii=False)[1:-1]
    OUT.write_text('{' + body + ',\n"cols":' + json.dumps(COLS, separators=(',', ':')) + ',\n"items":[\n' + lines + '\n]}\n',
                   encoding='utf-8', newline='\n')
    print(f'{len(out)} products, {OUT.stat().st_size / 1024:.0f} KB')


if __name__ == '__main__':
    main()
