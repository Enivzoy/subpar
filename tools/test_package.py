import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from package import SOURCE, build

SKILL = SOURCE / "skills/subpar"
sys.path.insert(0, str(SKILL / "scripts"))
import lookup


class SubparTests(unittest.TestCase):
    def test_manual(self):
        ids = [k for k, *_ in lookup.sections()]
        expected = {str(i) for i in range(1,81)}
        expected.update(f"{i}.{j}" for i in range(1,81) for j in range(1,21))
        self.assertCountEqual(ids, expected)
        section = lookup.excerpt("§6.3")
        self.assertIn("targeter", section)
        self.assertNotIn("### 6.4", section)
        self.assertIn("§", lookup.excerpt("find:targeter"))

    def test_supplements(self):
        for letter, n in (("A",12), ("B",6), ("C",2)):
            for i in range(1,n+1):
                self.assertLess(len(lookup.excerpt(f"{letter}.{i}")), 1750)
        for topic in lookup.TOPICS:
            self.assertNotIn("[continued:", lookup.excerpt(topic))
        self.assertIn("MythicCrucibleProvider", lookup.excerpt("C.1.7"))

    def test_floors(self):
        for floor in range(1,101):
            data = json.loads(lookup.excerpt(f"floor:{floor}").split("\n",1)[1])
            self.assertEqual(data["number"],floor)

    def test_bounds(self):
        for key in ("floor:0","floor:101","../README.md","C.3","81","6.21","find:"):
            with self.assertRaises(ValueError):
                lookup.excerpt(key)
        for kwargs in [dict(offset=-1),dict(limit=5000),dict(offset=1000000)]:
            with self.assertRaises(ValueError):
                lookup.excerpt("1", **kwargs)
        first = lookup.excerpt("11",limit=128)
        self.assertIn("--offset 128", first)
        self.assertIn(lookup.lookup("11")[1][128:200],lookup.excerpt("11",offset=128))

    def test_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = build(Path(tmp))
            self.assertEqual(path.read_bytes(), build(Path(tmp)).read_bytes())
            with zipfile.ZipFile(path) as archive:
                files = archive.namelist()
                self.assertTrue(all(not set(Path(f).parts) & {"build","__pycache__",".gradle",".."} for f in files))
                self.assertFalse(any(f.endswith((".class",".jar",".exe")) for f in files))
                self.assertIn("skills/subpar/scripts/lookup.py",files)
                self.assertIn("skills/subpar/SKILL.md",files)
                self.assertIn("skills/subpar/aincrad-3d.html",files)
                self.assertEqual(len([f for f in files if "/references/part-" in f]),10)
                self.assertEqual(len([f for f in files if "/references/supplement-" in f]),20)
                self.assertEqual(json.loads(archive.read(".claude-plugin/plugin.json"))["version"],"0.4.0")


if __name__=="__main__":
    unittest.main()
