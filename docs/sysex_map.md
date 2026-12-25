# Roland S-50 SysEx parameter map

Source: S-50 Owner's Manual (S-50_OM.pdf), MIDI Implementation pp.124–131, read from scans.
Cross-checked against the OS disassembly (B1 at 0x4000, see reverse-engineering.md).

## Message format
`F0 41 <dev 0-15> 18 <cmd> <addr: 3 bytes> <data...> <sum> F7`
- Model ID 0x18. Code check: 0x7AE9.
- cmd: 11 RQ1, 12 DT1, 40 WSD, 41 RQD, 42 DAT, 43 ACK, 45 EOD, 4E ERR, 4F RJC.
- Checksum: (addr + data + sum) & 0x7F == 0. Code: 0x86F3 accumulator, checked at 0x7767.
- Addresses are 3 bytes, 7 bits each: linear = a*0x4000 + b*0x80 + c.
- **Every parameter byte is sent as two nibbles** (`0000aaaa 0000bbbb`, high nibble first). Offsets below count SysEx bytes, so each parameter takes 2.
- Wave data is packed differently: 2 bytes per 12-bit sample, `0aaa aaaa`, `0bbb bb00`, two's complement.
- Receiving needs the MIDI parameter "SYSTEM EXCLUSIVE" set to ON (in RAM at 0xAD61 bit 0) and a matching device ID.

## Top-level map
| Address (7-bit) | Linear | Block | Count × size |
|---|---|---|---|
| 00 00 00 | 0x00000 | Directory (tone list) | 32 × 0x20 |
| 00 08 00 | 0x00400 | Patch parameters | 8 × 00 08 00 (0x400) |
| 00 48 00 | 0x02400 | Function parameters | 00 04 00 |
| 00 4C 00 | 0x02600 | MIDI parameters | 00 04 00 |
| 00 50 00 | 0x02800 | Tone parameters | 32 × 00 02 00 (0x100) |
| 01 10 00 | 0x08800 | SW (remote panel) | 00 00 08 |
| 08 00 00 | 0x20000 | Wave data A | 18 segments × 01 40 00 |
| 28 00 00 | 0xA0000 | Wave data B | 18 segments × 01 40 00 |

Code check (0x7B39): linear < 0x2400 (directory + patches) goes to RAM 0x9A00+x. 0x2400 (start of Function) is handled as a special case. Wave addresses decode to bank + 12-bit offset ×2. The exact Function/MIDI/Tone RAM bases are not traced yet.

## Directory entry (0x20 bytes)
00–0F tone name 8 chars · 12 source tone 0–31 · 14 orig/sub · 16 sampling freq (0 = 30 kHz, 1 = 15 kHz) · 18 orig key 11–120 · 1A wave bank A/B · 1C segment top 0–17 · 1E segment length 0–18.

## Patch (00 08 00 + n*00 08 00 + offset)
| Off | Param | Range |
|---|---|---|
| 00 00–00 17 | Patch name 12 chars | ASCII |
| 00 18 | Bend range | 0–11 |
| 00 1C | Aftertouch sense | 0–127 |
| 00 26 | Key mode | 0 Normal, 1 V-Sw, 2 X-Fade, 3 V-Mix, 4 Unison |
| 00 28 | Velocity SW threshold | 0–127 |
| 00 50–01 4F | Tone-to-key #1, keys 1–128 | 0–31 |
| 01 50–02 4F | Tone-to-key #2, keys 1–128 | 0–31 |
| 02 50 | Copy source | 0–7 |
| 02 52 | Octave shift | −2..2 |
| 02 54 | Output level | 0–127 |
| 02 56 | Modulation depth | 0–127 |
| 02 58 | Detune | −64..63 |
| 02 5A | Velocity mix ratio | 0–127 |
| 02 5C | Aftertouch assign | 0 Mod, 1 Vol, 2 Bend+, 3 Bend− |

## Function (00 48 00 + offset)
| Off | Param | Range |
|---|---|---|
| 00 00 | Master tune | −64..63 |
| 00 08 | Controller assign | 0 Mod depth, 1 Bend range, 2 Ctrl change |
| 00 0A | DP-2 assign | 0 Trig play, 1 Patch shift |
| 00 1C | Audio trig | off/on |
| 00 1E | System mode | 0 Patch, 1 Tone |
| 00 20 | Voice mode | 0–7 |
| 00 22–00 30 | Multi MIDI RX-ch 1–8 | 0–15 |
| 00 32–00 40 | Multi patch number 1–8 | 0–7 |
| 00 42–00 50 | Multi tone number 1–8 | 0–31 |
| 00 54 | Keyboard assign | 0 A, 1 B, 2 C, 3 D, 4 off |
| 00 56–00 64 | Multi level 1–8 | 0–127 |
| 00 66–00 7C | Disk label 12 chars | ASCII |
| 00 7E–01 5C | Note 48 chars | ASCII |
| 01 5E | MIDI control change number | 0–95 |
| 01 60 | Parameter initialize | 0 All, 1 Patch, 2 Tone, 3 Func, 4 MIDI |
| 01 62 | DT-100 | off/on |

## MIDI (00 4C 00 + offset)
| Off | Param |
|---|---|
| 00 10 | TX channel 0–15 |
| 00 12 / 14 / 16 / 18 / 1A / 1C | TX program change / bender / modulation / hold / aftertouch / volume (off/on) |
| 00 20–00 2E | RX program number 1–8 |
| 00 30–00 3E | TX program number 1–8 |
| 00 40–00 4E | RX channel 1–8 |
| 00 50 / 60 / 70 | RX program change / bender / modulation 1–8 |
| 01 00 / 10 / 20 / 30 | RX hold / aftertouch / volume / bend range 1–8 |
| 01 40 | TX bend range |
| 01 42 | **System Exclusive on/off** |
| 01 44 | **Device ID 0–15** |

## Tone (00 50 00 + n*00 02 00 + offset)
| Off | Param | Range |
|---|---|---|
| 00 00 | Tone name 8 chars | ASCII |
| 00 12 | Source tone | 0–31 |
| 00 14 | Orig/sub | |
| 00 16 | Sampling freq | 0 = 30k, 1 = 15k |
| 00 18 | Orig key | 11–120 |
| 00 1A | Wave bank | A/B |
| 00 1C / 1E | Wave segment top / length | 0–17 / 0–18 |
| 00 20 / 26 / 2C | Start / end / loop point (6 nibbles each) | 0–221184 |
| 00 32 | Loop mode | 0 Fwd, 1 Alt, 2 1Shot, 3 Reverse |
| 00 38 / 3C / 42 | LFO rate / delay / depth | 0–127 |
| 00 4A | Fine tune | −64..63 |
| 00 66 / 68 | Env sustain point 0–7 / end point 1–7 | |
| 00 6A–01 08 | Env level 1–8 and rate 1–8, alternating (L1, R1, L2, R2…) | 0–127 / 1–127 |
| 01 0C / 0E / 10 | Env key-rate / level / vel-rate | 0–127 |
| 01 12 / 14 / 16 | Rec threshold / pre-trigger (0, 10, 50, 100 ms) / rec freq | |
| 01 18 / 1E / 24 | Rec start / end / loop point (6 nibbles) | |
| 01 2A / 2C | Zoom T / Zoom L | 0–5 |
| 01 2E | Copy source | 0–31 |
| 01 30 | Loop tune | −64..63 |
| 01 32 | Level curve | 0–5 |
| 01 4C | Loop length (6 nibbles) | |
| 01 52 | Pitch follow | off/on |
| 01 54 | Env zoom | 0–5 |

## SW (01 10 00): remote panel control
00 SW1 (all) · 02 SW2 (character) · 04 SW3 (patch) · 06 Alpha dial −127..127.
→ Sending DT1 here should let you "press buttons" remotely (useful for Claude control). Not tested yet.
