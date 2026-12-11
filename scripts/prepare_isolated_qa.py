"""Copy the untouched game build and give the copy a unique Unity save identity.
Never edit the source or the user's persistent data. Requires UnityPy.
"""
import argparse
import hashlib
import json
import shutil
from pathlib import Path
import UnityPy

def manifest(directory):
    return {str(p.relative_to(directory)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in directory.rglob('*') if p.is_file()}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--game', required=True, type=Path)
    parser.add_argument('--copy', required=True, type=Path)
    args = parser.parse_args()
    source, dest = args.game.resolve(), args.copy.resolve()
    assert source != dest and source not in dest.parents and dest not in source.parents
    assert not dest.exists(), 'Refusing to overwrite an existing QA copy'
    dest.mkdir(parents=True)
    names = ["Peggy's Post.exe", "Peggy's Post_Data", 'MonoBleedingEdge', 'UnityPlayer.dll', 'UnityCrashHandler64.exe']
    for name in names:
        p = source / name
        if p.is_dir(): shutil.copytree(p, dest / name)
        else: shutil.copy2(p, dest / name)
    gm = dest / "Peggy's Post_Data" / 'globalgamemanagers'
    env = UnityPy.load(str(gm))
    obj = next(o for o in env.objects if o.type.name == 'PlayerSettings')
    tree = obj.read_typetree()
    assert tree['companyName'] == 'digitarium' and tree['productName'] == "Peggy's Post"
    company, product = 'RTLC_IsolatedQA', dest.name
    tree['companyName'], tree['productName'] = company, product
    obj.save_typetree(tree)
    gm.write_bytes(obj.assets_file.save())
    (gm.parent / 'app.info').write_text(company+'\n'+product+'\n', encoding='utf-8')
    check = UnityPy.load(str(gm))
    saved = next(o for o in check.objects if o.type.name == 'PlayerSettings').read_typetree()
    assert saved['companyName'] == company and saved['productName'] == product
    user_path = Path.home() / 'AppData/LocalLow/digitarium' / "Peggy's Post"
    qa_path = Path.home() / 'AppData/LocalLow' / company / product
    assert qa_path != user_path and not qa_path.exists()
    report = {'source': str(source), 'copy': str(dest), 'qa_data': str(qa_path),
              'user_data': str(user_path), 'user_before': manifest(user_path),
              'original_globalgamemanagers': hashlib.sha256((source/gm.relative_to(dest)).read_bytes()).hexdigest()}
    (dest.parent / (dest.name + '.json')).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k != 'user_before'}, ensure_ascii=False, indent=2))

if __name__ == '__main__': main()
