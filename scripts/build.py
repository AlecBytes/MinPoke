"""Build the Windows preview or the ARM MinUI PAK from pinned inputs."""

import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from urllib.request import urlopen
from zipfile import ZIP_STORED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / ".work"
TARGET = "armv7-unknown-linux-gnueabihf"
DIST = ROOT / "dist"
PAK = Path("Tools/miyoomini/MinPoke.pak")


def archive(url, sha256):
    local = WORK / url.rsplit("/", 1)[-1]
    if not local.exists():
        print(f"Downloading {url}", flush=True)
        temporary = local.with_suffix(".download")
        with urlopen(url, timeout=90) as response, temporary.open("wb") as output:
            shutil.copyfileobj(response, output)
        temporary.replace(local)
    with local.open("rb") as source:
        actual = hashlib.file_digest(source, "sha256").hexdigest()
    if actual != sha256:
        raise SystemExit(f"Checksum mismatch for {local}. Remove it and retry.")
    return ZipFile(local)


def invoke(args, env):
    subprocess.run(args, cwd=ROOT, env=env, check=True)


def desktop(env, command, large, pack, data_root):
    with archive(
        "https://www.libsdl.org/release/SDL-devel-1.2.15-VC.zip",
        "7443ee5cd1bd2a0f9fa8c01acbeb4c779d0b03f9ce8a2aa47b0637d2a5461e50",
    ) as distribution:
        for name in ("SDL.lib", "SDL.dll"):
            distribution.extract(f"SDL-1.2.15/lib/x64/{name}", WORK)

    sdl = WORK / "SDL-1.2.15/lib/x64"
    env["MINPOKE_SDL_LIB_DIR"] = str(sdl)
    env["PATH"] = str(sdl) + os.pathsep + env["PATH"]
    if command == "check":
        invoke(["cargo", "fmt", "--check"], env)
        invoke(["cargo", "clippy", "--locked", "--all-targets", "--", "-D", "warnings"], env)
        invoke(["cargo", "test", "--locked"], env)
        return

    invoke(["cargo", "build", "--locked"], env)
    output = ROOT / "target/debug"
    shutil.copyfile(sdl / "SDL.dll", output / "SDL.dll")
    if command == "desktop":
        env["MINPOKE_DATA_ROOT"] = str(data_root.resolve())
        args = [str(output / "minpoke.exe"), "--pack", pack]
        if large:
            args.append("--560p")
        invoke(args, env)


def package(env):
    zig = WORK / "zig-windows-x86_64-0.13.0"
    with archive(
        "https://ziglang.org/download/0.13.0/zig-windows-x86_64-0.13.0.zip",
        "d859994725ef9402381e557c60bb57497215682e355204d754ee3df75ee3c158",
    ) as distribution:
        if not (zig / "zig.exe").is_file():
            distribution.extractall(WORK)

    sdl_dir = WORK / "miyoo-sdl"
    sdl_dir.mkdir(exist_ok=True)
    with archive(
        "https://github.com/shauninman/MinUI/releases/download/v20251127-1/MinUI-20251127-1-base.zip",
        "b1a5ffefb7599ea0f68bddd66ebc8158ee5bb371dfa1990c6fed07117b131632",
    ) as distribution:
        with ZipFile(io.BytesIO(distribution.read("MinUI.zip"))) as system:
            sdl = system.read(".system/miyoomini/lib/libSDL-1.2.so.0")
    (sdl_dir / "libSDL-1.2.so.0").write_bytes(sdl)

    linker = WORK / "miyoo-link.cmd"
    linker.write_text(
        '@echo off\n"%MINPOKE_ZIG%" cc -target arm-linux-gnueabihf.2.28 %*\n',
        encoding="ascii",
    )
    env["MINPOKE_ZIG"] = str(zig / "zig.exe")
    env["MINPOKE_SDL_LIB_DIR"] = str(sdl_dir)
    env["ZIG_GLOBAL_CACHE_DIR"] = str(WORK / "zig-cache")
    env["CARGO_TARGET_ARMV7_UNKNOWN_LINUX_GNUEABIHF_LINKER"] = str(linker)
    metadata = json.loads(subprocess.check_output(
        ["cargo", "metadata", "--locked", "--format-version", "1"], cwd=ROOT, env=env,
    ))
    crates = sorted(
        (crate for crate in metadata["packages"] if crate["source"] is not None),
        key=lambda item: item["name"],
    )
    # Vendor shared-library dependencies are supplied by MinUI on the device.
    # Keep the Windows linker invocation short and remove host checkout paths.
    env["CARGO_ENCODED_RUSTFLAGS"] = "\x1f".join(
        [
            "-C", "target-cpu=cortex-a7",
            "-C", "codegen-units=1",
            "-C", "link-arg=-Wl,--allow-shlib-undefined",
            f"--remap-path-prefix={ROOT}=/minpoke",
            *(f"--remap-path-prefix={Path(c['manifest_path']).parent}=/cargo/{c['name']}-{c['version']}"
              for c in crates),
        ]
    )
    invoke(["cargo", "build", "--locked", "--release", "--target", TARGET], env)

    sysroot = Path(
        subprocess.check_output(["rustc", "--print", "sysroot"], cwd=ROOT, text=True).strip()
    )
    rust_notices = sysroot / "share/doc/rust"
    files = {
        "launch.sh": ROOT / "pak/launch.sh",
        "minpoke": ROOT / "target" / TARGET / "release/minpoke",
        "LICENSE": ROOT / "LICENSE",
        "SOURCE.txt": ROOT / "pak/SOURCE.txt",
        "licenses/Rust-COPYRIGHT": rust_notices / "COPYRIGHT",
        "licenses/Rust-LICENSE-APACHE": rust_notices / "LICENSE-APACHE",
        "licenses/Rust-LICENSE-MIT": rust_notices / "LICENSE-MIT",
        "licenses/Zig-LICENSE": zig / "LICENSE",
        "licenses/Zig-glibc-LICENSES": zig / "lib/libc/glibc/LICENSES",
    }
    for filename in ("manifest.json", "pokemon.json", "details.json", "POKEAPI-LICENSE.md"):
        name = f"data/firered/{filename}"
        files[name] = ROOT / name
    for crate in crates:
        source = Path(crate["manifest_path"]).parent
        notices = sorted(source.glob("LICENSE*"))
        if not notices:
            raise SystemExit(f"Missing notices for {crate['name']}")
        for notice in notices:
            files[f"licenses/{crate['name']}-{crate['version']}/{notice.name}"] = notice
    zip_path = DIST / "MinPoke-miyoomini.zip"
    DIST.mkdir(exist_ok=True)
    with ZipFile(zip_path, "w", compression=ZIP_STORED) as output:
        for name, source in files.items():
            payload = source.read_bytes()
            if name != "minpoke":
                payload = payload.replace(b"\r\n", b"\n")
            installed = DIST / PAK / name
            installed.parent.mkdir(parents=True, exist_ok=True)
            installed.write_bytes(payload)
            mode = 0o755 if name in ("launch.sh", "minpoke") else 0o644
            info = ZipInfo((PAK / name).as_posix())
            info.create_system = 3
            info.external_attr = (0o100000 | mode) << 16
            output.writestr(info, payload)
    print(f"{zip_path}\nSHA-256: {hashlib.sha256(zip_path.read_bytes()).hexdigest()}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("check", "desktop", "desktop-build", "pak"))
    parser.add_argument("--560p", action="store_true", dest="large")
    parser.add_argument("--pack", default="firered")
    parser.add_argument("--data-root", type=Path, default=ROOT / "data")
    args = parser.parse_args()
    if sys.platform != "win32" or os.environ.get("PROCESSOR_ARCHITECTURE") != "AMD64":
        parser.error("this build script requires x64 Windows and the MSVC Rust host")
    if args.large and args.command != "desktop":
        parser.error("--560p is available with the desktop command")
    WORK.mkdir(exist_ok=True)
    env = dict(os.environ, CARGO_TARGET_DIR=str(ROOT / "target"))
    if args.command == "pak":
        package(env)
    else:
        desktop(env, args.command, args.large, args.pack, args.data_root)


if __name__ == "__main__":
    main()
