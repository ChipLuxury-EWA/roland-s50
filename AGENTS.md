# Guide for AI agents

## Project
Make the Roland S-50 sampler (1986/87) easy to maintain and extend: reverse engineer its OS and build a MIDI bridge / MCP server so agents can read and edit it.

**State:** specification phase. No bridge code yet. Nothing has been tested over MIDI on real hardware.

## Read in this order
1. `README.md`: status checklist
2. `docs/spec.md`: plan, architecture, open items
3. `docs/sysex_map.md`: SysEx address map (from the Owner's Manual)
4. `docs/reverse-engineering.md`: what was found in the OS code, with addresses
5. `LINKS.md`: official and community sources

## Files you need to bring yourself
Not in this repo: the boot ROM (IC64/IC65, MAME expects CRC32 9a911016) and the system disk image (`S50SU20.OUT`). See `LINKS.md`.

## Tools
- **Ghidra** (processor `MCS96:LE:16:default`, raw binary loader). The B1 block loads at 0x4000. Scripts in `scripts/ghidra/`; the headless command is in `docs/reverse-engineering.md`.
- **MAME** driver `s50` (marked not working, no sound). With the ROM files in `roms/s50/` as `s-50.ic64` and `s-50.ic65`:
  `mame -rompath roms s50 -flop1 /full/path/S50SU20.OUT -autoboot_script scripts/snap.lua`

## Rules
- Never commit Roland firmware, disk images, manuals, or code or disassembly extracted from them.
- Mark findings as confirmed or hypothesis. Do not present untested behavior as working.
- Ask the owner of the sampler before sending anything that writes to it (DT1, WSD, parameter initialize).
- Keep secrets, personal details and local paths out of the repo.
