# Other Roland samplers in MAME

Requested by the community. This folder is separate from the S-50 work: nothing here is used by the S-50 docs or scripts, and the maintainer does not own these samplers.

**Status (tested on macOS):**
- **S-550, MAME built from current source (commit `ca63af3`, December 26, 2026):** System Utility 1.13 boots to the PLAY screen, and front panel buttons change pages. Sound not tested.
- **S-550, MAME 0.289 release:** loads the same disk but stays on the title screen. Use a newer version.
- **S-220 and MKS-100 (0.289):** the firmware starts and writes `Illegal QD` to the LCD (no Quick Disk). Checked by reading the LCD memory with a blank stand-in for `hd44780_a00.bin`, so the picture itself was not checked.

| Sampler | MAME machine | What to expect |
|---|---|---|
| S-550 | `s550` | Close relative of the S-50: same CPU (Intel 8095) and same MAME driver. Usable screens and buttons in current source; still marked not working there. The 0.289 release is too old. |
| S-220 | `s220` | Different hardware (8032 CPU, Quick Disk). MAME has only a skeleton driver: front panel buttons are not connected and there is no sound. |
| MKS-100 | `mks100` | Rack version of the S-10. Same skeleton driver and limits as the S-220. |

## Files you need to bring yourself
None of these are in this repo, and please don't add them.

| Machine | File name in MAME | CRC32 |
|---|---|---|
| `s550` | `s-550_2-0-0.ic3` and `s-550_2-0-0.ic6` (identical) | `9dbc93b7` |
| `s220` | `roland_s-220_v1.04_ic25.bin` | `1b74b694` |
| `mks100` | `roland_mks-100_v1.04_ic26.bin` | `39a94481` |
| `s220`, `mks100` | `hd44780_a00.bin` (LCD character ROM, not a Roland file) | `e459877c` |

- Firmware dumps: [llamamusic](https://llamamusic.com/docs/synth_binaries/synth_binaries.html). For the S-550, MAME expects v2.0.0. The page also has v2.02, which MAME does not list.
- S-550 system disk: [S-550 System Utility 1.13 from Roland](https://www.roland.com/us/support/by_product/all/general_apps_tools/06f1701a-5b2a-436b-825f-d2228896fb18/). Roland's license terms apply.
  `python3 get_s550_disk.py path/to/disks` downloads it straight from Roland after you accept the license. The disk image itself is not in this repo because the license does not allow redistribution.

## Setup
Use a ROM folder of its own, apart from the S-50 one. Put the downloaded zips in one folder, then:

```
python3 install_roms.py path/to/downloads path/to/roms
mame -rompath path/to/roms -verifyroms s550
mame -rompath path/to/roms s550 -flop1 /full/path/to/system-disk.OUT
```

The script recognizes the ROMs by checksum and gives them the names MAME expects.

## Building a small MAME from source
Needed for the S-550 until a release newer than 0.289 is out. This builds only the Roland samplers, not all of MAME. See the [MAME build docs](https://docs.mamedev.org/initialsetup/compilingmame.html) for your OS.

```
git clone --depth 1 https://github.com/mamedev/mame.git
cd mame
make SUBTARGET=roland SOURCES=src/mame/roland/roland_s50.cpp,src/mame/roland/roland_s10.cpp REGENIE=1
```

The result is a program called `roland`; use it in place of `mame` in the commands above. On macOS with Homebrew: `brew install sdl3 pkgconf` first, and add `USE_LIBSDL=1` to the `make` line. (We built with `USE_LIBSDL=1 NOWERROR=1` and a small stand-in for `pkgconf`; the `pkgconf` route itself is untested.)

Got one of these running, or own the hardware? Please open an issue with your MAME version and what you saw.
