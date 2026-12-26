#!/usr/bin/env python3
"""Find MAME-compatible ROM dumps by checksum and place them in a MAME rompath.

usage: python3 install_roms.py <file-or-folder> <rompath>

Reads .zip files (also nested) and loose files. Matches on CRC32 + SHA1, so the
original file names don't matter. Works on macOS, Windows and Linux.
"""
import hashlib, io, sys, zipfile, zlib
from pathlib import Path

# (crc32, sha1) -> [(machine, file name MAME expects)], from `mame -listroms`
ROMS = {
    ("9dbc93b7", "bd9219772773f51e5ad7872daa1eaf03ec23f2c5"): [
        ("s550", "s-550_2-0-0.ic3"), ("s550", "s-550_2-0-0.ic6")],
    ("1b74b694", "11ce4b47abe48116eb34d575e3da46387240c2b1"): [
        ("s220", "roland_s-220_v1.04_ic25.bin")],
    ("39a94481", "8c6e84d3298f44512d36fe57b80c8f6ea050197c"): [
        ("mks100", "roland_mks-100_v1.04_ic26.bin")],
}
MAX_SIZE = 4 * 1024 * 1024  # anything larger is not one of these ROMs


def files_in(name, data, depth=0):
    if depth < 3 and zipfile.is_zipfile(io.BytesIO(data)):
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for info in z.infolist():
                if not info.is_dir() and info.file_size <= MAX_SIZE:
                    yield from files_in(f"{name} > {info.filename}", z.read(info), depth + 1)
    else:
        yield name, data


def main(src, rompath):
    src, found = Path(src), set()
    paths = [src] if src.is_file() else sorted(p for p in src.rglob("*") if p.is_file())
    for path in paths:
        if path.stat().st_size > MAX_SIZE:
            continue
        for name, data in files_in(path.name, path.read_bytes()):
            crc, sha1 = f"{zlib.crc32(data):08x}", hashlib.sha1(data).hexdigest()
            targets = ROMS.get((crc, sha1), [])
            print(f"{'match   ' if targets else 'no match'}  {crc}  {len(data):>7}  {name}")
            for machine, rom in targets:
                out = Path(rompath) / machine / rom
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(data)
                found.add((machine, rom))
    for machine, rom in sorted({t for ts in ROMS.values() for t in ts}):
        print(f"{'OK     ' if (machine, rom) in found else 'missing'}  {machine}/{rom}")
    return 0 if found else 1


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(*sys.argv[1:]))
