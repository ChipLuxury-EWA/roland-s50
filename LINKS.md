# Roland S-50: web links

Links found during research. Single-page sources get a short summary (our own notes, not a copy).

## ROM / firmware

Third-party pages are not affiliated with this project; check what you download.

### Using the built in ROM monitor of the S-50
https://homepages.uni-regensburg.de/~hep09515/keyboards/s-50/s-50rom-monitor.html
- Hold `0` at power-on: enters ROM monitor. Video blank, panel display dim. Talk to it over MIDI as a terminal.
- No echo, uppercase only, params are 4 hex digits with no spaces.
- Commands: `/` back to main loop · `M` monitor version · `R addr count` dump memory · `W addr count` write bytes from terminal to memory
  · `I addr count byte` fill · `B` no-op · `G addr word` jump to addr with register $1E = word.
- Addresses: 2080 = CPU reset (`G20800000` restarts the sampler) · 02D4 = reset peripherals like power-on · 013F = monitor main loop.
- The author dumped the EPROM over MIDI with a modified system disk (no details or downloads given). Includes an Atari ST BASIC terminal program.

### llamamusic: Synth & Sampler Firmware
https://llamamusic.com/docs/synth_binaries/synth_binaries.html
- S-50 v1.21 EPROM (Main board IC64 + IC65, 27128, orig. NEC D27128D-2 / Intel P27128A-2), OneDrive download. Change Vpp before burning.
- S-550 v2.02 (IC3 + IC6). Version check: CRT + system disk 1.01–1.09, FUNCTION → P1 → SHIFT → 1 → ENTER.
- MAME expects the S-50 boot ROM with CRC32 9a911016; compare your copy.

### llamamusic: Backing up synth and sampler EPROMs
https://llamamusic.com/docs/synth_binaries/EPROM_how_to.html
- How-to for reading and burning EPROMs. Not read yet.

## General S-50 / S-550 resources
- System disks and boot disk instructions: https://llamamusic.com/s50s550/sinfo.html
- Roland Museum S-50 downloads: http://www.rolandmuseum.de/synth/html/S50/Roland_S50_downloads.php?l=d
- llamamusic S-50/S-550 updates archive (mentions a 2024 write-up on hidden test modes): https://llamamusic.com/s50s550/s50s550_updates_archive.html
- llamamusic S-550 DIY / ROM notes: https://llamamusic.com/s50s550/DIY_page.html#ROMS
- Wikipedia: https://en.wikipedia.org/wiki/Roland_S-50
- Vintage Synth Explorer: https://www.vintagesynth.com/roland/s-50
- Review (Music Technology magazine archive): https://www.muzines.co.uk/articles/roland-s-50-sampling-keyboard/1443

## Source code / tools
- MAME S-50 driver: https://github.com/mamedev/mame/blob/master/src/mame/roland/roland_s50.cpp
- MAME MCS-96 CPU core + disassembler: https://github.com/mamedev/mame/tree/master/src/devices/cpu/mcs96
- Ghidra MCS96 processor: https://github.com/NationalSecurityAgency/ghidra/tree/master/Ghidra/Processors/MCS96
- radare2 mcs96 plugin: https://github.com/radareorg/radare2/tree/master/libr/arch/p/mcs96
- rea: https://github.com/morluto/rea

## Official Roland downloads
- Owner's Manual (includes the MIDI implementation): http://cdn.roland.com/assets/media/pdf/S-50_OM.pdf
- S-50 System Utility v2.0 + SDISK (Roland's license terms apply): https://www.roland.com/us/support/by_product/all/general_apps_tools/40bb0b39-8958-4f54-8e79-21e6ee6b7b6b/
- Manual archive: https://www.roland.com/us/support/manual_archive/
