# Reverse engineering notes

Working notes. Nothing here has been verified on real hardware over MIDI yet.

## Hardware facts (from service notes p.2 parts list, p.5 circuit description)
- **Main CPU: Intel 8095 (IC68)**, MCS-96 family, 16-bit data bus. Not 8096.
- Panel/FIP CPU: NEC µPD7538A-013 (IC1, panel board), 4-bit, mask ROM (not dumped anywhere).
- FDC: WD1770 (or WD1772-02). VDP: TMS3556 (RGB/composite video out). Wave gate array: RF5C36 (IC15).
  Keyboard assigner gate array MB63H149. DAC MD6209 (IC14).
- Wave memory: 24× 256Kbit DRAM (IC16–39). System RAM: SRAM IC62/63.
- Boot EPROM 27128 (16KB). The ROM only holds init + loader; **the OS loads from floppy**,
  so "firmware upgrade" = modifying `S50SU20.OUT`, not burning ROM.
- Service notes TOC: CPU board p.10–13, IC data p.21–22, MIDI p.23–24, software version ID p.9.

## Disk layout findings (2026-12-18)
- 0x0000: text header (versions: SYS 2.02 08 JUN/87, MT25 ROM 1.20 01 SEP/86; ROT3-encoded credits at 0x120).
- 0x0200 and 0x0800: `F9 FF FF` = FAT12 720K media bytes (FAT1 sector 1, FAT2 sector 4), rest empty.
- Each cylinder (0x4800 bytes) = 16KB data + 2KB zeros. OS candidates: B1 0x2400, B2 0x6C00, B3 0xB400 (16KB each),
  then 0xFC00 "Strings" (5 sectors), 0x10C00 (6 sectors), samples/patch data from 0x11E00 (names "C.Bass-L", "Cello-L"...).
- MAME s50 memory map: 0000-3FFF ROM, 4000-7FFF common SRAM (=bank 0), 8000-BFFF SRAM bank (4×16KB, bank = bits 6-7 of write to C000), C000-FFFF I/O (FDC C800, VDP D200, panel D800, RF5C36 wave).
- Load hypothesis (relative-call heuristic, NOT confirmed): B1 → 0x4000 (common; its calls go in-block + ROM 0x04xx jump table),
  B2 and B3 → 0x8000 overlays (banks); B3 calls ROM 0x0000-0x3FFF heavily. Confirm via Ghidra disassembly.
- Use Ghidra headless (`<ghidra>/support/analyzeHeadless`, processor `MCS96:LE:16:default`).

## Boot ROM
- Self-dump (preferred): built-in ROM monitor. Hold `0` at power-on, then talk over MIDI (uppercase, no echo):
  `R aaaa cccc` dump, `W` write, `I` fill, `G aaaa wwww` jump, `M` version. Monitor main loop 013F, CPU reset 2080.
  Source: homepages.uni-regensburg.de/~hep09515/keyboards/s-50/s-50rom-monitor.html
  This monitor is also a ready-made channel for Claude ↔ S-50 over MIDI.


## Ghidra results
- Headless works: `analyzeHeadless <proj> <name> -import <bin> -processor MCS96:LE:16:default -loader BinaryLoader -loader-baseAddr <base> -noanalysis -scriptPath scripts/ghidra -postScript Dump.java` (env `JAVA_HOME`, `OUTF`). Scripts: `scripts/ghidra/` (Dump.java = full listing, S50Stats.java = stats).
- **B1 → 0x4000 CONFIRMED.** Starts with `LJMP 0x4243` (init at 0x4243). All 62 calls out of the block go to a **ROM API jump table at 0x0400–0x056E** (LJMP entries 3 bytes apart; 0x051A is the most used). It does bank switching via `STB R72,0xC000` (init: R72=0x40 → bank 1, then zeroes 0x8000–0xBFFF, so bank 1 = RAM workspace).  Listing: 1252 instructions; flow-only, data areas not yet split.
- B3 → 0x8000 likely: it calls the same ROM table entries (0x04ED–0x04F6) plus other ROM addresses. The overlay may be loaded from disk on demand, since bank 1 is cleared at init and no write of 0x80/0xC0 to C000 was seen. B3 has no clean entry at offset 0; seed points still to find.
- B2 = data: menu/screen strings (16-byte records ending in 0xFE), no code.
- Strings are reached by index, not by direct pointer, so pointer counting won't confirm bases.


## MIDI findings (B1 at 0x4000)
- RAM vector table at 0x4003+ (`PUSHF; LJMP`, 4 bytes each). Most entries go to the stub 0x4150. The real handlers are **0x41A0, 0x4627 (serial = MIDI), 0x438A (keyboard)**. Seeds for these are in Dump.java's `SEEDS` env var.
- MIDI uses the 8095's built-in serial port. Init at 0x4265: `SP_CON=0x09` (mode 1, receive on).
- **Serial ISR (0x463F onward):** reads SP_STAT. On TI it sends the next TX byte; on RI it reads SBUF:
  - 0xFF (System Reset) → if R74.0 is clear, jumps through the saved return address (reset path).
  - 0xF8–0xFE (real-time messages) are dropped.
  - Everything else goes into the RX ring.
- Ring buffers (bank-1 RAM, cleared at init):
  - **TX** 0x86F4–0x87F3: write pointer RWA2 (0xA2), read pointer RWA0 (0xA0), busy flag R40.0. Enqueue routine ends at 0x45E3 (store at 0x45C3, kick-start at 0x45D6).
  - **RX** 0x87F4–0x8DF3: write pointer RWA6 (0xA6). The reader (likely RWA4) is in code not disassembled yet; it holds the MIDI parser.
  - **Keyboard events** 0x8DF4–0x8EF3: write pointer RWAA. ISR 0x438A reads the assigner at 0xC2F8/0xC2FA and stores note = key+0x24, velocity 0–127.


## SysEx parser (B1)
- The **RX reader is at 0x7A50–0x7A84**. It peeks [RWA4], skips non-SysEx bytes, advances the pointer, and sets carry when it's inside a SysEx message.
- **SysEx state machine:** 0x7A85 (per byte) and 0x7ABC (on 0xF0 it sets RBA=7, RBB=0). Header checks go through the jump table at 0x7B06:
  - 0x7AD9: byte must be **0x41** (Roland).
  - 0x7AE0: device ID compared with a RAM variable (the unit ID setting).
  - 0x7AE9: model ID must be **0x18**.
  - 0x7AF0: the command byte is stored at 0x86F2, the checksum at 0x86F3 is reset, and the message start is saved at 0x86EC.
  - Data bytes are added into the checksum at 0x86F3. On 0xF7, the end pointer is saved at 0x86EE.
- **Command dispatch at 0x775B:** needs bit 0 of 0xAD61 set (the "Exclusive on" setting) and the 7-bit checksum to equal 0. Then:
  - 0x11 RQ1 → 0x7789
  - 0x12 DT1 → 0x7797
  - 0x40 WSD → 0x77ED
  - 0x41 RQD → 0x7801
  - The handshake path checks 0x42 DAT, 0x43 ACK, 0x45 EOD, 0x4E ERR, 0x4F RJC (0x7871, 0x79AB–0x7A1B).
- **Address decode at 0x7B39:** a 4-byte address is stored at 0x86E4 (the length at 0x86E8).
  - High word 0, low < 0x2400 → parameter RAM at 0x9A00+low. 0x2400–0x2403 are special; 0x2403 maps to 0xD2.
  - High words 1–8: the low 12 bits ×2 give the offset, and the bank comes from bits 12 and up (wave memory). High words 4 and 8 are limited to below 0x6000.
- Most of this matches Roland's standard SysEx protocol (DT1 and the WSD/DAT/ACK handshake). This is the ready-made path for a React/Node server to read and write parameters and samples over MIDI, without changing the OS at all.
- Next: confirm the device ID variable at 0x7AE0, map the parameter RAM at 0x9A00 (patch/tone layout), and write a test DT1/RQ1 from Node (`easymidi`/WebMIDI).


## Parameter map
- The full SysEx address map is in `sysex_map.md`, taken from the manual (S-50_OM.pdf pp.124–131, scanned; no OCR installed, so it was read as images).
- Addresses are 3 bytes of 7 bits; every parameter byte is sent as two nibbles. Blocks: Directory 00 00 00, Patch 00 08 00, Function 00 48 00, MIDI 00 4C 00, Tone 00 50 00, SW (remote panel) 01 10 00, Wave A 08 00 00, Wave B 28 00 00.
- Matches the code: the 0x2400 boundary at 0x7B39 is the start of the Function block.
- Map is complete, including patch offsets.
