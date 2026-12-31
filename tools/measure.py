"""Optional offline token estimate with tiktoken's cached o200k_base vocabulary."""
from pathlib import Path
import json
import sys
import zipfile
import tiktoken

root = Path(__file__).resolve().parents[1] / "plugin/skills/subpar"
sys.path.insert(0, str(root/"scripts"))
import lookup
enc = tiktoken.get_encoding("o200k_base")
count = lambda s: len(enc.encode_ordinary(s))
with zipfile.ZipFile(sys.argv[1]) as old:
    def read(name):
        return old.read("skills/subpar/"+name).decode("utf-8").replace("\r\n","\n")
    before = read("SKILL.md")
    after = (root/"SKILL.md").read_text(encoding="utf-8")
    index = read("references/INDEX.md")
    section = lookup.lookup("6.3")[1]
    assert section in read("references/part-01-foundations.md")
    rows = {
        "description": [before.split("description: ",1)[1].splitlines()[0], after.split("description: ",1)[1].splitlines()[0]],
        "skill": [before, after],
        "targeter": [before+index+section, after+lookup.excerpt("6.3")],
        "floor74": [before+index+read("references/supplement-b-05-floors-1-to-100.json"), after+lookup.excerpt("floor:74")],
    }
    print(json.dumps({key: list(map(count, pair)) for key,pair in rows.items()}, indent=2))
