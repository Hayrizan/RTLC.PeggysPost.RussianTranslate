"""Read-only export of Unity scene/resource text for Peggy's Post.

Usage: python scripts/extract_assets.py --game "C:/.../Peggy's Post"
"""
import argparse
import collections
import json
import re
import struct
from pathlib import Path

import UnityPy


SKIP_SHORT = {"None", "True", "False", "null", "UnityEngine", "MonoBehaviour"}
PRINTABLE = re.compile(r"[\w\d.,:;!?$€%&()'‘’\[\]#@+*/<>\- _\r\n\t«»—–]+", re.UNICODE)


def meaningful(s):
    s = s.strip("\x00\r\n\t ")
    if len(s) < 3 or len(s) > 25000 or s in SKIP_SHORT:
        return False
    if any(ord(c) < 32 and c not in "\r\n\t" for c in s):
        return False
    if sum(c.isalpha() for c in s) < 2:
        return False
    if len(PRINTABLE.findall(s)) == 0:
        return False
    return True


def encoded_strings(raw):
    """Find length-prefixed UTF-8 Unity strings in a serialized object.

    Unity serializes strings as int32 length + payload + 4-byte alignment.
    This fallback covers MonoBehaviour data whose script typetrees are absent.
    """
    result = []
    last_end = 0
    for pos in range(0, len(raw) - 8):
        if pos < last_end:
            continue
        size = struct.unpack_from("<i", raw, pos)[0]
        if size < 3 or size > 20000 or pos + size + 4 > len(raw):
            continue
        payload = raw[pos + 4 : pos + 4 + size]
        try:
            value = payload.decode("utf-8")
        except UnicodeDecodeError:
            continue
        if meaningful(value):
            result.append({"offset": pos, "text": value})
            last_end = pos + 4 + size
    return result


def walk_typetree(value, path=""):
    if isinstance(value, str):
        if meaningful(value):
            yield path, value
    elif isinstance(value, dict):
        for key, child in value.items():
            if key in {"m_Name", "m_Script", "m_PrefabInstance", "m_CorrespondingSourceObject"}:
                continue
            yield from walk_typetree(child, path + "." + key)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from walk_typetree(child, path + f"[{index}]")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--game", default=str(Path.home() / "Desktop" / "Peggy's Post"))
    parser.add_argument("--output", default="extracted")
    opts = parser.parse_args()
    data = Path(opts.game) / "Peggy's Post_Data"
    out = Path(opts.output)
    out.mkdir(parents=True, exist_ok=True)
    text_out = out / "textassets"
    text_out.mkdir(exist_ok=True)
    assets = [data / "resources.assets", data / "globalgamemanagers.assets"]
    assets += sorted(data.glob("sharedassets*.assets"))
    assets += sorted(f for f in data.glob("level*") if f.is_file() and f.suffix == "")
    records = []
    asset_types = collections.Counter()
    failures = collections.Counter()
    for file in assets:
        print("Scanning", file.name, flush=True)
        env = UnityPy.load(str(file))
        for obj in env.objects:
            category = obj.type.name
            asset_types[category] += 1
            if category == "TextAsset":
                try:
                    a = obj.read()
                    content = a.m_Script
                    if not isinstance(content, str):
                        content = bytes(content).decode("utf-8-sig", errors="replace")
                    # The game's basis33 license README contains a Windows-1252
                    # smart apostrophe returned as a surrogate-escaped raw byte.
                    # Preserve readability without dropping the TextAsset.
                    if any(0xDC80 <= ord(c) <= 0xDCFF for c in content):
                        content = "".join(
                            bytes([ord(c) - 0xDC00]).decode("cp1252", errors="replace")
                            if 0xDC80 <= ord(c) <= 0xDCFF else c
                            for c in content
                        )
                    suffix = re.sub(r"[^\w.\-]", "_", a.m_Name)
                    (text_out / f"{file.stem}_{obj.path_id}_{suffix}.txt").write_text(content, encoding="utf-8")
                    records.append({"file": file.name, "id": obj.path_id, "type": category, "name": a.m_Name, "field": "m_Script", "text": content})
                except Exception as exc:
                    failures["TextAsset:" + type(exc).__name__] += 1
                    print("TextAsset skipped:", file.name, obj.path_id, type(exc).__name__, str(exc)[:180], flush=True)
                continue
            if category not in {"MonoBehaviour", "GameObject", "Font", "Sprite", "TextMesh", "MonoScript"}:
                continue
            fields = []
            tree = None
            try:
                tree = obj.read_typetree()
            except Exception:
                try:
                    tree = obj.read_typetree(check_read=False)
                except Exception as exc:
                    failures[category + ":" + type(exc).__name__] += 1
            if tree is not None:
                fields = [{"field": field, "text": text} for field, text in walk_typetree(tree)]
                name = str(tree.get("m_Name", "")) if isinstance(tree, dict) else ""
            else:
                name = ""
            if category == "MonoBehaviour":
                seen = {f["text"] for f in fields}
                for s in encoded_strings(obj.get_raw_data()):
                    if s["text"] not in seen:
                        fields.append({"field": f"raw:{s['offset']}", "text": s["text"]})
                        seen.add(s["text"])
            for item in fields:
                records.append({"file": file.name, "id": obj.path_id, "type": category, "name": name, **item})
    unique = collections.Counter(r["text"] for r in records)
    summary = {
        "objects": sum(asset_types.values()),
        "type_counts": dict(asset_types),
        "failures": dict(failures),
        "records": len(records),
        "unique_strings": len(unique),
        "unique_nontrivial_strings": sum(n >= 1 for k, n in unique.items() if len(k.strip()) >= 8),
    }
    (out / "asset_strings.json").write_text(json.dumps({"summary": summary, "records": records}, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "frequency.json").write_text(json.dumps(unique.most_common(), ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
