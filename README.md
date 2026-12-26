# Roland S-50: notes, reverse engineering and an AI/MIDI bridge (WIP)

A community effort to keep the vintage Roland S-50 sampler (1986/87) easy to maintain and extend, with everything organized in one place.

![S-50 system booting in MAME](images/boot.png)
![PLAY screen](images/play.png)

*Both screenshots: the S-50 system running in MAME on a computer.*

## Status
- [x] Main CPU identified (Intel 8095, MCS-96); Ghidra headless setup
- [x] OS boots to the PLAY screen in MAME
- [x] SysEx parser located in the OS; address map written from the Owner's Manual
- [x] Floppy drive replaced with a USB floppy emulator (FlashFloppy)
- [ ] First MIDI round-trip (RQ1/DT1) on real hardware
- [ ] MIDI bridge + MCP server, so AI agents can read and edit patches and tones
- [ ] Sample transfer; optionally a modified OS

## Contents
- [Specification / plan](docs/spec.md)
- [Reverse engineering notes](docs/reverse-engineering.md)
- [SysEx parameter map](docs/sysex_map.md)
- [Links, including Roland's official downloads](LINKS.md)
- [Scripts](scripts/) (Ghidra, MAME)
- [Other samplers in MAME: S-550, S-220, MKS-100](other-samplers/) (separate from the S-50 work)

## Get involved
Working with an AI agent? Point it at [AGENTS.md](AGENTS.md).

Ideas, corrections and test reports from S-50 owners are very welcome: open an issue.

## Disclaimer
This is an unofficial, non-commercial hobby project. It is not affiliated with or endorsed by Roland Corporation. "Roland" and "S-50" are trademarks of Roland Corporation. This repository does not include Roland's firmware, system disks or manuals; see [LINKS.md](LINKS.md) for Roland's official downloads and community sites. Use everything here at your own risk.

If you want anything here removed, please open an issue and it will be taken down.
