"""Compile and test all default packs and legacy fixtures."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from compile_guide import DEFAULT_PACKS, ROOT, compile_pack, write_registry


def host_test(packs, output, fixture=0):
    write_registry(packs, output / "include" / "compiled_pack.hpp")
    binary = output / ("guide-test.exe" if os.name == "nt" else "guide-test")
    subprocess.run([
        os.environ.get("CXX", "g++"), "-std=c++20", "-O2", "-Wall", "-Wextra", "-Werror",
        f"-DTEST_FIXTURE={fixture}", "-I", (output / "include").as_posix(), "-I", "gba/include",
        "gba/src/guide.cpp", "tests/guide_test.cpp", "-o", binary.as_posix(),
    ], cwd=ROOT, check=True)
    subprocess.run([binary.as_posix()], check=True)


def rejects(pack, label):
    try:
        compile_pack(pack)
    except (ValueError, KeyError):
        return
    raise AssertionError(f"Accepted malformed input: {label}")


def test_source_tables(root):
    """Malformed acquisition data must not reach the ROM."""
    pack = root / "sources"
    shutil.copytree(ROOT / "data/firered", pack)
    path = pack / "sources.json"
    original = path.read_text(encoding="utf-8")

    def change(label, edit):
        data = json.loads(original)
        edit(data, data["sources"]["giga-drain"])
        path.write_text(json.dumps(data), encoding="utf-8")
        rejects(pack, label)

    change("dangling source area", lambda data, rows: rows[0].update(area="area-missing"))
    change("unknown source move", lambda data, rows: data["sources"].update(missing=rows))
    change("unknown source kind", lambda data, rows: rows[0].update(kind="guess"))
    change("price without currency", lambda data, rows: rows[0].update(cost=100))
    change("shop without price", lambda data, rows: rows[0].update(kind="shop"))
    change("overlong place", lambda data, rows: rows[0].update(place="x" * 29))
    change("overlong detail", lambda data, rows: rows[0].update(detail="word " * 30))
    change("uncovered machine", lambda data, rows: data["sources"].pop("giga-drain"))
    change("empty source list", lambda data, rows: rows.clear())
    change("uncovered tutor", lambda data, rows: data["sources"].pop("mimic"))
    change("source without compatibility", lambda data, rows: data["sources"].update(tackle=rows))
    change("obtainable and unavailable", lambda data, rows: data["unavailable"].update({"giga-drain": "No."}))
    path.write_text(original, encoding="utf-8")
    compile_pack(pack)


def main():
    work = ROOT / ".work"
    work.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=work) as temporary:
        root = Path(temporary)
        firered = ROOT / "data/firered"
        host_test([firered], root)
        host_test(DEFAULT_PACKS, root, 4)
        test_source_tables(root)
        first = (root / "include/compiled_pack.hpp").read_bytes()
        write_registry(DEFAULT_PACKS, root / "repeat.hpp")
        assert first == (root / "repeat.hpp").read_bytes()
        fixture = root / "clockwork"
        shutil.copytree(ROOT / "tests/fixtures/clockwork", fixture)
        host_test([fixture], root, 1)
        supplement = fixture / "guide.json"
        chart = {"copper": {"copper": 2, "steam": 4}, "steam": {"copper": 1, "steam": 0}}
        data = {"schema_version": 1, "matrix": chart}
        supplement.write_text(json.dumps(data), encoding="utf-8")
        host_test([fixture], root, 2)
        host_test([firered, fixture], root, 3)
        try:
            write_registry([firered, firered], root / "duplicate.hpp")
        except ValueError as error:
            assert "Duplicate game ID" in str(error)
        else:
            raise AssertionError("Accepted duplicate game ID")

        chart["steam"]["copper"] = 3
        supplement.write_text(json.dumps(data), encoding="utf-8")
        rejects(fixture, "illegal multiplier")
        del chart["steam"]["copper"]
        supplement.write_text(json.dumps(data), encoding="utf-8")
        rejects(fixture, "incomplete chart")
        supplement.unlink()

        details = fixture / "details.json"
        original = json.loads(details.read_text(encoding="utf-8"))
        original["species"]["cog-01"]["level_up"][0]["move_id"] = "missing"
        details.write_text(json.dumps(original), encoding="utf-8")
        rejects(fixture, "dangling move")

        manifest = fixture / "manifest.json"
        original = json.loads(manifest.read_text(encoding="utf-8"))
        original.update(schema_version=1, sections=["pokedex"])
        manifest.write_text(json.dumps(original), encoding="utf-8")
        details.unlink()
        host_test([fixture], root, 1)
    print("Generation I-III data, pack switching, deterministic generation, and legacy fixture checks passed.")


if __name__ == "__main__":
    main()
