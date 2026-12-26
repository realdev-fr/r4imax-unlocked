# R4iMax unlocked: V4.5 firmware without the expiry date

**English** | [Français](README.fr.md)

The R4iMax is a flashcart for the Nintendo DS/3DS whose official website no longer exists. Its last firmware, V4.5, stops working after **2 September 2019**, and no update is available. This repository provides a corrected version of that firmware, which works with today's date.

## Is this the right cart?

This firmware is meant for the cart whose label reads **"R4 MAX / Revolution for DS / www.r4imax.com"**. It uses a DSTTi "DEMON" type kernel and boots from a file named `R4.dat`.

Many R4 carts look alike without being compatible. The **Ace3DS+** firmware (`_ds_menu.dat`), for example, does not suit this one: it shows "? MENU" or "No SD Card".

## Installation

1. Back up the contents of the SD card.
2. Empty the SD card. On a Mac, also remove its files from the Trash, otherwise they still take up space.
3. Copy the **contents** of the [`SD/`](SD) folder to the root of the card.
4. Create a `Games` folder and put your own `.nds` games in it, each with its `.sav` save file of the same name.
5. Leave the console set to today's date and launch the cart.

**Card format:** FAT32 with **32 KB** clusters. Avoid formatting with Disk Utility on a Mac: on a 4 GB card it creates 4 KB clusters, and the firmware no longer started in the emulator.

**Game without a save file:** in the emulator, a game with no `.sav` file hangs at launch, with the original firmware too. This has not been checked on the console. If it hangs, create an empty 512 KB save:

```bash
head -c 524288 /dev/zero > "Game name.sav"
```

## What was changed

Four places in `R4.dat`, 10 differing bytes in total. The rest of the file is identical to the original.

| File offset | Memory address | Before | After | Purpose |
|---|---|---|---|---|
| `0x065CC` | `0x020063CC` | `13 00 00 9A` | `13 00 00 EA` | Date, check 1: the game list is no longer emptied |
| `0x1EE64` | `0x0201EC64` | `F2 04 00 8A` | `00 00 A0 E1` | Date, check 2: the red message no longer appears |
| `0x495F4` | `0x020493F4` | `61 F5` | `5E FC` | Program checksum (encoded) |
| `0x495FA` | `0x020493FA` | `66 50 1E` | `B0 72 B5` | Checksum of the table itself |

| File | SHA-256 |
|---|---|
| Original V4.5 `R4.dat` | `5ef7990fe0a750648482e49ea75b13d462bae7d8141a90899a106de34da977c5` |
| Corrected `R4.dat` | `f1f701abaf77e0e088e2d9c5da2a8de68853c918848157706f83fe49a3ef0454` |

### Rebuilding the file yourself

The script checks the original, applies the four changes, then verifies the result (its messages are in French):

```bash
python3 outils/corriger_R4dat.py R4.dat R4_corrige.dat
```

To verify the files in this repository:

```bash
shasum -a 256 -c SHA256SUMS
```

## How the solution was found

The analysis combined disassembly of the ARM9 and ARM7 code with a small DS emulator written for the occasion, which runs the firmware against an SD card image.

| Version | Change added | Result on the console |
|---|---|---|
| v1 | date check 1 | red expiry message |
| v2 | date check 2 | stuck on "Loading" |
| v3 | program checksum | stuck on "Loading" |
| **v4** | table checksum | **menu, game list and game launch** |

### The two anti-tamper protections

1. **Program checksum.** At startup, the ARM7 processor computes a CRC16 of the ARM9 program. The result is compared with an encoded value stored in a table at `0x020493F0`. If it differs, memory is wiped or the program enters an endless loop. The expected value changes from `0x665D` to `0xE1BF`.
2. **Table checksum.** At offset +10, the table also holds a 3-byte checksum computed from its own values. It is verified at `0x0201D600`. v3 modified the table without updating this checksum, hence the hang. It changes from `0x1E5066` to `0xB572B0`.

Any further change to the program therefore requires recomputing the first checksum, **then** the second.

### The `disk errcode=-81` error

After the unlock, one game still refused to launch with this message. The date was not the cause: the loader only accepts games split into **16 pieces at most** on the card. The SD card's trash took up nearly 2 GB and the remaining space was heavily fragmented. Emptying the card completely, then copying everything back, solved the problem.

## Troubleshooting

| On screen | Cause | Solution |
|---|---|---|
| Red message about the date | Original `R4.dat` | Use the one from this repository |
| Stuck on "Loading" | `R4.dat` modified without fixing both checksums | Use the one from this repository |
| `disk errcode=-81` | Game too fragmented on the SD card | Empty the card, trash included, then copy again |
| "? MENU" or "No SD Card" | Ace3DS+ firmware | Install this firmware |

## What was tested

**On a real console** (3DS XL, 26 December 2026):
- startup with today's date, menu and game list;
- launching Mario Kart DS and reading its save;
- saving new progress, still there after turning the console off and on again;
- the files in the `SD/` folder as published, including the empty `DEMON0.SYS` and without `R4I.SAV`.

**In the emulator only:** startup with dates in 2027 and 2035. The emulator assumes the cart answers correctly and stops at the point where the game takes over.

**Not confirmed yet:**
- other games and other console models;
- installation on a completely empty card. During the test, `DEMON.SYS`, `SWRESET.SYS` and the Moonshell player, which are not in this repository, were still on the card.

## What is not in this repository

- **No games and no saves.**
- The original `DEMON0.SYS`: the cart leaves pieces of the last launched game in it. It is replaced with an empty file of the same size.
- `SWRESET.SYS`, `DEMON.SYS` and `R4I.SAV`: they keep a trace of the games used.
- `up3dsv30.nds` and `up3dsv62.nds`: they appear to update the cart itself. They were never run, and running them without knowing what they do is not recommended.

## License and disclaimer

| Content | Rights |
|---|---|
| `outils/`, `README.md`, `README.fr.md` | [MIT License](LICENSE): free to reuse as long as the author notice is kept |
| `SD/` (firmware, even corrected, menu, skins, font, cheat database) | Property of their respective authors, **no license granted** |

The files in `SD/` are provided so that carts people already bought keep working now that the publisher is gone. A rights holder can request their removal by opening an [issue](https://github.com/realdev-fr/r4imax-unlocked/issues).

Independent project, not affiliated with R4iMax or Nintendo. Use at your own risk, with games you own. Analysis carried out with the help of Claude Code.
