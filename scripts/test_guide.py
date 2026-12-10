"""Compile and test the five Generation III packs and legacy fixtures."""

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


def main():
    work = ROOT / ".work"
    work.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=work) as temporary:
        root = Path(temporary)
        firered = ROOT / "data/firered"
        host_test([firered], root)
        host_test(DEFAULT_PACKS, root, 4)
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
    print("Generation III data, pack switching, deterministic generation, and legacy fixture checks passed.")


if __name__ == "__main__":
    main()
