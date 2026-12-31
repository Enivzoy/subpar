"""Package only the standalone Claude plugin. Requires Python 3.10+."""
from pathlib import Path
import hashlib
import json
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'plugin'


def build(out):
    manifest = json.loads((SOURCE / '.claude-plugin/plugin.json').read_text(encoding='utf8'))
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"subpar-v{manifest['version']}.plugin"
    with zipfile.ZipFile(path, 'w') as archive:
        for file in sorted(SOURCE.rglob('*')):
            name = file.relative_to(SOURCE)
            if set(name.parts) & {'__pycache__', '.gradle', '.kotlin', 'build', 'libs', '.idea', '.git'}:
                continue
            if file.is_symlink():
                raise ValueError(f"Symlink not allowed: {name}")
            if not file.is_file():
                continue
            if file.suffix not in {'.md','.json','.yml','.html','.py','.kt','.gradle'}:
                raise ValueError(f"Review file before packaging: {name}")
            data = file.read_bytes().replace(b'\r\n', b'\n')
            data.decode('utf-8')
            entry = zipfile.ZipInfo(name.as_posix(), (2020, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data, zipfile.ZIP_DEFLATED, compresslevel=9)
    with zipfile.ZipFile(path) as z:
        if z.testzip() or '.claude-plugin/plugin.json' not in z.namelist():
            raise ValueError('Invalid archive')
    return path


if __name__ == '__main__':
    package = build(ROOT / 'dist')
    print(hashlib.sha256(package.read_bytes()).hexdigest(), package.name)
