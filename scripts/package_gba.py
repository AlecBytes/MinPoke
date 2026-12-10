"""Inspect the linked GBA ROM and assemble the issue feedback download."""

import argparse
import hashlib
from pathlib import Path
import re
import shutil
import subprocess


def command(*args):
    return subprocess.check_output(args, text=True)


def inspect_rom(rom):
    data = rom.read_bytes()
    if not 192 <= len(data) <= 32 * 1024 * 1024:
        raise ValueError("ROM exceeds its cartridge budget or lacks the GBA header")
    if data[0xA0:0xAC].rstrip(b"\0 ") != b"MINPOKE" or data[0xAC:0xB0] != b"MNPK":
        raise ValueError("Unexpected GBA title or game code")
    if (data[3] != 0xEA or data[0xB2] != 0x96 or
            (sum(data[0xA0:0xBE]) + 0x19) & 255):
        raise ValueError("Invalid GBA entry instruction, fixed byte or header checksum")
    return len(data), hashlib.sha256(data).hexdigest()


def memory_sections(details):
    totals = {"EWRAM": 0, "IWRAM": 0, "ROM": 0}
    for _name, _kind, address, size, flags in re.findall(
        r"^\s*\[\s*\d+\]\s+(\S+)\s+(\S+)\s+([0-9a-fA-F]+)\s+[0-9a-fA-F]+\s+"
        r"([0-9a-fA-F]+)\s+[0-9a-fA-F]+\s+(\S+)", details, re.M
    ):
        if "A" not in flags:
            continue
        address, size = int(address, 16), int(size, 16)
        for label, start, capacity in (
            ("EWRAM", 0x02000000, 256 * 1024),
            ("IWRAM", 0x03000000, 32 * 1024),
            ("ROM", 0x08000000, 32 * 1024 * 1024),
        ):
            if start <= address < start + capacity:
                if address + size > start + capacity:
                    raise ValueError(f"{label} section overruns its address range")
                totals[label] += size
                break
    if not all(totals.values()):
        raise ValueError(f"Could not identify ROM and RAM ELF sections: {totals}")
    return totals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--butano", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}", args.revision):
        raise ValueError("Expected a full Git source revision")
    root = Path(__file__).resolve().parents[1]
    rom = root / "gba/MinPoke.gba"
    elf = root / "gba/MinPoke.elf"
    link_map = root / "gba/build/MinPoke.map"
    if not link_map.is_file():
        raise ValueError("Link map missing")
    size, digest = inspect_rom(rom)
    sections = command("arm-none-eabi-readelf", "-W", "-S", str(elf))
    totals = memory_sections(sections)
    compiler = command("arm-none-eabi-g++", "--version").splitlines()[0]
    butano = command("git", "-C", str(args.butano), "rev-parse", "HEAD").strip()

    args.out.mkdir(parents=True, exist_ok=True)
    output = args.out
    for source, name in (
        (rom, "MinPoke.gba"), (link_map, "MinPoke.map"), (root / "LICENSE", "LICENSE"),
        (root / "README.md", "README.md"),
        (root / "data/firered/POKEAPI-LICENSE.md", "POKEAPI-LICENSE.md"),
    ):
        shutil.copyfile(source, output / name)
    shutil.copytree(root / "docs", output / "docs", dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("legacy"))
    shutil.copyfile(args.butano / "LICENSE", output / "BUTANO-LICENSE")
    # Upstream keeps the notices for bundled components here.
    shutil.copytree(args.butano / "licenses", output / "butano-notices", dirs_exist_ok=True)
    (output / "SHA256SUMS").write_text(f"{digest}  MinPoke.gba\n", encoding="ascii", newline="\n")
    summary = [
        f"MinPoke revision {args.revision}", f"Butano revision {butano}", compiler,
        f"ROM header MINPOKE / MNPK passed; {size} bytes",
        *(f"{region} allocated section bytes: {total}" for region, total in totals.items()),
        "Background VRAM payload: 27136 bytes (25088 tiles, 2048 map)",
        "Palette RAM payload: 32 bytes; no sprite tiles or OAM entries used by MinPoke",
        "ELF section sizes exclude live stack peaks and unused heap capacity.",
        "ROM source (GPLv3): https://github.com/AlecBytes/MinPoke/tree/" + args.revision,
        "Engine source: https://github.com/GValiente/butano/tree/" + butano,
        "",
        sections,
    ]
    (output / "BUILD.txt").write_text("\n".join(summary), encoding="utf-8", newline="\n")
    print("\n".join(summary[:10]))


if __name__ == "__main__":
    main()
