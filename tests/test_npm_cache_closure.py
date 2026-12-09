import json
from pathlib import Path
import unittest
import copy

ROOT = Path(__file__).resolve().parents[1]

def validate_cache_closure(manifest, lock):
    packages = lock["packages"]
    root = packages[""]
    assert manifest.get("optionalDependencies", {}).get("lru-cache") == "11.5.4"
    assert root.get("optionalDependencies", {}).get("lru-cache") == "11.5.4"
    cache = packages["node_modules/lru-cache"]
    assert cache["version"] == "11.5.4" and cache.get("optional") is True
    assert cache.get("integrity", "").startswith("sha512-")
    babel = packages["node_modules/@babel/helper-compilation-targets/node_modules/lru-cache"]
    assert babel["version"] == "5.1.1"
    assert babel.get("integrity", "").startswith("sha512-")

class CacheClosureTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        self.lock = json.loads((ROOT / "package-lock.json").read_text(encoding="utf-8"))

    def test_committed_cache_closure(self):
        validate_cache_closure(self.manifest, self.lock)

    def test_rejects_stale_root(self):
        lock = copy.deepcopy(self.lock)
        lock["packages"]["node_modules/lru-cache"]["version"] = "5.1.1"
        with self.assertRaises(AssertionError):
            validate_cache_closure(self.manifest, lock)

    def test_rejects_missing_babel_resolution(self):
        lock = copy.deepcopy(self.lock)
        del lock["packages"]["node_modules/@babel/helper-compilation-targets/node_modules/lru-cache"]
        with self.assertRaises(KeyError):
            validate_cache_closure(self.manifest, lock)

    def test_rejects_manifest_lock_mismatch(self):
        lock = copy.deepcopy(self.lock)
        del lock["packages"][""]["optionalDependencies"]["lru-cache"]
        with self.assertRaises(AssertionError):
            validate_cache_closure(self.manifest, lock)

if __name__ == "__main__":
    unittest.main()
