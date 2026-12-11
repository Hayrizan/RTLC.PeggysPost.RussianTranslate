"""Read-only, heuristic asset coverage QA; run from any directory."""
import argparse
import collections as C
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOLE = re.compile(r'\{(\d+)\}')
TAG = re.compile(r'<[^<>]+>')
GUID = re.compile(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}', re.I)


def load(path):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f'{path}: duplicate JSON property {key!r}')
            result[key] = value
        return result
    return json.loads(path.read_text(encoding='utf-8-sig'), object_pairs_hook=pairs)


def norm(s):
    return s.replace('\r\n', '\n')


def pattern(s):
    parts, seen, pos = [], set(), 0
    for m in HOLE.finditer(s):
        parts.append(re.escape(s[pos:m.start()]))
        name = 'v' + m[1]
        parts.append(f'(?P={name})' if name in seen else f'(?P<{name}>.*?)')
        seen.add(name)
        pos = m.end()
    parts.append(re.escape(s[pos:]))
    return re.compile('^' + ''.join(parts) + '$', re.S)


def catalog(entries):
    exact, patterns, warnings, seen = {}, [], [], {}
    for i, e in enumerate(entries):
        if not isinstance(e, dict) or not all(isinstance(e.get(k), str) and e[k] for k in ('source', 'target')):
            warnings.append(('invalid entry', i)); continue
        s, t, mode = norm(e['source']), e['target'], e.get('mode', 'exact')
        key = (mode, s)
        if key in seen:
            warnings.append(('duplicate/conflicting' if seen[key] != t else 'duplicate', s))
        seen[key] = t
        if mode not in ('exact', 'template', '', None):
            warnings.append(('unknown mode (runtime exact)', s))
        if TAG.findall(s) != TAG.findall(t):
            warnings.append(('tag difference', s))
        if s == t:
            warnings.append(('identity', s))
        if mode == 'template':
            if C.Counter(HOLE.findall(s)) != C.Counter(HOLE.findall(t)):
                warnings.append(('placeholder difference', s))
            if not HOLE.search(s) or re.search(r'[{}]', HOLE.sub('', s+t)):
                warnings.append(('malformed placeholder', s))
            if len(HOLE.sub('', s).strip()) <= 3 or s.startswith('{') or s.endswith('}'):
                warnings.append(('broad template: review scope', s))
            patterns.append((s, pattern(s), t))
        else:
            if s in exact and exact[s] != t:
                warnings.append(('exact/trim alias conflict', s))
            exact[s] = t
            if len(s.strip()) > 2 and ('\n' in s or s != s.strip()):
                if s.strip() in exact and exact[s.strip()] != t.strip():
                    warnings.append(('trim alias conflict', s))
                exact.setdefault(s.strip(), t.strip())
    return exact, patterns, warnings


def coverage(s, exact, patterns):
    def direct(v):
        if v in exact:
            return 'exact' if exact[v] != v else 'identity'
        for _, p, t in patterns:
            m = p.match(v)
            if m:
                out = t
                for k, val in m.groupdict().items():
                    out = out.replace('{' + k[1:] + '}', val)
                return 'template' if out != v else 'identity'
        return 'missing'
    s = norm(s)
    result = direct(s)
    if result != 'missing': return result
    # Runtime checks lines first, then tagged fragments. Count partial conservatively.
    for parts in (s.split('\n') if '\n' in s else [], TAG.split(s) if TAG.search(s) else []):
        states = [direct(x.strip()) for x in parts if re.search(r'[A-Za-z]', x)]
        if any(x in ('exact','template') for x in states):
            return 'components' if all(x in ('exact','template') for x in states) else 'partial'
    return 'missing'


def classify(r, names, places):
    s = r['text'].strip(); name = r['name']; field = r['field']
    if r['type'] == 'TextAsset': return 'container'
    if r['type'] != 'MonoBehaviour': return 'metadata'
    if GUID.fullmatch(s): return 'metadata'
    if s in places: return 'place/route'
    if s in names or s == "The Postmaster\nPeggy's Point Lighthouse\nNew Simcoe" or (len(s.splitlines()) in (3,4) and re.search(r'(?m)^\d+ .+|^Unit \d+ Box', s)):
        return 'name/address'
    if name in ('GameData','EmptyGameData'): return 'data/identifier'
    if name == 'CollectionRegistry' and field != 'raw:28': return 'UI/game'
    if name: return 'metadata'
    if field not in ('raw:88','raw:144'): return 'metadata'
    if not re.search(r'[A-Za-z]', TAG.sub('', s)) or re.fullmatch(r'[\d.]+\s*(?:g|kg|c|am|pm)',s,re.I): return 'numeric/symbol'
    if re.fullmatch(r'\[[A-Z_]+\]',s): return 'placeholder'
    return 'UI/game'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--assets', type=Path, default=ROOT/'extracted/asset_strings.json')
    p.add_argument('--translations', type=Path, default=ROOT/'translations/ru.json')
    p.add_argument('--limit', type=int, default=40)
    args = p.parse_args()
    records = load(args.assets)['records']; entries = load(args.translations)['entries']
    exact, patterns, warnings = catalog(entries)
    names, places = set(), set()
    shop = []
    for r in records:
        if r['type'] != 'TextAsset': continue
        if r['name'] == 'destinations':
            for line in r['text'].splitlines()[1:]:
                cols = line.split(',')
                if len(cols) == 4:
                    names.update(cols[:2]); places.update(cols[2:]); names.add('\n'.join(cols))
        elif r['name'] == 'shipping_route_stops':
            places.update(x for line in r['text'].splitlines() for x in line.split(',') if x)
        elif r['name'] == 'shop_upgrades':
            for line in r['text'].splitlines()[1:]:
                cols = line.split(',')
                if len(cols) == 7: shop.extend(cols[1:3])
    groups = C.defaultdict(C.Counter)
    for r in records:
        groups[classify(r,names,places)][norm(r['text'])] += 1
    groups['shop CSV fields'].update(shop)
    print(f'Raw records={len(records)} unique={len(set(r["text"] for r in records))}; dictionary entries={len(entries)}; runtime exact keys incl aliases={len(exact)}; templates={len(patterns)}')
    for cat, values in sorted(groups.items()):
        counts, weighted = C.Counter(), C.Counter()
        for s,n in values.items():
            state = coverage(s,exact,patterns) if cat in ('UI/game','name/address','place/route','shop CSV fields') else 'excluded'
            counts[state]+=1; weighted[state]+=n
        print(cat, 'unique',len(values),dict(counts),'records',sum(values.values()),dict(weighted))
    for cat in ('UI/game','shop CSV fields','place/route'):
        missing = [(s,n,coverage(s,exact,patterns)) for s,n in groups[cat].items() if coverage(s,exact,patterns) in ('missing','partial','identity')]
        print('\nPriority gaps:',cat)
        for s,n,state in sorted(missing,key=lambda x:(-len(x[0]),-x[1],x[0]))[:args.limit]:
            print(f'{state} x{n} len={len(s)} {s!r}')
    print('\nCatalog findings:')
    for w in warnings: print(*w,sep=': ')
    print('\nTemplate matches on excluded/non-UI records (potential spillover):')
    for source,p,_ in patterns:
        matches = [s for cat in ('name/address','metadata','numeric/symbol','data/identifier') for s in groups[cat] if s not in exact and p.match(s)]
        if matches: print(repr(source),len(set(matches)),repr(matches[:5]))


if __name__ == '__main__': main()
