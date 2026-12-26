#!/usr/bin/env python3
"""Download the S-550 System Utility disk v1.13 directly from Roland.

usage: python3 get_s550_disk.py <output-folder>

You must accept Roland's license yourself; the script asks before downloading.
Works on macOS, Windows and Linux.
"""
import io, sys, urllib.request, zipfile
from pathlib import Path

PAGE = ("https://www.roland.com/us/support/by_product/all/general_apps_tools/"
        "06f1701a-5b2a-436b-825f-d2228896fb18/")
URL = "https://static.roland.com/assets/media/zip/s550v113.zip"
DISK_SIZE = 737280  # 720 KB floppy image


def main(folder):
    print(f"Read Roland's license agreement on this page:\n{PAGE}\n")
    if input('Type "agree" if you accept it and want to download: ').strip().lower() != "agree":
        sys.exit("Not downloaded.")
    with urllib.request.urlopen(URL, timeout=60) as r:
        data = r.read()
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        disks = [i for i in z.infolist() if i.file_size == DISK_SIZE]
        if len(disks) != 1:
            listing = [(i.filename, i.file_size) for i in z.infolist()]
            sys.exit(f"No single 720 KB disk image in the zip. Contents: {listing}")
        image, name = z.read(disks[0]), Path(disks[0].filename).name
    out = Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    (out / name).write_bytes(image)
    print(f"\nSaved {(out / name).resolve()}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
