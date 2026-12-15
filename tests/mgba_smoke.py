"""Exercise the actual 240×160 ROM in desktop mGBA's libretro core.

Use a 64-bit core DLL/SO of the same architecture as Python. No GBA BIOS or
commercial ROM is needed. Screenshots come from the core's video callback.
"""

import argparse
import ctypes as c
from pathlib import Path
import re
import struct
import sys
import tempfile
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from compile_guide import write_font

KEYS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 -.'♀♂"
BUTTONS = dict(zip(("B", "Select", "Start", "Up", "Down", "Left", "Right", "A", "L", "R"),
                   (0, 2, 3, 4, 5, 6, 7, 8, 10, 11)))


class Game(c.Structure):
    _fields_ = [("path", c.c_char_p), ("data", c.c_void_p), ("size", c.c_size_t),
                ("meta", c.c_char_p)]


class System(c.Structure):
    _fields_ = [("name", c.c_char_p), ("version", c.c_char_p), ("extensions", c.c_char_p),
                ("need_fullpath", c.c_bool), ("block_extract", c.c_bool)]


class Emulator:
    def __init__(self, core, path):
        self.dll = c.CDLL(str(core.resolve()))
        self.buttons = 0
        self.pixels = None
        self.format = 0
        self.transitions = []
        self.callbacks = []
        for name, result, arguments, handler in (
            ("environment", c.c_bool, (c.c_uint, c.c_void_p), self.environment),
            ("video_refresh", None, (c.c_void_p, c.c_uint, c.c_uint, c.c_size_t), self.video),
            ("audio_sample", None, (c.c_int16, c.c_int16), lambda *_: None),
            ("audio_sample_batch", c.c_size_t, (c.c_void_p, c.c_size_t), lambda _, count: count),
            ("input_poll", None, (), lambda: None),
            ("input_state", c.c_int16, (c.c_uint, c.c_uint, c.c_uint, c.c_uint), self.input),
        ):
            callback = c.CFUNCTYPE(result, *arguments)(handler)
            self.callbacks.append(callback)
            getattr(self.dll, "retro_set_" + name)(callback)
        self.dll.retro_init()
        self.dll.retro_load_game.argtypes = [c.POINTER(Game)]
        self.dll.retro_load_game.restype = c.c_bool
        system = System()
        self.dll.retro_get_system_info(c.byref(system))
        self.version = f"{system.name.decode()} {system.version.decode()}"
        assert system.name.lower() == b"mgba", self.version
        self.data = c.create_string_buffer(path.read_bytes())
        self.game = Game(str(path.resolve()).encode(), c.cast(self.data, c.c_void_p),
                         c.sizeof(self.data) - 1, None)
        assert self.dll.retro_load_game(c.byref(self.game)), "mGBA did not load the ROM"

    def environment(self, command, data):
        if command == 10:  # RETRO_ENVIRONMENT_SET_PIXEL_FORMAT
            self.format = c.cast(data, c.POINTER(c.c_int))[0]
            return self.format in (0, 1, 2)
        if command in (3, 51):  # Frame duplication, joypad bitmask support
            if data and command == 3:
                c.cast(data, c.POINTER(c.c_bool))[0] = True
            return True
        return False

    def video(self, data, width, height, pitch):
        if not data or (width, height) != (240, 160):
            return
        blob = c.string_at(data, pitch * height)
        byte_width = width * (4 if self.format == 1 else 2)
        self.pixels = b"".join(blob[i * pitch:i * pitch + byte_width] for i in range(height))

    def input(self, port, device, _index, button):
        if port or (device & 255) != 1:
            return 0
        return self.buttons if button == 256 else (self.buttons >> button) & 1

    def frames(self, count):
        for _ in range(count):
            self.dll.retro_run()

    def key(self, key, hold=4):
        before = self.pixels
        self.buttons = 1 << BUTTONS[key]
        first = None
        for i in range(hold):
            self.frames(1)
            if first is None and self.pixels != before:
                first = i + 1
        self.buttons = 0
        self.frames(4)
        if first:
            self.transitions.append(first)

    def rgb(self):
        assert self.pixels is not None, "No native 240×160 video callback"
        if self.format == 1:
            return bytes(channel for blue, green, red, _ in struct.iter_unpack("BBBB", self.pixels)
                         for channel in (red, green, blue))
        rgb = bytearray()
        for (pixel,) in struct.iter_unpack("<H", self.pixels):
            if self.format == 2:
                red, green, blue = (pixel >> 11) * 255 // 31, ((pixel >> 5) & 63) * 255 // 63, (pixel & 31) * 255 // 31
            else:
                red, green, blue = ((pixel >> 10) & 31) * 255 // 31, ((pixel >> 5) & 31) * 255 // 31, (pixel & 31) * 255 // 31
            rgb.extend((red, green, blue))
        return bytes(rgb)

    def save_state(self):
        self.dll.retro_serialize_size.restype = c.c_size_t
        size = self.dll.retro_serialize_size()
        assert 0 < size < 16 * 1024 * 1024, f"Unexpected mGBA state size: {size}"
        state = c.create_string_buffer(size)
        self.dll.retro_serialize.argtypes = [c.c_void_p, c.c_size_t]
        self.dll.retro_serialize.restype = c.c_bool
        assert self.dll.retro_serialize(state, size), "mGBA could not serialize state"
        return state

    def restore_state(self, state):
        self.dll.retro_unserialize.argtypes = [c.c_void_p, c.c_size_t]
        self.dll.retro_unserialize.restype = c.c_bool
        assert self.dll.retro_unserialize(state, c.sizeof(state)), "mGBA could not restore state"
        self.frames(4)

    def close(self):
        self.dll.retro_unload_game()
        self.dll.retro_deinit()


def font_dictionary():
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "font.hpp"
        write_font(path)
        rows = re.findall(r"\{([\d, ]+)\}", path.read_text())
    symbols = [chr(i) for i in range(32, 127)] + list("♀♂é")
    result = {}
    for symbol, row in zip(symbols, rows):
        result.setdefault(tuple(map(int, row.split(","))), symbol)
    result[(14, 17, 1, 6, 4, 0, 4)] = "?"
    return result


def screen_text(rgb, font):
    lines = []
    for row in range(20):
        line = []
        for column in range(30):
            pattern = []
            for y in range(row * 8, row * 8 + 7):
                offset = (y * 240 + column * 8) * 3
                background = rgb[offset:offset + 3]
                bits = 0
                for x in range(1, 6):
                    bits = 2 * bits + (rgb[offset + x * 3:offset + x * 3 + 3] != background)
                pattern.append(bits)
            line.append(font.get(tuple(pattern), "�"))
        lines.append("".join(line))
    return "\n".join(lines)


def png(path, rgb):
    def chunk(kind, contents):
        return (struct.pack(">I", len(contents)) + kind + contents +
                struct.pack(">I", zlib.crc32(kind + contents)))

    raster = b"".join(b"\0" + rgb[i:i + 720] for i in range(0, len(rgb), 720))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" +
                     chunk(b"IHDR", struct.pack(">IIBBBBB", 240, 160, 8, 2, 0, 0, 0)) +
                     chunk(b"IDAT", zlib.compress(raster)) + chunk(b"IEND", b""))


def run(core, rom, output, multi_game=False):
    emu = Emulator(core, rom)
    font = font_dictionary()
    output.mkdir(parents=True, exist_ok=True)
    captures = set()

    def check(expected, name=None):
        rgb = emu.rgb()
        content = screen_text(rgb, font)
        if name:
            png(output / (name + ".png"), rgb)
            captures.add(name)
        assert expected in content, f"{expected!r} missing from\n{content}"
        return rgb

    def press(*buttons):
        for button in buttons:
            emu.key(button)

    def query(text, shot=None):
        press("Start", "L")
        cursor = 0
        for char in text:
            target = KEYS.index(char)
            right = (target - cursor) % len(KEYS)
            left = (cursor - target) % len(KEYS)
            press(*(["Right"] * right if right <= left else ["Left"] * left))
            press("A")
            cursor = target
        if shot:
            check(text, shot)
        press("Start")

    def obtain(move, *expected, shot=None):
        """Open Where to Obtain for a move, starting from any page."""
        press(*["B"] * 8, *["Up"] * 5, "Down", "Down", "A")
        query(move)
        press("A", "Left")
        check("Where to Obtain", shot)
        for text in expected:
            check(text)

    emu.frames(100)
    home = check("MinPoke", "01-home")
    check("Pok" + chr(233) + "dex")
    press("A", "L", "R", "R")
    check("#023 Ekans")
    press("Select", "Down", "A")
    check("Normal")
    press("Select", "Up", "A")
    emu.key("Left", hold=45)
    check("National")
    query("386", "02-controller-search")
    check("#386 Deoxys")
    press("A")
    deoxys = check("Attack Forme", "03-pokedex-stats")
    state = emu.save_state()
    press("B")
    check("Find: 386")
    emu.restore_state(state)
    assert check("Attack Forme") == deoxys
    press("B")
    check("Find: 386")
    query("NIDORAN♀")
    check("#029 Nidoran♀")
    query("CHARIZARD")
    press("A", "Left", "Left")
    check("Defense", "04-pokemon-defense")
    check("4x")
    press("B")
    query("EEVEE")
    press("A", "Right", "Right")
    check("Evolution", "05-eevee-evolution")
    press("Down", "Down", "Down")
    check("Unavailable: No day/night")
    press("R")
    assert "Eevee" not in screen_text(emu.rgb(), font).splitlines()[1]
    press("B")
    check("#133 Eevee")
    query("MEW")
    press("A", "Right")
    check("Learnset")
    emu.key("Down", hold=55)
    check("Start: change learn method")
    press("Start", "Start")
    check("TM/HM", "06-learnset")
    press("A")
    check("PP")
    press("B", "B", "B", "Down", "A")
    check("Offense")
    press("A", "Right", "R")
    check("Defense", "07-type-chart")
    press("B", "Down", "A")
    press("Right")
    check("Sort Moves", "16-move-sort")
    press("Down", "Down", "A")
    check("TM01 Focus Punch", "17-tm-only")
    check("1/50")
    query("SHADOW BALL")
    check("TM30 Shadow Ball")
    press("A")
    check("Physical", "08-move-details")
    check("TM30")
    press("B", "Right", "Down", "A")
    check("No matches")
    query("SURF")
    assert "HM03" not in screen_text(emu.rgb(), font)
    press("A")
    check("HM03", "15-hm-number")
    press("B", "Start", "L", "Start")
    check("Cut", "18-hm-only")
    check("1/8")
    press("Right", "Up", "Up", "Up", "A")
    query("SHADOW BALL")
    press("A")
    press("Right", "R")
    check("Known compatible", "09-move-learners")
    press("A", "B", "B", "B", "Down", "A")
    query("ROUTE 1")
    press("A")
    check("Route 1", "10-location-methods")
    press("A")
    check("Pidgey", "11-location-encounters")
    press("A")
    check("Encounter", "12-encounter-links")
    press("A", "B", "Down", "A", "B", "B", "B", "B")
    query("MOUNT EMBER")
    for _ in range(6):
        if "team rocket" in screen_text(emu.rgb(), font).lower():
            break
        press("Down")
    press("A")
    check("team rocket", "14-long-location")
    press("B", "B", "Up", "Up", "Up", "A", "Left")
    query("SANDSHREW")
    press("A", "Left")
    check("LeafGreen exclusive", "13-missing-availability")
    press("B")
    query("152")
    check("#152 Chikorita")
    press("A")
    check("Overview")
    press("Left")
    check("No verified locations")
    obtain("GIGA DRAIN", "Celadon Gym", "Gym reward / One time only", "TM19", "Defeat Erika.",
           shot="38-obtain-gym")
    press("A")
    check("Celadon City", "39-obtain-area")
    press("B")
    check("Defeat Erika.")
    obtain("ROAR", "Ground item / One time only")
    press("Down")
    check("1000 Pok" + chr(233) + "dollars", "40-obtain-shop")
    obtain("THUNDERBOLT", "4000 coins", shot="41-obtain-coins")
    obtain("SURF", "HM03", "Safari Zone secret house", shot="42-obtain-hm")
    obtain("MIMIC", "Move tutor / One time only", "Costs one Poke Doll.", shot="43-obtain-tutor")
    obtain("DIVE", "HM08 cannot be obtained", shot="44-obtain-unavailable")
    obtain("TACKLE", "No TM, HM or move tutor", "Level-up", shot="45-obtain-level-up")
    press("A")
    check("Known compatible")
    print(f"{emu.version}: {len(emu.transitions)} visible transitions, "
          f"{min(emu.transitions)}–{max(emu.transitions)} frames after input")
    emu.close()

    emu = Emulator(core, rom)
    emu.frames(100)
    assert check("MinPoke") == home, "Fresh launch did not restore the same home frame"
    if multi_game:
        press("R", "A")
        check("Switch Game", "19-gen-iii-selector")
        check("Gen 3")
        editions = (
            ("LeafGreen", "Kanto", "Defense Forme"), ("Ruby", "Hoenn", "Normal Forme"),
            ("Sapphire", "Hoenn", "Normal Forme"), ("Emerald", "Hoenn", "Speed Forme"),
        )
        for index, (edition, dex, form) in enumerate(editions, 20):
            press("Down", "A")
            check(edition + " field guide")
            press("A")
            check(dex)
            check("Bulbasaur" if dex == "Kanto" else "Treecko")
            press("Left")
            query("386")
            press("A")
            check(form, f"{index}-{edition.lower()}-deoxys")
            press("Left")
            check("Birth Island" if edition in {"LeafGreen", "Emerald"} else "Trade from an event game")
            if edition == "Ruby":
                obtain("WATERFALL", "Cave of Origin B3F", shot="46-ruby-waterfall")
            if edition == "Emerald":
                obtain("WATERFALL", "Talk to Wallace", shot="47-emerald-waterfall")
                obtain("SOFT-BOILED", "Repeatable", "16 Battle Points", shot="48-emerald-frontier")
                press("B")
            press("B", "B", "R", "A")
        check("Gen 1")
        for index, edition in enumerate(("Red", "Blue", "Yellow"), 33):
            press("L" if index == 33 else "Down", "A")
            check(edition + " field guide")
            press("A")
            query("081")
            press("A")
            check("Special", f"{index}-{edition.lower()}-magnemite")
            check("270")
            assert "Steel" not in screen_text(emu.rgb(), font)
            press("B")
            query("025")
            press("A", "Right", "Start")
            check("Thunderbolt" if edition == "Yellow" else "Swift", f"{index}-{edition.lower()}-levels")
            press("Start", "Start")
            check("All")
            press("Right")
            check("Thunder Stone")
            if edition == "Yellow":
                check("Starter", "36-yellow-starter")
                check("refuses")
            press("B")
            query("023")
            press("A", "Left")
            if edition == "Red":
                press("A")
                check("/256 slots", "37-red-slots")
                press("B")
            else:
                check("Trade from another edition")
            if edition == "Yellow":
                obtain("ICE BEAM", "Fresh Water.", shot="49-yellow-drink")
                press("B")
            press("B", "B", "R", "A")
        check("Gen 2")
        for index, edition in enumerate(("Gold", "Silver", "Crystal"), 24):
            press("Down", "A")
            check(edition + " field guide")
            press("A", "A")
            check("#001 Chikorita", f"{index}-{edition.lower()}-stats")
            press("B", "Left")
            check("National (Old)")
            query("081")
            press("A")
            check("Steel")
            press("Left", "A")
            check("Land", f"{index}-{edition.lower()}-location")
            press("B", "B", "B", "R", "A")
        press("A", "A", "Left")
        query("150")
        press("A", "Right", "Start", "Start", "Start")
        check("Goldenrod", "27-crystal-tutor")
        check("Ice Beam")
        press("B")
        query("EEVEE")
        press("A", "Right", "Right", "Down", "Down", "Down")
        check("morning/day", "28-eevee-day")
        press("Down")
        check("night", "29-eevee-night")
        press("B", "B", "Down", "Down", "Down", "A")
        query("ROUTE 32")
        press("A")
        check("Land night", "30-route-32")
        check("Swarm")
        press("R")
        check("Headbutt rare", "31-headbutt")
        press("B", "B", "Up", "A")
        query("CURSE")
        press("A")
        check("???", "32-curse")
        check("Status")
        obtain("FLAMETHROWER", "Goldenrod City", "4000 coins", shot="50-crystal-tutor-source")
        obtain("RETURN", "Once per week", shot="51-crystal-weekly")
        press("B", "B", "R", "A", "Down", "A")
        assert check("FireRed field guide") == home, "Switching back did not reset the FireRed home frame"
    emu.close()
    print(f"Repeated boot, save-state restore and {len(captures)} native screenshots passed: {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core", type=Path, required=True)
    parser.add_argument("--rom", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--multi-game", action="store_true", help="Exercise all eleven English editions")
    args = parser.parse_args()
    run(args.core, args.rom, args.output, args.multi_game)


if __name__ == "__main__":
    main()
