"""Apply reviewed targets once; preserve all original source keys and modes."""
import collections
import hashlib
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
catalog = root / 'translations/ru.json'
before = catalog.read_bytes()
doc = json.loads(before)
entries = doc['entries']
assert len(entries) == 988, 'Review indices refer to the 988-row baseline only'
assert entries[0]['source'] == "Peggy's Post" and entries[987]['source'] == '(you have <color={0}>{1}</color>)'
old = [e.copy() for e in entries]
for filename in ('review_0_329.json', 'review_330_479.json', 'review_480_987.json', 'review_final.json'):
    review = json.loads((catalog.parent / filename).read_text(encoding='utf-8'))
    for i, target in review.items():
        entries[int(i)]['target'] = target

# Keep both forms of the actual combined warning from NightManager, including
# the precise location of spaces, colour tags and its two-line comments.
fine_source = 'Any remaining unshipped packages will be fined {0} per package <color=orange>at the end of the day tomorrow! </color>(you have <color=orange>{1}</color>)\n'
fine_target = 'За каждую неотправленную посылку начислят штраф {0} <color=orange>завтра в конце дня! </color>(осталось: <color=orange>{1}</color>)\n'
prefix_source = '<color=orange>  **</color>Too many mistakes made! '
prefix_target = '<color=orange>  **</color>Слишком много ошибок! '
def add(s,t,mode=None):
    assert not any(e['source'] == s for e in entries)
    e = {'source': s, 'target': t}
    if mode: e['mode'] = mode
    entries.append(e)
add(fine_source, fine_target, 'template')
for i in (65,66,67):
    s = prefix_source + entries[i]['source'] + '\n'
    t = prefix_target + entries[i]['target'] + '\n'
    add(s,t)
    add(s+fine_source,t+fine_target,'template')

tags = re.compile(r'<[^<>]+>')
holes = re.compile(r'\{\d+\}')
for e in entries:
    assert e['target'].strip(), e['source']
    assert tags.findall(e['source']) == tags.findall(e['target']), e['source']
    assert collections.Counter(holes.findall(e['source'])) == collections.Counter(holes.findall(e['target'])), e['source']
assert len({e['source'] for e in entries}) == len(entries)
assert all(a['source'] == b['source'] and a.get('mode') == b.get('mode') for a,b in zip(old,entries))
diff = [{'index': i, 'source': a['source'], 'before': a['target'], 'after': b['target']} for i,(a,b) in enumerate(zip(old,entries)) if a['target'] != b['target']]
audit = root / 'qa/literary-review-011'
audit.mkdir(parents=True, exist_ok=True)
backup = audit / 'ru.before.json'
assert not backup.exists(), 'Baseline backup already exists; refusing to overwrite'
backup.write_bytes(before)
(audit/'changes.json').write_text(json.dumps({'baseline_sha256':hashlib.sha256(before).hexdigest(),'reviewed':len(old),'changed':len(diff),'new_entries':entries[len(old):],'changes':diff},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
tmp = catalog.with_suffix('.json.tmp')
tmp.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
tmp.replace(catalog)
print(f'Reviewed {len(old)}, changed {len(diff)}, added {len(entries)-len(old)}, final {len(entries)}; templates {sum(e.get("mode")=="template" for e in entries)}')
