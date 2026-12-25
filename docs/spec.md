# S-50 AI Bridge — specification (draft v0.1, 2026-12-18)

Status: **setup / specification phase. No code yet.** Items marked ❓ are open for the user to decide.

## 1. Goal
Let AI agents (Claude or any MCP client) talk to a Roland S-50 sampler over MIDI: read and edit
parameters, manage sounds, move samples, and control the panel. Delivered as an MCP server plus a skill,
built on one shared core library, so other S-50 owners can connect their own agents.

## 2. Users ❓
- Primary: the project owner (development and hardware testing).
- Secondary: S-50 owners connecting their own agents. ❓ Public release planned? It affects packaging and docs.

## 3. Scope
### 3.1 Phase 1: official protocol, OS unchanged
Everything runs through Roland's documented SysEx (`docs/sysex_map.md`), which the OS parser at 0x775B already handles.
- Connect, find the device, check that Exclusive is ON and the device ID matches.
- Read and write parameters by name: Patch ×8, Tone ×32, Function, MIDI, Directory.
- Dump and load whole patches and tones as JSON.
- Remote panel through the SW block (01 10 00): buttons and alpha dial.
- Play notes so the result can be heard.
- Wave transfer (WAV ↔ 12-bit wave memory) using the WSD/RQD/DAT/ACK handshake.

### 3.2 Phase 2: extended (optional) ❓
- A custom OS built from `S50SU20.OUT` with new SysEx commands (for example, reading the screen or a state report),
  loaded through FlashFloppy from USB.
- Tools for building and editing disk images (sounds, patches, custom OS).
- A dev-only channel through the ROM monitor (hold `0` at power-on): raw memory read/write over MIDI.

### 3.3 Out of scope (for now)
Video mods, a React UI (it may come later on the same core).

## 4. Architecture
```
 Agent (Claude Desktop/Code, other MCP client)
        │  MCP
        ▼
 s50-mcp  ── s50-core (SysEx codec, param map JSON, transfer protocol, mock device)
        │  MIDI I/O
        ▼
 MIDI interface ──DIN── S-50   (or: MAME emulation via a virtual MIDI port)
```
- **s50-core**: transport-agnostic. Handles nibble encoding, checksums, RQ1/DT1, the handshake state machine,
  and the parameter map as data (one source for the codec, the tool schemas and the docs).
- **s50-mcp**: tools on top of the core.
- **s50-skill**: domain knowledge and workflows (Exclusive and device ID setup, read before write,
  what Key mode / X-Fade / loop modes mean).
- **Mock device**: answers RQ1/DT1 from the parameter data on the disk image, for tests without hardware.

### 4.1 MIDI host constraint (decided)
Our MIDI interfaces (Roland SD-80, Traktor Audio 8 DJ) work only on Linux here.
→ **MIDI runs on the Linux dev server** (ALSA), which the agent can reach.
Deployment options ❓:
- A. **MCP server runs on the Linux box** and is reached remotely (streamable HTTP, with auth). Simplest when the box is always on.
- B. **Local MCP on the Mac + MIDI bridge on Linux** (WebSocket/TCP that forwards raw MIDI). Keeps the MCP local; adds a moving part.
- C. **Network MIDI** (rtpMIDI / RTP-MIDI between Linux and macOS), so the Mac sees a normal MIDI port.
  Most transparent; Mac setup is built in (Audio MIDI Setup → Network).
For public users, the plain case stays the same everywhere: MCP runs on the machine where the MIDI interface is.

## 5. MCP tools (draft)
| Tool | Purpose | Writes? |
|---|---|---|
| `list_ports`, `connect(port, device_id)` | connect and check the device | – |
| `get_param` / `set_param(block, index, name, value)` | by name, validated against the map | set: yes |
| `dump_patch(n)`, `dump_tone(n)`, `get_directory()` | read as JSON | – |
| `load_patch(n, json)`, `load_tone(n, json)` | bulk write | yes |
| `press_button(sw)`, `turn_dial(delta)` | remote panel | yes |
| `play_note(note, vel, ms)` | listen to the result | – |
| `read_wave(tone)` → WAV, `write_wave(tone, wav)` | sample transfer | yes, heavy |
| `init_params(kind)` | Function 01 60 | yes, destructive |

Safety: write tools support `dry_run`. Destructive or heavy tools (write_wave, init_params) need explicit confirmation.
❓ Undo: take an automatic snapshot (dump) before each write?

## 6. Test plan
1. Unit tests for the codec (nibbles, checksum, address math) against known messages.
2. Mock device built from `S50SU20.OUT` data.
3. MAME emulation (boots to PLAY with the boot ROM (see ../LINKS.md)). ❓ Check whether the S-50 MIDI port is wired in the MAME driver, and bridge it to a virtual port.
4. Real hardware via the Linux server.

## 7. Open items, to finish before development
### Setup (blocking)
- [ ] Linux dev server: power on, confirm SSH access, OS/distro, ALSA.
- [ ] Check that the SD-80 and Audio 8 DJ show up in `aconnect -l` / `amidi -l` (driver support in the kernel).
- [ ] Physical wiring: interface MIDI OUT → S-50 MIDI IN, S-50 MIDI OUT → interface IN.
- [ ] S-50 settings: MIDI → System Exclusive ON, note the device ID.
- [ ] First manual round-trip: send an RQ1 for the MIDI block (00 4C 00) and get a DT1 back.
- [ ] Record the FlashFloppy/Gotek model and firmware version.
### Decisions (❓ above)
- [ ] Deployment option A / B / C (§4.1).
- [ ] Phase 2 in or out.
- [ ] Public release + packaging (npm `npx`, `.mcpb` desktop extension; native MIDI libs need per-platform builds).
- [ ] Language and runtime (proposed: TypeScript/Node; Python + mido is an alternative on Linux).
- [ ] Undo/snapshot policy.
### Technical unknowns
- [ ] Is the MIDI port in MAME's S-50 driver usable for emulator testing?
- [ ] Device ID RAM variable (code 0x7AE0): confirm.
- [ ] How the 0x2400–0x2403 special case at 0x7B39 maps to the Function/MIDI/Tone blocks.
- [ ] SW block behaviour: does DT1 to 01 10 00 really act like button presses?
- [ ] Wave transfer timing and packet size (handshake path 0x7871, 0x79AB–0x7A1B).
