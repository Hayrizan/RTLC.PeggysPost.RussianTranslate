"""Check Russian alphabet coverage in shipped TTFs (requires fonttools)."""
from pathlib import Path
import sys
from fontTools.ttLib import TTFont

REQUIRED = set(range(0x410, 0x450)) | {0x401, 0x451}

def main():
    paths = [Path(p) for p in sys.argv[1:]] or sorted(
        (Path(__file__).resolve().parents[1] / 'assets' / 'fonts').glob('*.ttf'))
    ok = bool(paths)
    for path in paths:
        with TTFont(path) as font:
            missing = REQUIRED - set(font.getBestCmap())
        print(f'{path.name}: {len(REQUIRED)-len(missing)}/66; missing: ' +
              ', '.join(f'U+{c:04X}' for c in sorted(missing)))
        ok &= not missing
    return 0 if ok else 1

if __name__ == '__main__':
    raise SystemExit(main())
