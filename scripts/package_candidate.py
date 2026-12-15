"""Build a deterministic candidate ZIP with an exact source snapshot."""

import argparse
import gzip
import hashlib
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from compile_guide import DEFAULT_PACKS

ROOT = Path(__file__).resolve().parents[1]


def git_archive(repository, revision, prefix, output, *paths):
    subprocess.run([
        "git", "-c", f"safe.directory={repository}", "-C", str(repository),
        "archive", "--format=tar", f"--prefix={prefix}/", f"--output={output}",
        revision, *paths,
    ], check=True)


def source_snapshot(package, butano, revision):
    with TemporaryDirectory(dir=package.parent) as temporary:
        work = Path(temporary)
        rom_source = work / "minpoke.tar"
        engine_source = work / "butano.tar"
        with (package / "SOURCE.tar.gz").open("wb") as destination:
            with gzip.GzipFile(filename="", fileobj=destination, mode="wb", mtime=0) as compressed:
                # Combining tar members preserves their paths, modes and pinned commit timestamps.
                # Butano's engine subtree includes its bundled third-party implementation.
                git_archive(ROOT, revision, "minpoke", rom_source)
                engine = "67afc034335e2aa873091c6da20d9568984b8d0b"
                git_archive(butano, engine, "butano", engine_source, "butano", "licenses", "LICENSE")
                with tarfile.open(fileobj=compressed, mode="w|") as merged:
                    for source in (rom_source, engine_source):
                        with tarfile.open(source) as archive:
                            for member in archive:
                                merged.addfile(member, archive.extractfile(member) if member.isfile() else None)


def package_zip(directory, output):
    with ZipFile(output, "w") as archive:
        for path in sorted(directory.rglob("*")):
            if path.is_file():
                member = ZipInfo(path.relative_to(directory).as_posix(), date_time=(2020, 1, 1, 0, 0, 0))
                member.compress_type = ZIP_DEFLATED
                member.external_attr = 0o100644 << 16
                archive.writestr(member, path.read_bytes(), compresslevel=9)


def verify_candidate(output, revision, rom_hash):
    with ZipFile(output) as archive:
        if archive.testzip():
            raise ValueError("Candidate archive CRC failure")
        if hashlib.sha256(archive.read("MinPoke.gba")).hexdigest() != rom_hash:
            raise ValueError("Candidate ROM checksum mismatch")
        if archive.read("SHA256SUMS").decode().split()[0] != rom_hash:
            raise ValueError("Bundled ROM checksum file differs from the linked ROM")
        build = archive.read("BUILD.txt").decode()
        if f"MinPoke revision {revision}\n" not in build:
            raise ValueError("Candidate revision differs from linked build revision")
        for name in ("LICENSE", "POKEAPI-LICENSE.md", "BUTANO-LICENSE",
                     "docs/TESTING.md", "docs/RELEASE.md", "SHA256SUMS", "CANDIDATE.txt"):
            archive.getinfo(name)
        with archive.open("SOURCE.tar.gz") as bundled:
            with tarfile.open(fileobj=bundled, mode="r|gz") as source:
                required = {"minpoke/gba/src/main.cpp", "minpoke/LICENSE",
                            "minpoke/scripts/compile_guide.py", "minpoke/data/firered/guide.json",
                            "butano/butano/include/bn_core.h", "butano/LICENSE"}
                for pack in DEFAULT_PACKS:
                    edition = pack.name
                    required.update(f"minpoke/data/{edition}/{name}.json"
                                    for name in ("manifest", "pokemon", "details", "guide", "sources"))
                for member in source:
                    required.discard(member.name)
                if required:
                    raise ValueError(f"Missing files from source archive: {sorted(required)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--butano", type=Path, required=True)
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    if not re.fullmatch(r"[a-f0-9]{40}", args.revision):
        raise ValueError("Expected a full Git revision")
    package = args.package.resolve()
    output = args.output.resolve()
    if output.is_relative_to(package):
        raise ValueError("Place the ZIP outside the package input directory")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    work = output.parent
    rom_hash = hashlib.sha256((package / "MinPoke.gba").read_bytes()).hexdigest()
    # Stage separately so repeated runs do not mutate the feedback bundle.
    with TemporaryDirectory(dir=work) as temporary:
        stage = Path(temporary) / "MinPoke"
        shutil.copytree(package, stage)
        (stage / "CANDIDATE.txt").write_text(
            f"Build label: candidate-{args.revision[:12]}\n"
            f"Source revision: {args.revision}\n"
            f"ROM SHA-256: {rom_hash}\n"
            "Install and troubleshooting: docs/RELEASE.md\n"
            "Exact MinPoke and Butano build source: SOURCE.tar.gz\n",
            encoding="utf-8", newline="\n",
        )
        source_snapshot(stage, args.butano.resolve(), args.revision)
        pending = output.with_suffix(".tmp")
        package_zip(stage, pending)
        verify_candidate(pending, args.revision, rom_hash)
        pending.replace(output)
    checksum = hashlib.sha256(output.read_bytes()).hexdigest()
    output.with_suffix(".zip.sha256").write_text(f"{checksum}  {output.name}\n", encoding="ascii", newline="\n")
    print(f"Verified candidate-{args.revision[:12]}: {output.name} ({output.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
