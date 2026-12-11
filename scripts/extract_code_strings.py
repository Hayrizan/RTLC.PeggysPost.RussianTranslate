"""Extract every ldstr instruction with its owning method using ILSpy CLI.

Output is an audit inventory, not a translation whitelist. No game files written.
Requires ilspycmd on PATH; run with --output docs/code_strings.json if desired.
"""
import argparse
import json
import re
import subprocess
from pathlib import Path


def extract(assembly: Path, ilspy: str = 'ilspycmd') -> list[dict]:
    result = subprocess.run([ilspy, '-il', str(assembly)], check=True,
                            capture_output=True, encoding='utf-8-sig', errors='strict')
    entries, pending = [], []
    for line in result.stdout.splitlines():
        match = re.match(r'\s*(IL_[0-9a-fA-F]+):\s+ldstr\s+(.*)$', line)
        if match:
            literal = match[2].strip()
            try:
                value = json.loads(literal)
            except json.JSONDecodeError:
                # Preserve unusual IL quoting verbatim rather than silently dropping it.
                value = None
            pending.append({'offset': match[1], 'text': value, 'il_literal': literal})
        end = re.search(r'// end of method (.+)$', line)
        if end:
            entries.extend({'method': end[1], **entry} for entry in pending)
            pending.clear()
    if pending:
        raise ValueError('Unattributed ldstr instructions: ' + str(pending))
    if not entries:
        raise ValueError('No ldstr instructions extracted')
    return entries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('assembly', type=Path)
    parser.add_argument('--ilspy', default='ilspycmd')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    entries = extract(args.assembly, args.ilspy)
    payload = json.dumps(entries, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload + '\n', encoding='utf-8')
        print(f'{len(entries)} instructions; {len({x["il_literal"] for x in entries})} distinct literals; '
              f'{sum(x["text"] is None for x in entries)} unparsed; {args.output}')
    else:
        print(payload)


if __name__ == '__main__':
    main()
