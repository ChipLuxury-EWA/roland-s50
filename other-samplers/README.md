# Other Roland samplers in MAME

Requested by the community. This folder is separate from the S-50 work: nothing here is used by the S-50 docs or scripts, and the maintainer does not own these samplers.

**Status (MAME 0.289, macOS):** the firmware of all three starts. None is usable as an instrument yet.
- S-550: asks for a system disk, then loads System Utility 1.13 and shows its title screen. After about 30 emulated seconds the CPU is running code loaded from the disk, but the picture stays on the title screen (watched for 150 seconds). Cause unknown. Newer MAME source has driver improvements we have not tried.
- S-220 and MKS-100: the firmware writes `Illegal QD` to the LCD (no Quick Disk). Checked by reading the LCD memory with a blank stand-in for `hd44780_a00.bin`, so the picture itself was not checked.

| Sampler | MAME machine | What to expect |
|---|---|---|
| S-550 | `s550` | Close relative of the S-50: same CPU (Intel 8095) and same MAME driver. Marked not working. No sound in MAME 0.289; sound was added to the source in December 2026, after that release. |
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

Got one of these running, or own the hardware? Please open an issue with your MAME version and what you saw.
