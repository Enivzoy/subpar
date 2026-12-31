"""Read a bounded excerpt from bundled SubPar files. No server or network access."""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references"
HEADINGS = re.compile(r"^(#{2,3}) (\d+(?:\.\d+)?)\.? (.+)$", re.M)
TOPICS = ("bridge", "wire", "mythic", "stage", "atlas", "check", "workflow")


def sections():
    for path in sorted(REF.glob("part-*.md")):
        body = path.read_text(encoding="utf-8")
        headings = list(HEADINGS.finditer(body))
        for i, head in enumerate(headings):
            depth, key, title = head.groups()
            end = next((m.start() for m in headings[i+1:] if len(m[1]) <= len(depth)), len(body))
            yield key, title, path, body[head.start():end].strip()


def supplement(letter, number):
    files = list(REF.glob(f"supplement-{letter}-{number:02d}-*"))
    if len(files) != 1:
        raise ValueError("Unknown supplement")
    return files[0]


def lookup(raw):
    key = raw.strip().casefold().removeprefix("§")
    if key in TOPICS:
        p = REF / ("d-" + key + ".md")
        return p.name, p.read_text(encoding="utf-8").strip()
    if re.fullmatch(r"floor:\d{1,3}", key):
        n = int(key.split(":")[1])
        path = supplement("b", 5)
        for obj in json.loads(path.read_text(encoding="utf-8")):
            if obj["number"] == n:
                return "B.5 design data, not live coordinates", json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
        raise ValueError("Floor must be 1–100")
    if match := re.fullmatch(r"c\.1\.([1-7])", key):
        p = supplement("c", 1)
        parts = re.split(r"(?m)(?=^## \d+\. )", p.read_text(encoding="utf-8"))
        return p.name, parts[int(match[1])].strip()
    if match := re.fullmatch(r"([abc])\.(\d{1,2})", key):
        p = supplement(match[1], int(match[2]))
        return p.name, p.read_text(encoding="utf-8").strip()
    if key.startswith("find:"):
        terms = set(re.findall(r"[\w-]+", key[5:]))
        if not terms:
            raise ValueError("Supply search terms")
        # Search each subsection once. A part and its subsections otherwise duplicate results.
        results = []
        for k, title, _, text in sections():
            intro = text.split("\n### ", 1)[0].casefold()
            score = sum(5*(term in title.casefold()) + (term in intro) for term in terms)
            if score:
                results.append((score, f"§{k} {title}"))
        matches = sorted(results, key=lambda pair: -pair[0])[:6]
        return "Manual hits", "\n".join(label for _, label in matches) or "No match"
    if re.fullmatch(r"\d{1,2}(?:\.\d{1,2})?", key):
        for k, _, path, text in sections():
            if k == key:
                return path.name, text
    raise ValueError("Choose §1–80, a subsection, A.1–C.2, floor:N, find:term, or " + ", ".join(TOPICS))


def excerpt(key, offset=0, limit=1600):
    if not 128 <= limit <= 4000 or offset < 0:
        raise ValueError("Use 128–4000 characters and a nonnegative offset")
    source, body = lookup(key)
    if offset >= len(body):
        raise ValueError("Offset beyond excerpt")
    end = min(offset+limit, len(body))
    tail = f"\n[continued: --offset {end}]" if end < len(body) else ""
    return f"[{source}]\n" + body[offset:end] + tail


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("key")
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--limit", type=int, default=1600)
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        print(excerpt(args.key, args.offset, args.limit))
    except ValueError as error:
        parser.error(str(error))
